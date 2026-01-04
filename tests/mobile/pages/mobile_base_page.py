"""
Mobile Base Page Object

Base class for Selenium-based mobile page objects.
"""

from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException


class MobileBasePage:
    """Base class for mobile page objects using Selenium."""
    
    def __init__(self, driver: WebDriver, base_url: str = "http://localhost:3000"):
        self.driver = driver
        self.base_url = base_url
        self.timeout = 10
    
    def navigate(self, path: str = ""):
        """Navigate to a URL."""
        url = f"{self.base_url}{path}"
        self.driver.get(url)
        return self
    
    def wait_for_element(self, by: By, selector: str, timeout: int = None):
        """Wait for an element to be visible."""
        wait = WebDriverWait(self.driver, timeout or self.timeout)
        return wait.until(EC.visibility_of_element_located((by, selector)))
    
    def wait_for_clickable(self, by: By, selector: str, timeout: int = None):
        """Wait for an element to be clickable."""
        wait = WebDriverWait(self.driver, timeout or self.timeout)
        return wait.until(EC.element_to_be_clickable((by, selector)))
    
    def is_visible(self, by: By, selector: str) -> bool:
        """Check if element is visible."""
        try:
            element = self.driver.find_element(by, selector)
            return element.is_displayed()
        except:
            return False
    
    def find(self, by: By, selector: str):
        """Find an element."""
        return self.driver.find_element(by, selector)
    
    def find_all(self, by: By, selector: str):
        """Find all matching elements."""
        return self.driver.find_elements(by, selector)
    
    def click(self, by: By, selector: str):
        """Click an element."""
        element = self.wait_for_clickable(by, selector)
        element.click()
        return self
    
    def fill(self, by: By, selector: str, value: str):
        """Fill an input field."""
        element = self.wait_for_element(by, selector)
        element.clear()
        element.send_keys(value)
        return self
    
    def get_text(self, by: By, selector: str) -> str:
        """Get text content of an element."""
        element = self.wait_for_element(by, selector)
        return element.text
    
    def get_attribute(self, by: By, selector: str, attribute: str) -> str:
        """Get attribute value of an element."""
        element = self.wait_for_element(by, selector)
        return element.get_attribute(attribute) or ""
    
    def scroll_to_element(self, by: By, selector: str):
        """Scroll element into view."""
        element = self.find(by, selector)
        self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
        return self
    
    def tap(self, by: By, selector: str):
        """Tap an element (alias for click on mobile)."""
        return self.click(by, selector)
    
    def swipe_up(self):
        """Swipe up gesture (scroll down)."""
        self.driver.execute_script("window.scrollBy(0, 300);")
        return self
    
    def swipe_down(self):
        """Swipe down gesture (scroll up)."""
        self.driver.execute_script("window.scrollBy(0, -300);")
        return self
    
    def screenshot(self, path: str):
        """Take a screenshot."""
        self.driver.save_screenshot(path)
        return path
