"""
Mobile Login Page Object

Page object for login functionality on mobile viewport.
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from .mobile_base_page import MobileBasePage


class MobileLoginPage(MobileBasePage):
    """Page object for mobile login page."""
    
    # Locators
    USERNAME_INPUT = (By.ID, "login-username")
    PASSWORD_INPUT = (By.ID, "login-password")
    LOGIN_BUTTON = (By.ID, "login-button")
    ERROR_MESSAGE = (By.ID, "login-error")
    REGISTER_LINK = (By.ID, "show-register")
    LOGO = (By.CSS_SELECTOR, ".logo h1")
    
    # Dashboard indicator (to confirm login success)
    BALANCE_DISPLAY = (By.ID, "balance-display")
    
    def __init__(self, driver: WebDriver, base_url: str = "http://localhost:3000"):
        super().__init__(driver, base_url)
    
    def navigate(self):
        """Navigate to login page."""
        super().navigate("")
        return self
    
    def is_loaded(self) -> bool:
        """Check if login page is loaded."""
        return self.is_visible(*self.LOGIN_BUTTON)
    
    def enter_username(self, username: str):
        """Enter username."""
        self.fill(*self.USERNAME_INPUT, username)
        return self
    
    def enter_password(self, password: str):
        """Enter password."""
        self.fill(*self.PASSWORD_INPUT, password)
        return self
    
    def tap_login_button(self):
        """Tap the login button."""
        self.tap(*self.LOGIN_BUTTON)
        return self
    
    def login(self, username: str, password: str):
        """Perform complete login flow."""
        self.enter_username(username)
        self.enter_password(password)
        self.tap_login_button()
        return self
    
    def wait_for_dashboard(self, timeout: int = 10):
        """Wait for dashboard to load after login."""
        self.wait_for_element(*self.BALANCE_DISPLAY, timeout)
        return self
    
    def is_dashboard_visible(self) -> bool:
        """Check if dashboard is visible (login successful)."""
        return self.is_visible(*self.BALANCE_DISPLAY)
    
    def get_error_message(self) -> str:
        """Get error message text."""
        if self.is_visible(*self.ERROR_MESSAGE):
            return self.get_text(*self.ERROR_MESSAGE)
        return ""
    
    def is_error_displayed(self) -> bool:
        """Check if error message is displayed."""
        return self.is_visible(*self.ERROR_MESSAGE)
    
    def get_logo_text(self) -> str:
        """Get logo text."""
        return self.get_text(*self.LOGO)
    
    def tap_register_link(self):
        """Tap the register link."""
        self.tap(*self.REGISTER_LINK)
        return self
