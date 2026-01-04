"""
API Client Utility

Provides a reusable API client for test data setup and API testing.
"""

import requests
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class MockBankAPIClient:
    """API client for MockBank API interactions."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session = requests.Session()
        self.token: Optional[str] = None
    
    def _request(self, method: str, endpoint: str, **kwargs) -> requests.Response:
        """Make an API request."""
        url = f"{self.base_url}{endpoint}"
        headers = kwargs.pop("headers", {})
        
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        
        headers.setdefault("Content-Type", "application/json")
        
        response = self.session.request(method, url, headers=headers, **kwargs)
        logger.debug(f"{method} {url} -> {response.status_code}")
        return response
    
    def get(self, endpoint: str, **kwargs) -> requests.Response:
        return self._request("GET", endpoint, **kwargs)
    
    def post(self, endpoint: str, **kwargs) -> requests.Response:
        return self._request("POST", endpoint, **kwargs)
    
    def put(self, endpoint: str, **kwargs) -> requests.Response:
        return self._request("PUT", endpoint, **kwargs)
    
    def delete(self, endpoint: str, **kwargs) -> requests.Response:
        return self._request("DELETE", endpoint, **kwargs)
    
    # ============== Auth Methods ==============
    
    def register(self, username: str, email: str, password: str) -> requests.Response:
        """Register a new user."""
        return self.post("/auth/register", json={
            "username": username,
            "email": email,
            "password": password
        })
    
    def login(self, username: str, password: str) -> requests.Response:
        """Login and store token."""
        response = self.post("/auth/login", json={
            "username": username,
            "password": password
        })
        if response.status_code == 200:
            self.token = response.json().get("access_token")
        return response
    
    def get_me(self) -> requests.Response:
        """Get current user profile."""
        return self.get("/auth/me")
    
    def logout(self):
        """Clear authentication token."""
        self.token = None
    
    # ============== Beneficiary Methods ==============
    
    def create_beneficiary(self, name: str, account_number: str, bank_code: str) -> requests.Response:
        """Create a new beneficiary."""
        return self.post("/beneficiaries", json={
            "name": name,
            "account_number": account_number,
            "bank_code": bank_code
        })
    
    def list_beneficiaries(self) -> requests.Response:
        """List all beneficiaries."""
        return self.get("/beneficiaries")
    
    def delete_beneficiary(self, beneficiary_id: int) -> requests.Response:
        """Delete a beneficiary."""
        return self.delete(f"/beneficiaries/{beneficiary_id}")
    
    # ============== Transfer Methods ==============
    
    def create_transfer(self, beneficiary_id: int, amount: float, description: str = None) -> requests.Response:
        """Create a transfer."""
        data = {
            "beneficiary_id": beneficiary_id,
            "amount": amount
        }
        if description:
            data["description"] = description
        return self.post("/transfers", json=data)
    
    def list_transfers(self) -> requests.Response:
        """List all transfers."""
        return self.get("/transfers")
    
    # ============== Transaction Methods ==============
    
    def list_transactions(self, limit: int = 50) -> requests.Response:
        """List transactions."""
        return self.get(f"/transactions?limit={limit}")
    
    # ============== Health Check ==============
    
    def health_check(self) -> requests.Response:
        """Check API health."""
        return self.get("/health")


class APITestHelper:
    """Helper class for setting up test data via API."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.client = MockBankAPIClient(base_url)
        self._created_users = []
    
    def create_test_user(self, username: str = None, email: str = None, password: str = "TestPass123") -> dict:
        """Create a test user and return credentials."""
        import uuid
        
        username = username or f"testuser_{uuid.uuid4().hex[:8]}"
        email = email or f"{username}@test.com"
        
        response = self.client.register(username, email, password)
        if response.status_code == 201:
            self._created_users.append(username)
            return {
                "username": username,
                "email": email,
                "password": password,
                "user_data": response.json()
            }
        raise Exception(f"Failed to create user: {response.json()}")
    
    def setup_user_with_beneficiary(self, username: str = None) -> dict:
        """Create a user with a beneficiary already set up."""
        user = self.create_test_user(username)
        
        # Login
        self.client.login(user["username"], user["password"])
        
        # Create beneficiary
        beneficiary_response = self.client.create_beneficiary(
            name="Test Beneficiary",
            account_number="1234567890",
            bank_code="TESTBANK001"
        )
        
        if beneficiary_response.status_code == 201:
            user["beneficiary"] = beneficiary_response.json()
        
        return user
    
    def cleanup(self):
        """Clean up created test data."""
        # Note: In a real scenario, you'd want to delete test users
        # For this demo, we'll just clear the list
        self._created_users.clear()
        self.client.logout()
