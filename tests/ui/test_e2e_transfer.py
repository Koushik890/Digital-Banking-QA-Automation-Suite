"""
UI Tests - End-to-End Transfer Flow

Complete E2E test for the transfer journey.
"""

import pytest
from tests.ui.pages.login_page import LoginPage
from tests.ui.pages.dashboard_page import DashboardPage


@pytest.mark.ui
@pytest.mark.e2e
class TestE2ETransfer:
    """End-to-end tests for the complete transfer flow."""
    
    @pytest.mark.smoke
    @pytest.mark.p0
    def test_complete_transfer_flow(self, page, api_helper):
        """
        Test Case: TC-UI-E2E-001
        Complete end-to-end transfer flow via UI.
        
        Preconditions:
            - UI and API servers are running
        
        Steps:
            1. Create and login as user
            2. Add a beneficiary
            3. Initiate a transfer
            4. Verify transaction in history
        
        Expected Result:
            - Beneficiary is added successfully
            - Transfer completes successfully
            - Transaction appears in history
            - Balance is updated
        """
        # Setup - Create user via API
        user = api_helper.create_test_user()
        
        # Step 1: Login
        login_page = LoginPage(page)
        login_page.navigate()
        login_page.login(user["username"], user["password"])
        
        dashboard = DashboardPage(page)
        dashboard.wait_for_dashboard()
        
        # Capture initial balance
        initial_balance = dashboard.get_balance()
        
        # Step 2: Add beneficiary
        dashboard.open_beneficiary_panel()
        dashboard.add_beneficiary(
            name="John Doe",
            account_number="1234567890",
            bank_code="TESTBANK001"
        )
        
        # Wait for success
        page.wait_for_timeout(1000)
        assert dashboard.is_beneficiary_success_shown(), "Beneficiary should be added successfully"
        
        # Step 3: Create transfer
        dashboard.open_transfer_panel()
        
        # Select the first beneficiary (index 1, since 0 is placeholder)
        dashboard.select_beneficiary_by_index(1)
        dashboard.create_transfer("100", "Test E2E Transfer")
        
        # Wait for success
        page.wait_for_timeout(1000)
        assert dashboard.is_transfer_success_shown(), "Transfer should complete successfully"
        
        # Step 4: Verify in history
        dashboard.open_history_panel()
        page.wait_for_timeout(500)
        
        transactions_count = dashboard.get_transactions_count()
        assert transactions_count >= 1, "Should have at least one transaction"
        
        latest_description = dashboard.get_latest_transaction_description()
        assert "Transfer" in latest_description or "Test" in latest_description, \
            f"Transaction description should contain transfer info, got: {latest_description}"
        
        # Verify balance changed
        new_balance = dashboard.get_balance()
        assert new_balance != initial_balance, "Balance should have changed after transfer"
    
    @pytest.mark.regression
    @pytest.mark.p1
    def test_add_beneficiary_flow(self, page, api_helper):
        """
        Test Case: TC-UI-E2E-002
        Test the add beneficiary flow in isolation.
        
        Preconditions:
            - User is logged in
        
        Steps:
            1. Open beneficiary panel
            2. Fill in beneficiary details
            3. Submit form
        
        Expected Result:
            - Success message is shown
            - Beneficiary appears in list
        """
        # Setup and login
        user = api_helper.create_test_user()
        login_page = LoginPage(page)
        login_page.navigate()
        login_page.login(user["username"], user["password"])
        
        dashboard = DashboardPage(page)
        dashboard.wait_for_dashboard()
        
        # Open beneficiary panel
        dashboard.open_beneficiary_panel()
        
        # Get initial count
        initial_count = dashboard.get_beneficiaries_count()
        
        # Add beneficiary
        dashboard.add_beneficiary(
            name="Jane Smith",
            account_number="9876543210",
            bank_code="TESTBANK002"
        )
        
        # Wait for success
        page.wait_for_timeout(1000)
        
        # Verify
        assert dashboard.is_beneficiary_success_shown(), "Should show success message"
        
        # Verify count increased
        new_count = dashboard.get_beneficiaries_count()
        assert new_count == initial_count + 1, "Beneficiary count should increase by 1"
    
    @pytest.mark.regression
    @pytest.mark.p1
    def test_transfer_with_api_setup(self, page, api_helper):
        """
        Test Case: TC-UI-E2E-003
        Test transfer flow with API-based test data setup.
        
        Preconditions:
            - User with beneficiary created via API
        
        Steps:
            1. Login
            2. Open transfer panel
            3. Select beneficiary and enter amount
            4. Submit transfer
        
        Expected Result:
            - Transfer completes successfully
            
        Note: This demonstrates API-based data setup for faster, more reliable tests.
        """
        # Setup via API (faster than UI setup)
        user = api_helper.setup_user_with_beneficiary()
        
        # Login via UI
        login_page = LoginPage(page)
        login_page.navigate()
        login_page.login(user["username"], user["password"])
        
        dashboard = DashboardPage(page)
        dashboard.wait_for_dashboard()
        
        # Create transfer
        dashboard.open_transfer_panel()
        dashboard.select_beneficiary_by_index(1)
        dashboard.create_transfer("50", "API Setup Transfer Test")
        
        # Wait and verify
        page.wait_for_timeout(1000)
        assert dashboard.is_transfer_success_shown(), "Transfer should complete"
    
    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.p1
    def test_transfer_insufficient_balance(self, page, api_helper):
        """
        Test Case: TC-UI-E2E-004
        Test transfer with insufficient balance shows error.
        
        Preconditions:
            - User with beneficiary exists
        
        Steps:
            1. Login
            2. Try to transfer more than balance
        
        Expected Result:
            - Error message is shown
            - Transfer is not created
        """
        # Setup via API
        user = api_helper.setup_user_with_beneficiary()
        
        # Login
        login_page = LoginPage(page)
        login_page.navigate()
        login_page.login(user["username"], user["password"])
        
        dashboard = DashboardPage(page)
        dashboard.wait_for_dashboard()
        
        # Try to transfer excessive amount (user has $10,000 initial)
        dashboard.open_transfer_panel()
        dashboard.select_beneficiary_by_index(1)
        dashboard.create_transfer("999999", "Should fail")
        
        # Wait for error
        page.wait_for_timeout(1000)
        
        # Verify error shown
        error_text = dashboard.get_transfer_error().lower()
        assert "insufficient" in error_text or "balance" in error_text, \
            f"Should show insufficient balance error, got: {error_text}"
