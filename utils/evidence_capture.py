"""
Evidence Capture Utility

Provides screenshot and log capture for test failure evidence.
"""

import os
from datetime import datetime
from pathlib import Path
from typing import Optional
import logging

logger = logging.getLogger(__name__)

REPORTS_DIR = Path("reports")
SCREENSHOTS_DIR = REPORTS_DIR / "screenshots"
LOGS_DIR = REPORTS_DIR / "logs"


def ensure_directories():
    """Ensure report directories exist."""
    SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    LOGS_DIR.mkdir(parents=True, exist_ok=True)


def generate_filename(test_name: str, extension: str) -> str:
    """Generate a unique filename with timestamp."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    # Clean test name for filename
    clean_name = test_name.replace("::", "_").replace("[", "_").replace("]", "").replace(" ", "_")
    return f"{clean_name}_{timestamp}.{extension}"


def capture_screenshot(page, test_name: str) -> Optional[str]:
    """
    Capture screenshot from Playwright page.
    
    Args:
        page: Playwright page object
        test_name: Name of the test for the filename
        
    Returns:
        Path to the saved screenshot, or None if failed
    """
    ensure_directories()
    
    try:
        filename = generate_filename(test_name, "png")
        filepath = SCREENSHOTS_DIR / filename
        page.screenshot(path=str(filepath), full_page=True)
        logger.info(f"Screenshot saved: {filepath}")
        return str(filepath)
    except Exception as e:
        logger.error(f"Failed to capture screenshot: {e}")
        return None


def capture_api_response(response, test_name: str) -> Optional[str]:
    """
    Save API response details for debugging.
    
    Args:
        response: requests.Response object
        test_name: Name of the test
        
    Returns:
        Path to the saved log file
    """
    ensure_directories()
    
    try:
        filename = generate_filename(test_name, "txt")
        filepath = LOGS_DIR / filename
        
        content = f"""API Response Log
================
Test: {test_name}
Timestamp: {datetime.now().isoformat()}

Request:
  Method: {response.request.method}
  URL: {response.request.url}
  Headers: {dict(response.request.headers)}
  Body: {response.request.body}

Response:
  Status Code: {response.status_code}
  Headers: {dict(response.headers)}
  Body: {response.text}
"""
        
        filepath.write_text(content)
        logger.info(f"API log saved: {filepath}")
        return str(filepath)
    except Exception as e:
        logger.error(f"Failed to save API response: {e}")
        return None


def save_test_log(test_name: str, log_content: str) -> Optional[str]:
    """
    Save arbitrary test log content.
    
    Args:
        test_name: Name of the test
        log_content: Log content to save
        
    Returns:
        Path to the saved log file
    """
    ensure_directories()
    
    try:
        filename = generate_filename(test_name, "log")
        filepath = LOGS_DIR / filename
        
        header = f"""Test Log
========
Test: {test_name}
Timestamp: {datetime.now().isoformat()}

"""
        filepath.write_text(header + log_content)
        logger.info(f"Test log saved: {filepath}")
        return str(filepath)
    except Exception as e:
        logger.error(f"Failed to save test log: {e}")
        return None


class EvidenceCollector:
    """
    Context manager for collecting test evidence.
    
    Usage:
        with EvidenceCollector("test_login") as evidence:
            # run test
            evidence.add_note("User logged in successfully")
            if page:
                evidence.capture_screenshot(page)
    """
    
    def __init__(self, test_name: str):
        self.test_name = test_name
        self.notes = []
        self.screenshots = []
        self.api_logs = []
        self.start_time = None
        self.end_time = None
    
    def __enter__(self):
        self.start_time = datetime.now()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.end_time = datetime.now()
        
        # If there was an exception, save evidence
        if exc_type is not None:
            self._save_failure_report(exc_type, exc_val)
        
        return False  # Don't suppress exceptions
    
    def add_note(self, note: str):
        """Add a note to the evidence."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.notes.append(f"[{timestamp}] {note}")
    
    def capture_screenshot(self, page) -> Optional[str]:
        """Capture and store a screenshot."""
        path = capture_screenshot(page, self.test_name)
        if path:
            self.screenshots.append(path)
        return path
    
    def capture_api_log(self, response) -> Optional[str]:
        """Capture and store API response."""
        path = capture_api_response(response, self.test_name)
        if path:
            self.api_logs.append(path)
        return path
    
    def _save_failure_report(self, exc_type, exc_val):
        """Save a comprehensive failure report."""
        ensure_directories()
        
        filename = generate_filename(self.test_name, "txt")
        filepath = LOGS_DIR / f"failure_{filename}"
        
        duration = (self.end_time - self.start_time).total_seconds() if self.end_time and self.start_time else 0
        
        content = f"""Test Failure Report
===================
Test: {self.test_name}
Start Time: {self.start_time.isoformat() if self.start_time else 'N/A'}
End Time: {self.end_time.isoformat() if self.end_time else 'N/A'}
Duration: {duration:.2f}s

Exception:
  Type: {exc_type.__name__ if exc_type else 'None'}
  Message: {str(exc_val) if exc_val else 'None'}

Notes:
{chr(10).join(self.notes) if self.notes else '  No notes recorded'}

Screenshots:
{chr(10).join(f'  - {s}' for s in self.screenshots) if self.screenshots else '  No screenshots captured'}

API Logs:
{chr(10).join(f'  - {l}' for l in self.api_logs) if self.api_logs else '  No API logs captured'}
"""
        
        filepath.write_text(content)
        logger.info(f"Failure report saved: {filepath}")
