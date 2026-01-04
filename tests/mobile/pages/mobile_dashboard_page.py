"""
Mobile Dashboard Page Object

Page object for dashboard functionality on mobile viewport.
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support.ui import Select
from .mobile_base_page import MobileBasePage


class MobileDashboardPage(MobileBasePage):
    """Page object for mobile dashboard."""
    
    # Main dashboard elements
    BALANCE_DISPLAY = (By.ID, "balance-display")
    NAV_USERNAME = (By.ID, "nav-username")
    LOGOUT_BUTTON = (By.ID, "logout-button")
    
    # Mobile menu (hamburger)
    HAMBURGER_MENU = (By.CSS_SELECTOR, ".mobile-menu, .hamburger-menu, #mobile-menu")
    
    # Action cards
    ACTION_TRANSFER = (By.ID, "action-transfer")
    ACTION_BENEFICIARY = (By.ID, "action-beneficiary")
    ACTION_HISTORY = (By.ID, "action-history")
    
    # Beneficiary panel
    BENEFICIARY_PANEL = (By.ID, "beneficiaries-panel")
    BENEFICIARY_NAME_INPUT = (By.ID, "beneficiary-name")
    ACCOUNT_NUMBER_INPUT = (By.ID, "account-number")
    BANK_CODE_INPUT = (By.ID, "bank-code")
    ADD_BENEFICIARY_BUTTON = (By.ID, "add-beneficiary-button")
    BENEFICIARY_SUCCESS = (By.ID, "beneficiary-success")
    BENEFICIARY_ERROR = (By.ID, "beneficiary-error")
    BENEFICIARIES_LIST = (By.ID, "beneficiaries-list")
    BENEFICIARY_ITEMS = (By.CSS_SELECTOR, "#beneficiaries-list .beneficiary-item")
    
    # Transfer panel
    TRANSFER_PANEL = (By.ID, "transfer-panel")
    TRANSFER_BENEFICIARY_SELECT = (By.ID, "transfer-beneficiary")
    TRANSFER_AMOUNT_INPUT = (By.ID, "transfer-amount")
    TRANSFER_DESCRIPTION_INPUT = (By.ID, "transfer-description")
    TRANSFER_BUTTON = (By.ID, "transfer-button")
    TRANSFER_SUCCESS = (By.ID, "transfer-success")
    TRANSFER_ERROR = (By.ID, "transfer-error")
    
    # History panel
    HISTORY_PANEL = (By.ID, "history-panel")
    TRANSACTIONS_LIST = (By.ID, "transactions-list")
    TRANSACTION_ITEMS = (By.CSS_SELECTOR, "#transactions-list .transaction-item")
    
    def __init__(self, driver: WebDriver, base_url: str = "http://localhost:3000"):
        super().__init__(driver, base_url)
    
    def is_loaded(self) -> bool:
        """Check if dashboard is loaded."""
        return self.is_visible(*self.BALANCE_DISPLAY)
    
    def wait_for_load(self, timeout: int = 10):
        """Wait for dashboard to fully load."""
        self.wait_for_element(*self.BALANCE_DISPLAY, timeout)
        return self
    
    def get_balance(self) -> str:
        """Get displayed balance."""
        return self.get_text(*self.BALANCE_DISPLAY)
    
    def get_username(self) -> str:
        """Get displayed username."""
        return self.get_text(*self.NAV_USERNAME)
    
    def is_hamburger_menu_visible(self) -> bool:
        """Check if hamburger menu is visible (mobile viewport)."""
        return self.is_visible(*self.HAMBURGER_MENU)
    
    def tap_hamburger_menu(self):
        """Tap hamburger menu to open navigation."""
        if self.is_visible(*self.HAMBURGER_MENU):
            self.tap(*self.HAMBURGER_MENU)
        return self
    
    def logout(self):
        """Logout from the application."""
        self.tap(*self.LOGOUT_BUTTON)
        return self
    
    # ============== Beneficiary Actions ==============
    
    def open_beneficiary_panel(self):
        """Open add beneficiary panel."""
        self.tap(*self.ACTION_BENEFICIARY)
        self.wait_for_element(*self.BENEFICIARY_PANEL)
        return self
    
    def add_beneficiary(self, name: str, account_number: str, bank_code: str):
        """Add a new beneficiary."""
        self.fill(*self.BENEFICIARY_NAME_INPUT, name)
        self.fill(*self.ACCOUNT_NUMBER_INPUT, account_number)
        self.fill(*self.BANK_CODE_INPUT, bank_code)
        self.tap(*self.ADD_BENEFICIARY_BUTTON)
        return self
    
    def is_beneficiary_success_shown(self) -> bool:
        """Check if success message is shown."""
        return self.is_visible(*self.BENEFICIARY_SUCCESS)
    
    def get_beneficiary_error(self) -> str:
        """Get beneficiary error message."""
        if self.is_visible(*self.BENEFICIARY_ERROR):
            return self.get_text(*self.BENEFICIARY_ERROR)
        return ""
    
    def get_beneficiaries_count(self) -> int:
        """Get number of beneficiaries."""
        items = self.find_all(*self.BENEFICIARY_ITEMS)
        return len(items)
    
    # ============== Transfer Actions ==============
    
    def open_transfer_panel(self):
        """Open transfer panel."""
        self.tap(*self.ACTION_TRANSFER)
        self.wait_for_element(*self.TRANSFER_PANEL)
        return self
    
    def select_beneficiary_by_index(self, index: int):
        """Select beneficiary from dropdown by index."""
        select = Select(self.find(*self.TRANSFER_BENEFICIARY_SELECT))
        select.select_by_index(index)
        return self
    
    def enter_transfer_amount(self, amount: str):
        """Enter transfer amount."""
        self.fill(*self.TRANSFER_AMOUNT_INPUT, str(amount))
        return self
    
    def enter_transfer_description(self, description: str):
        """Enter transfer description."""
        self.fill(*self.TRANSFER_DESCRIPTION_INPUT, description)
        return self
    
    def tap_transfer_button(self):
        """Tap transfer button."""
        self.tap(*self.TRANSFER_BUTTON)
        return self
    
    def create_transfer(self, amount: str, description: str = ""):
        """Create a transfer (assumes beneficiary is selected)."""
        self.enter_transfer_amount(amount)
        if description:
            self.enter_transfer_description(description)
        self.tap_transfer_button()
        return self
    
    def is_transfer_success_shown(self) -> bool:
        """Check if transfer success message is shown."""
        return self.is_visible(*self.TRANSFER_SUCCESS)
    
    def get_transfer_error(self) -> str:
        """Get transfer error message."""
        if self.is_visible(*self.TRANSFER_ERROR):
            return self.get_text(*self.TRANSFER_ERROR)
        return ""
    
    def is_transfer_confirmation_visible(self) -> bool:
        """Check if transfer confirmation is visible."""
        return self.is_transfer_success_shown()
    
    # ============== History Actions ==============
    
    def open_history_panel(self):
        """Open transaction history panel."""
        self.tap(*self.ACTION_HISTORY)
        self.wait_for_element(*self.HISTORY_PANEL)
        return self
    
    def get_transaction_count(self) -> int:
        """Get number of transactions in history."""
        items = self.find_all(*self.TRANSACTION_ITEMS)
        return len(items)
    
    def get_latest_transaction_amount(self) -> str:
        """Get amount of latest transaction."""
        items = self.find_all(*self.TRANSACTION_ITEMS)
        if items:
            amount_elem = items[0].find_element(By.CSS_SELECTOR, ".transaction-amount")
            return amount_elem.text
        return ""
