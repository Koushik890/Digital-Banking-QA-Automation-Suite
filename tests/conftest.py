"""
Shared pytest fixtures and configuration for MockBank tests.
"""

import pytest
import subprocess
import time
import os
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.api_client import MockBankAPIClient, APITestHelper
from utils.db_helper import DatabaseHelper


# ============== Configuration ==============

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
UI_BASE_URL = os.getenv("UI_BASE_URL", "http://localhost:3000")
DATABASE_PATH = os.getenv("DATABASE_PATH", "mockbank/database/mockbank.db")


# ============== API Fixtures ==============

@pytest.fixture(scope="session")
def api_client():
    """Provide a session-scoped API client."""
    client = MockBankAPIClient(API_BASE_URL)
    yield client
    client.logout()


@pytest.fixture
def fresh_api_client():
    """Provide a fresh API client for each test."""
    client = MockBankAPIClient(API_BASE_URL)
    yield client
    client.logout()


@pytest.fixture
def api_helper():
    """Provide an API test helper for data setup."""
    helper = APITestHelper(API_BASE_URL)
    yield helper
    helper.cleanup()


@pytest.fixture
def authenticated_client(api_helper):
    """Provide an authenticated API client with a test user."""
    user = api_helper.create_test_user()
    client = MockBankAPIClient(API_BASE_URL)
    client.login(user["username"], user["password"])
    yield client, user
    client.logout()


@pytest.fixture
def user_with_beneficiary(api_helper):
    """Provide a user that already has a beneficiary set up."""
    user = api_helper.setup_user_with_beneficiary()
    client = MockBankAPIClient(API_BASE_URL)
    client.login(user["username"], user["password"])
    yield client, user
    client.logout()


# ============== Database Fixtures ==============

@pytest.fixture(scope="session")
def db_helper():
    """Provide a session-scoped database helper."""
    return DatabaseHelper(DATABASE_PATH)


@pytest.fixture
def fresh_db_helper():
    """Provide a fresh database helper for each test."""
    return DatabaseHelper(DATABASE_PATH)


# ============== UI Fixtures (Playwright) ==============

@pytest.fixture(scope="session")
def browser_context_args():
    """Configure browser context."""
    return {
        "viewport": {"width": 1280, "height": 720},
        "ignore_https_errors": True
    }


@pytest.fixture
def ui_page(page):
    """Provide a page that navigates to the UI base URL."""
    page.goto(UI_BASE_URL)
    yield page


@pytest.fixture
def logged_in_page(page, api_helper):
    """Provide a page with a logged-in user session."""
    # Create user via API
    user = api_helper.create_test_user()
    
    # Navigate to UI and login
    page.goto(UI_BASE_URL)
    page.fill("#login-username", user["username"])
    page.fill("#login-password", user["password"])
    page.click("#login-button")
    
    # Wait for dashboard to load
    page.wait_for_selector("#balance-display", timeout=5000)
    
    yield page, user


# ============== Test User Data ==============

@pytest.fixture
def test_user_data():
    """Provide test user data."""
    import uuid
    unique_id = uuid.uuid4().hex[:8]
    return {
        "username": f"testuser_{unique_id}",
        "email": f"testuser_{unique_id}@test.com",
        "password": "TestPass123"
    }


@pytest.fixture
def test_beneficiary_data():
    """Provide test beneficiary data."""
    return {
        "name": "John Doe",
        "account_number": "1234567890",
        "bank_code": "TESTBANK001"
    }


@pytest.fixture
def test_transfer_data():
    """Provide test transfer data."""
    return {
        "amount": 100.00,
        "description": "Test transfer"
    }


# ============== Pytest Hooks ==============

def pytest_configure(config):
    """Configure custom markers."""
    config.addinivalue_line("markers", "smoke: Quick validation tests for PR checks")
    config.addinivalue_line("markers", "regression: Full regression test suite")
    config.addinivalue_line("markers", "negative: Negative test scenarios")
    config.addinivalue_line("markers", "api: API test cases")
    config.addinivalue_line("markers", "ui: UI automation tests")
    config.addinivalue_line("markers", "db: Database validation tests")
    config.addinivalue_line("markers", "e2e: End-to-end flow tests")
    config.addinivalue_line("markers", "p0: Priority 0 - Critical tests")
    config.addinivalue_line("markers", "p1: Priority 1 - High priority tests")
    config.addinivalue_line("markers", "p2: Priority 2 - Medium priority tests")


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Capture screenshot on test failure for UI tests."""
    outcome = yield
    rep = outcome.get_result()
    
    if rep.when == "call" and rep.failed:
        # Check if this is a UI test with a page fixture
        if hasattr(item, "funcargs") and "page" in item.funcargs:
            page = item.funcargs["page"]
            try:
                from utils.evidence_capture import capture_screenshot
                test_name = item.nodeid.replace("::", "_").replace("/", "_")
                capture_screenshot(page, test_name)
            except Exception as e:
                print(f"Failed to capture screenshot: {e}")


# ============== Skip Conditions ==============

def pytest_collection_modifyitems(config, items):
    """Modify test collection based on available services."""
    # Check if API is available
    api_available = check_api_available()
    
    skip_api = pytest.mark.skip(reason="API server not available")
    skip_ui = pytest.mark.skip(reason="UI server not available")
    
    for item in items:
        if "api" in item.keywords and not api_available:
            item.add_marker(skip_api)
        if "ui" in item.keywords:
            # UI tests require API to be running
            if not api_available:
                item.add_marker(skip_ui)


def check_api_available():
    """Check if the API is available."""
    import requests
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=2)
        return response.status_code == 200
    except:
        return False
