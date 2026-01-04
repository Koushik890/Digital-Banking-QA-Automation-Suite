"""
UI Tests - Login Flow

Tests for login functionality via the web UI.
"""

import pytest
from tests.ui.pages.login_page import LoginPage
from tests.ui.pages.dashboard_page import DashboardPage


@pytest.mark.ui
class TestLoginFlow:
    """Tests for the login flow."""
    
    @pytest.mark.smoke
    @pytest.mark.p0
    def test_login_page_loads(self, page):
        """
        Test Case: TC-UI-LOGIN-001
        Verify that the login page loads correctly.
        
        Preconditions:
            - UI server is running
        
        Steps:
            1. Navigate to the login page
        
        Expected Result:
            - Login form is visible
            - MockBank logo is displayed
        """
        login_page = LoginPage(page)
        login_page.navigate()
        
        # Verify
        assert login_page.is_loaded(), "Login page should be loaded"
        assert login_page.get_logo_text() == "MockBank", "Logo should display MockBank"
    
    @pytest.mark.smoke
    @pytest.mark.p0
    def test_successful_login(self, page, api_helper):
        """
        Test Case: TC-UI-LOGIN-002
        Verify that a user can login with valid credentials via UI.
        
        Preconditions:
            - User account exists
            - UI server is running
        
        Steps:
            1. Navigate to login page
            2. Enter valid credentials
            3. Click login button
        
        Expected Result:
            - User is redirected to dashboard
            - Balance is displayed
            - Username is shown in navbar
        """
        # Setup - Create test user via API
        user = api_helper.create_test_user()
        
        # Navigate and login
        login_page = LoginPage(page)
        login_page.navigate()
        login_page.login(user["username"], user["password"])
        
        # Verify dashboard loads
        dashboard = DashboardPage(page)
        dashboard.wait_for_dashboard()
        
        assert dashboard.is_loaded(), "Dashboard should be loaded after login"
        assert user["username"] in dashboard.get_username(), "Username should be displayed"
        assert "$" in dashboard.get_balance(), "Balance should be displayed"
    
    @pytest.mark.smoke
    @pytest.mark.negative
    @pytest.mark.p0
    def test_login_with_invalid_password(self, page, api_helper):
        """
        Test Case: TC-UI-LOGIN-003
        Verify that login fails with invalid password and shows error.
        
        Preconditions:
            - User account exists
            - UI server is running
        
        Steps:
            1. Navigate to login page
            2. Enter valid username with wrong password
            3. Click login button
        
        Expected Result:
            - User stays on login page
            - Error message is displayed
        """
        # Setup
        user = api_helper.create_test_user()
        
        # Navigate and try to login with wrong password
        login_page = LoginPage(page)
        login_page.navigate()
        login_page.login(user["username"], "WrongPassword123")
        
        # Wait a bit for error to appear
        page.wait_for_timeout(500)
        
        # Verify
        assert login_page.is_error_displayed(), "Error message should be displayed"
        error_text = login_page.get_error_message().lower()
        assert "invalid" in error_text or "password" in error_text, \
            f"Error should mention invalid credentials, got: {error_text}"
    
    @pytest.mark.ui
    @pytest.mark.regression
    @pytest.mark.p1
    def test_login_with_empty_fields(self, page):
        """
        Test Case: TC-UI-LOGIN-004
        Verify that login with empty fields is handled.
        
        Preconditions:
            - UI server is running
        
        Steps:
            1. Navigate to login page
            2. Click login without entering credentials
        
        Expected Result:
            - Form validation prevents submission or error is shown
        """
        login_page = LoginPage(page)
        login_page.navigate()
        
        # Try to login with empty fields
        login_page.click_login()
        
        # Wait a bit
        page.wait_for_timeout(300)
        
        # Verify still on login page (validation should prevent navigation)
        assert login_page.is_loaded(), "Should still be on login page"
    
    @pytest.mark.ui
    @pytest.mark.regression
    @pytest.mark.p1
    def test_logout_functionality(self, page, api_helper):
        """
        Test Case: TC-UI-LOGIN-005
        Verify that user can logout successfully.
        
        Preconditions:
            - User is logged in
        
        Steps:
            1. Login
            2. Click logout button
        
        Expected Result:
            - User is redirected to login page
        """
        # Setup and login
        user = api_helper.create_test_user()
        login_page = LoginPage(page)
        login_page.navigate()
        login_page.login(user["username"], user["password"])
        
        # Wait for dashboard
        dashboard = DashboardPage(page)
        dashboard.wait_for_dashboard()
        
        # Logout
        dashboard.logout()
        
        # Wait for login page
        page.wait_for_timeout(500)
        
        # Verify back on login page
        assert login_page.is_loaded(), "Should be redirected to login page after logout"
