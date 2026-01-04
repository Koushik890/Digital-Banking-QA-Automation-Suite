"""
Login Page Object

Page object for the MockBank login page.
"""

from playwright.sync_api import Page, expect
from .base_page import BasePage


class LoginPage(BasePage):
    """Page object for the login page."""
    
    # Locators - Using stable selectors (IDs preferred)
    USERNAME_INPUT = "#login-username"
    PASSWORD_INPUT = "#login-password"
    LOGIN_BUTTON = "#login-button"
    ERROR_MESSAGE = "#login-error"
    REGISTER_LINK = "#show-register"
    LOGO = ".logo h1"
    
    def __init__(self, page: Page, base_url: str = "http://localhost:3000"):
        super().__init__(page)
        self.base_url = base_url
    
    def navigate(self):
        """Navigate to the login page."""
        self.page.goto(self.base_url)
        self.wait_for_load()
        return self
    
    def is_loaded(self) -> bool:
        """Check if login page is loaded."""
        return self.is_visible(self.LOGIN_BUTTON)
    
    def enter_username(self, username: str):
        """Enter username."""
        self.fill(self.USERNAME_INPUT, username)
        return self
    
    def enter_password(self, password: str):
        """Enter password."""
        self.fill(self.PASSWORD_INPUT, password)
        return self
    
    def click_login(self):
        """Click the login button."""
        self.click(self.LOGIN_BUTTON)
        return self
    
    def login(self, username: str, password: str):
        """
        Perform login with given credentials.
        
        Args:
            username: User's username
            password: User's password
            
        Returns:
            self for chaining
        """
        self.enter_username(username)
        self.enter_password(password)
        self.click_login()
        return self
    
    def get_error_message(self) -> str:
        """Get the error message text."""
        if self.is_visible(self.ERROR_MESSAGE):
            return self.get_text(self.ERROR_MESSAGE)
        return ""
    
    def is_error_displayed(self) -> bool:
        """Check if error message is displayed."""
        return self.is_visible(self.ERROR_MESSAGE) and not self.page.locator(self.ERROR_MESSAGE).is_hidden()
    
    def click_register_link(self):
        """Click the register link."""
        self.click(self.REGISTER_LINK)
        return self
    
    def get_logo_text(self) -> str:
        """Get the logo text."""
        return self.get_text(self.LOGO)
