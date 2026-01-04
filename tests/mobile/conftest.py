"""
Mobile Test Configuration and Fixtures

Selenium WebDriver with Chrome mobile emulation for responsive web testing.
"""

import pytest
import os
from datetime import datetime
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

from utils.api_client import MockBankAPIClient, APITestHelper


# ============== Configuration ==============

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
UI_BASE_URL = os.getenv("UI_BASE_URL", "http://localhost:3000")
SCREENSHOTS_DIR = Path("reports/mobile/screenshots")


# ============== Device Profiles ==============

MOBILE_DEVICES = {
    "pixel_7": {
        "deviceMetrics": {"width": 412, "height": 915, "pixelRatio": 2.625},
        "userAgent": "Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"
    },
    "pixel_4": {
        "deviceMetrics": {"width": 393, "height": 851, "pixelRatio": 2.75},
        "userAgent": "Mozilla/5.0 (Linux; Android 11; Pixel 4) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"
    },
    "tablet": {
        "deviceMetrics": {"width": 800, "height": 1280, "pixelRatio": 2.0},
        "userAgent": "Mozilla/5.0 (Linux; Android 13; Nexus 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
}


# ============== Fixtures ==============

@pytest.fixture(scope="session")
def mobile_api_helper():
    """Provide an API helper for mobile test data setup."""
    helper = APITestHelper(API_BASE_URL)
    yield helper
    helper.cleanup()


@pytest.fixture
def mobile_driver(request):
    """
    Provide a Selenium WebDriver with mobile emulation.
    
    Uses Chrome with Pixel 7 viewport by default.
    """
    # Get device from marker or use default
    device_name = "pixel_7"
    marker = request.node.get_closest_marker("device")
    if marker:
        device_name = marker.args[0]
    
    device = MOBILE_DEVICES.get(device_name, MOBILE_DEVICES["pixel_7"])
    
    # Configure Chrome options
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    
    # Mobile emulation
    mobile_emulation = {
        "deviceMetrics": device["deviceMetrics"],
        "userAgent": device["userAgent"]
    }
    chrome_options.add_experimental_option("mobileEmulation", mobile_emulation)
    
    # Create driver
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    driver.implicitly_wait(10)
    
    yield driver
    
    # Cleanup
    driver.quit()


@pytest.fixture
def authenticated_mobile_driver(mobile_driver, mobile_api_helper):
    """
    Provide a mobile driver with an authenticated session.
    
    Creates a test user and logs them in via the UI.
    """
    from tests.mobile.pages.mobile_login_page import MobileLoginPage
    
    # Create test user via API
    user = mobile_api_helper.create_test_user()
    
    # Login via UI
    login_page = MobileLoginPage(mobile_driver, UI_BASE_URL)
    login_page.navigate()
    login_page.login(user["username"], user["password"])
    login_page.wait_for_dashboard()
    
    yield mobile_driver, user


# ============== Screenshot Capture ==============

def capture_mobile_screenshot(driver, name: str) -> str:
    """Capture and save a mobile screenshot."""
    SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = SCREENSHOTS_DIR / f"{name}_{timestamp}.png"
    driver.save_screenshot(str(path))
    return str(path)


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Capture screenshot on mobile test failure."""
    outcome = yield
    rep = outcome.get_result()
    
    if rep.when == "call" and rep.failed:
        if hasattr(item, "funcargs"):
            # Check for mobile_driver fixture
            driver = item.funcargs.get("mobile_driver")
            if not driver:
                # Check for authenticated_mobile_driver (returns tuple)
                auth_driver = item.funcargs.get("authenticated_mobile_driver")
                if auth_driver:
                    driver = auth_driver[0] if isinstance(auth_driver, tuple) else auth_driver
            
            if driver:
                try:
                    test_name = item.nodeid.replace("::", "_").replace("/", "_").replace("\\", "_")
                    capture_mobile_screenshot(driver, f"fail_{test_name}")
                except Exception as e:
                    print(f"Failed to capture mobile screenshot: {e}")


# ============== Markers ==============

def pytest_configure(config):
    """Register custom markers for mobile tests."""
    config.addinivalue_line("markers", "mobile: Mobile test cases")
    config.addinivalue_line("markers", "device(name): Run test with specific device emulation")
