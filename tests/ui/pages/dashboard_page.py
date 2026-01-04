"""
Dashboard Page Object

Page object for the MockBank dashboard page.
"""

from playwright.sync_api import Page, expect
from .base_page import BasePage


class DashboardPage(BasePage):
    """Page object for the dashboard page."""
    
    # Locators
    BALANCE_DISPLAY = "#balance-display"
    NAV_USERNAME = "#nav-username"
    LOGOUT_BUTTON = "#logout-button"
    
    # Action cards
    ACTION_TRANSFER = "#action-transfer"
    ACTION_BENEFICIARY = "#action-beneficiary"
    ACTION_HISTORY = "#action-history"
    
    # Beneficiary panel
    BENEFICIARY_PANEL = "#beneficiaries-panel"
    BENEFICIARY_NAME_INPUT = "#beneficiary-name"
    ACCOUNT_NUMBER_INPUT = "#account-number"
    BANK_CODE_INPUT = "#bank-code"
    ADD_BENEFICIARY_BUTTON = "#add-beneficiary-button"
    BENEFICIARY_SUCCESS = "#beneficiary-success"
    BENEFICIARY_ERROR = "#beneficiary-error"
    BENEFICIARIES_LIST = "#beneficiaries-list"
    
    # Transfer panel
    TRANSFER_PANEL = "#transfer-panel"
    TRANSFER_BENEFICIARY_SELECT = "#transfer-beneficiary"
    TRANSFER_AMOUNT_INPUT = "#transfer-amount"
    TRANSFER_DESCRIPTION_INPUT = "#transfer-description"
    TRANSFER_BUTTON = "#transfer-button"
    TRANSFER_SUCCESS = "#transfer-success"
    TRANSFER_ERROR = "#transfer-error"
    
    # History panel
    HISTORY_PANEL = "#history-panel"
    TRANSACTIONS_LIST = "#transactions-list"
    
    def __init__(self, page: Page):
        super().__init__(page)
    
    def is_loaded(self) -> bool:
        """Check if dashboard is loaded."""
        return self.is_visible(self.BALANCE_DISPLAY)
    
    def wait_for_dashboard(self, timeout: int = 5000):
        """Wait for dashboard to load."""
        self.wait_for_element(self.BALANCE_DISPLAY, timeout)
        return self
    
    def get_balance(self) -> str:
        """Get displayed balance."""
        return self.get_text(self.BALANCE_DISPLAY)
    
    def get_username(self) -> str:
        """Get displayed username."""
        return self.get_text(self.NAV_USERNAME)
    
    def logout(self):
        """Click logout button."""
        self.click(self.LOGOUT_BUTTON)
        return self
    
    # ============== Beneficiary Actions ==============
    
    def open_beneficiary_panel(self):
        """Open the add beneficiary panel."""
        self.click(self.ACTION_BENEFICIARY)
        self.wait_for_element(self.BENEFICIARY_PANEL)
        return self
    
    def add_beneficiary(self, name: str, account_number: str, bank_code: str):
        """
        Add a new beneficiary.
        
        Args:
            name: Beneficiary name
            account_number: Account number (10-20 digits)
            bank_code: Bank code (IFSC/SWIFT)
        """
        self.fill(self.BENEFICIARY_NAME_INPUT, name)
        self.fill(self.ACCOUNT_NUMBER_INPUT, account_number)
        self.fill(self.BANK_CODE_INPUT, bank_code)
        self.click(self.ADD_BENEFICIARY_BUTTON)
        return self
    
    def is_beneficiary_success_shown(self) -> bool:
        """Check if beneficiary success message is shown."""
        return self.is_visible(self.BENEFICIARY_SUCCESS)
    
    def get_beneficiary_error(self) -> str:
        """Get beneficiary error message."""
        if self.is_visible(self.BENEFICIARY_ERROR):
            return self.get_text(self.BENEFICIARY_ERROR)
        return ""
    
    def get_beneficiaries_count(self) -> int:
        """Get number of beneficiaries in the list."""
        items = self.page.locator(f"{self.BENEFICIARIES_LIST} .beneficiary-item")
        return items.count()
    
    # ============== Transfer Actions ==============
    
    def open_transfer_panel(self):
        """Open the transfer panel."""
        self.click(self.ACTION_TRANSFER)
        self.wait_for_element(self.TRANSFER_PANEL)
        return self
    
    def select_beneficiary(self, beneficiary_id: str):
        """Select a beneficiary from the dropdown."""
        self.page.select_option(self.TRANSFER_BENEFICIARY_SELECT, value=beneficiary_id)
        return self
    
    def select_beneficiary_by_index(self, index: int):
        """Select a beneficiary by index (1-based)."""
        self.page.select_option(self.TRANSFER_BENEFICIARY_SELECT, index=index)
        return self
    
    def enter_transfer_amount(self, amount: str):
        """Enter transfer amount."""
        self.fill(self.TRANSFER_AMOUNT_INPUT, str(amount))
        return self
    
    def enter_transfer_description(self, description: str):
        """Enter transfer description."""
        self.fill(self.TRANSFER_DESCRIPTION_INPUT, description)
        return self
    
    def click_transfer(self):
        """Click the transfer button."""
        self.click(self.TRANSFER_BUTTON)
        return self
    
    def create_transfer(self, amount: str, description: str = ""):
        """
        Create a transfer (assumes beneficiary is already selected).
        
        Args:
            amount: Transfer amount
            description: Optional description
        """
        self.enter_transfer_amount(amount)
        if description:
            self.enter_transfer_description(description)
        self.click_transfer()
        return self
    
    def is_transfer_success_shown(self) -> bool:
        """Check if transfer success message is shown."""
        return self.is_visible(self.TRANSFER_SUCCESS)
    
    def get_transfer_error(self) -> str:
        """Get transfer error message."""
        if self.is_visible(self.TRANSFER_ERROR):
            return self.get_text(self.TRANSFER_ERROR)
        return ""
    
    # ============== History Actions ==============
    
    def open_history_panel(self):
        """Open the transaction history panel."""
        self.click(self.ACTION_HISTORY)
        self.wait_for_element(self.HISTORY_PANEL)
        return self
    
    def get_transactions_count(self) -> int:
        """Get number of transactions in the list."""
        items = self.page.locator(f"{self.TRANSACTIONS_LIST} .transaction-item")
        return items.count()
    
    def get_latest_transaction_description(self) -> str:
        """Get the description of the most recent transaction."""
        item = self.page.locator(f"{self.TRANSACTIONS_LIST} .transaction-item").first
        if item.is_visible():
            return item.locator(".transaction-description").text_content() or ""
        return ""
    
    def get_latest_transaction_amount(self) -> str:
        """Get the amount of the most recent transaction."""
        item = self.page.locator(f"{self.TRANSACTIONS_LIST} .transaction-item").first
        if item.is_visible():
            return item.locator(".transaction-amount").text_content() or ""
        return ""
