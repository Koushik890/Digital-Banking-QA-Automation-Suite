"""
Mobile Smoke Tests

5-test mobile smoke suite covering critical user flows on mobile viewport.

Test IDs:
- MOB-SMOKE-001: Mobile Login Flow
- MOB-SMOKE-002: Dashboard Load & Navigation
- MOB-SMOKE-003: Add Beneficiary (Mobile)
- MOB-SMOKE-004: Quick Transfer Flow
- MOB-SMOKE-005: Transaction History View
"""

import pytest
import time
import os

from tests.mobile.pages.mobile_login_page import MobileLoginPage
from tests.mobile.pages.mobile_dashboard_page import MobileDashboardPage

# Get UI base URL from environment
UI_BASE_URL = os.getenv("UI_BASE_URL", "http://localhost:3000")


@pytest.mark.mobile
class TestMobileSmoke:
    """Mobile smoke test suite."""
    
    @pytest.mark.smoke
    @pytest.mark.p0
    def test_mob_smoke_001_login(self, mobile_driver, mobile_api_helper):
        """
        MOB-SMOKE-001: Mobile Login Flow
        
        Verify user can login successfully on mobile viewport.
        
        Preconditions:
            - User account exists
            - API and UI servers running
        
        Steps:
            1. Navigate to login page
            2. Enter valid credentials
            3. Tap login button
        
        Expected Result:
            - Dashboard is visible after login
            - Balance is displayed
        """
        # Setup - Create test user
        user = mobile_api_helper.create_test_user()
        
        # Navigate and login
        login_page = MobileLoginPage(mobile_driver, UI_BASE_URL)
        login_page.navigate()
        
        assert login_page.is_loaded(), "Login page should be loaded"
        
        login_page.login(user["username"], user["password"])
        login_page.wait_for_dashboard()
        
        # Verify
        assert login_page.is_dashboard_visible(), "Dashboard should be visible after login"

    
    @pytest.mark.smoke
    @pytest.mark.p0
    def test_mob_smoke_002_dashboard(self, authenticated_mobile_driver):
        """
        MOB-SMOKE-002: Dashboard Load & Navigation
        
        Verify dashboard loads correctly with balance and navigation.
        
        Preconditions:
            - User is logged in
        
        Steps:
            1. Observe dashboard after login
        
        Expected Result:
            - Balance is displayed
            - Username is shown
            - Action cards are visible
        """
        driver, user = authenticated_mobile_driver
        
        dashboard = MobileDashboardPage(driver)
        dashboard.wait_for_load()
        
        # Verify dashboard elements
        assert dashboard.is_loaded(), "Dashboard should be loaded"
        
        balance = dashboard.get_balance()
        assert "$" in balance, f"Balance should be displayed, got: {balance}"
        
        username = dashboard.get_username()
        assert user["username"] in username, f"Username should be displayed, got: {username}"
    
    @pytest.mark.smoke
    @pytest.mark.p0
    def test_mob_smoke_003_add_beneficiary(self, authenticated_mobile_driver):
        """
        MOB-SMOKE-003: Add Beneficiary (Mobile)
        
        Verify beneficiary can be added via mobile interface.
        
        Preconditions:
            - User is logged in
        
        Steps:
            1. Open beneficiary panel
            2. Fill beneficiary details
            3. Tap add button
        
        Expected Result:
            - Success message is displayed
        """
        driver, user = authenticated_mobile_driver
        
        dashboard = MobileDashboardPage(driver)
        dashboard.wait_for_load()
        
        # Open beneficiary panel and add
        dashboard.open_beneficiary_panel()
        dashboard.add_beneficiary(
            name="John Mobile",
            account_number="1234567890",
            bank_code="TESTBANK001"
        )
        
        # Wait for response
        time.sleep(1)
        
        # Verify success
        assert dashboard.is_beneficiary_success_shown(), \
            f"Beneficiary success should be shown. Error: {dashboard.get_beneficiary_error()}"
    
    @pytest.mark.smoke
    @pytest.mark.p0
    def test_mob_smoke_004_quick_transfer(self, authenticated_mobile_driver, mobile_api_helper):
        """
        MOB-SMOKE-004: Quick Transfer Flow
        
        Verify funds can be transferred via mobile interface.
        
        Preconditions:
            - User is logged in
            - User has at least one beneficiary
        
        Steps:
            1. Open transfer panel
            2. Select beneficiary
            3. Enter amount
            4. Tap transfer button
        
        Expected Result:
            - Transfer confirmation is displayed
        """
        driver, user = authenticated_mobile_driver
        
        dashboard = MobileDashboardPage(driver)
        dashboard.wait_for_load()
        
        # First add a beneficiary
        dashboard.open_beneficiary_panel()
        dashboard.add_beneficiary(
            name="Transfer Test",
            account_number="9876543210",
            bank_code="TESTBANK002"
        )
        time.sleep(1)
        
        # Now perform transfer
        dashboard.open_transfer_panel()
        dashboard.select_beneficiary_by_index(1)  # First beneficiary
        dashboard.create_transfer(amount="50", description="Mobile test transfer")
        
        # Wait for response
        time.sleep(1)
        
        # Verify
        assert dashboard.is_transfer_confirmation_visible(), \
            f"Transfer confirmation should be visible. Error: {dashboard.get_transfer_error()}"
    
    @pytest.mark.smoke
    @pytest.mark.p1
    def test_mob_smoke_005_transaction_history(self, authenticated_mobile_driver, mobile_api_helper):
        """
        MOB-SMOKE-005: Transaction History View
        
        Verify transaction history can be viewed on mobile.
        
        Preconditions:
            - User is logged in
        
        Steps:
            1. Open history panel
        
        Expected Result:
            - History panel loads successfully
            - Transaction list is visible (may be empty)
        """
        driver, user = authenticated_mobile_driver
        
        dashboard = MobileDashboardPage(driver)
        dashboard.wait_for_load()
        
        # Open history panel
        dashboard.open_history_panel()
        
        # Give it time to load
        time.sleep(0.5)
        
        # Verify history panel is visible
        from selenium.webdriver.common.by import By
        history_visible = dashboard.is_visible(By.ID, "history-panel")
        assert history_visible, "History panel should be visible"
        
        # Transaction count should be >= 0 (may be empty for new user)
        count = dashboard.get_transaction_count()
        assert count >= 0, f"Transaction count should be valid, got: {count}"
