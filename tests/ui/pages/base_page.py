"""
Base Page Object

Provides common functionality for all page objects.
"""

from playwright.sync_api import Page, expect


class BasePage:
    """Base class for all page objects."""
    
    def __init__(self, page: Page):
        self.page = page
        self.timeout = 10000  # Default timeout in ms
    
    def wait_for_load(self):
        """Wait for page to be fully loaded."""
        self.page.wait_for_load_state("domcontentloaded")
    
    def get_title(self) -> str:
        """Get page title."""
        return self.page.title()
    
    def get_url(self) -> str:
        """Get current URL."""
        return self.page.url
    
    def is_visible(self, selector: str) -> bool:
        """Check if element is visible."""
        try:
            return self.page.locator(selector).is_visible(timeout=self.timeout)
        except:
            return False
    
    def wait_for_element(self, selector: str, timeout: int = None):
        """Wait for element to be visible."""
        self.page.wait_for_selector(selector, timeout=timeout or self.timeout)
    
    def click(self, selector: str):
        """Click an element."""
        self.page.click(selector)
    
    def fill(self, selector: str, value: str):
        """Fill an input field."""
        self.page.fill(selector, value)
    
    def get_text(self, selector: str) -> str:
        """Get text content of an element."""
        return self.page.locator(selector).text_content() or ""
    
    def screenshot(self, path: str):
        """Take a screenshot."""
        self.page.screenshot(path=path, full_page=True)
