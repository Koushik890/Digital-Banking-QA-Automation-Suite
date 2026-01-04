"""
API Tests - Authentication

Tests for login, registration, and token validation.
"""

import pytest


class TestAuthLogin:
    """Tests for the login endpoint."""
    
    @pytest.mark.smoke
    @pytest.mark.api
    @pytest.mark.p0
    def test_login_with_valid_credentials(self, fresh_api_client, api_helper):
        """
        Test Case: TC-AUTH-001
        Verify that a user can login with valid credentials.
        
        Preconditions:
            - User account exists
        
        Steps:
            1. POST /auth/login with valid username and password
        
        Expected Result:
            - Status code 200
            - Response contains access_token
            - token_type is "bearer"
        """
        # Setup: Create a test user
        user = api_helper.create_test_user()
        
        # Execute
        response = fresh_api_client.login(user["username"], user["password"])
        
        # Verify
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert "access_token" in data, "Response should contain access_token"
        assert data["token_type"] == "bearer", "Token type should be bearer"
        assert len(data["access_token"]) > 0, "Access token should not be empty"
    
    @pytest.mark.smoke
    @pytest.mark.api
    @pytest.mark.negative
    @pytest.mark.p0
    def test_login_with_invalid_password(self, fresh_api_client, api_helper):
        """
        Test Case: TC-AUTH-002
        Verify that login fails with an invalid password.
        
        Preconditions:
            - User account exists
        
        Steps:
            1. POST /auth/login with valid username but wrong password
        
        Expected Result:
            - Status code 401
            - Error message indicates invalid credentials
        """
        # Setup
        user = api_helper.create_test_user()
        
        # Execute with wrong password
        response = fresh_api_client.login(user["username"], "WrongPassword123")
        
        # Verify
        assert response.status_code == 401, f"Expected 401, got {response.status_code}"
        
        data = response.json()
        assert "detail" in data, "Response should contain error detail"
        assert "invalid" in data["detail"].lower(), "Error should mention invalid credentials"
    
    @pytest.mark.api
    @pytest.mark.negative
    @pytest.mark.p1
    def test_login_with_nonexistent_user(self, fresh_api_client):
        """
        Test Case: TC-AUTH-003
        Verify that login fails for a non-existent user.
        
        Preconditions:
            - None
        
        Steps:
            1. POST /auth/login with a username that doesn't exist
        
        Expected Result:
            - Status code 401
            - Error message indicates invalid credentials
        """
        # Execute
        response = fresh_api_client.login("nonexistent_user_12345", "SomePassword123")
        
        # Verify
        assert response.status_code == 401, f"Expected 401, got {response.status_code}"
        
        data = response.json()
        assert "detail" in data, "Response should contain error detail"
    
    @pytest.mark.api
    @pytest.mark.negative
    @pytest.mark.p1
    def test_login_with_missing_password(self, fresh_api_client):
        """
        Test Case: TC-AUTH-004
        Verify that login fails when password is missing.
        
        Preconditions:
            - None
        
        Steps:
            1. POST /auth/login with username only (no password)
        
        Expected Result:
            - Status code 422 (validation error)
        """
        # Execute with missing password
        response = fresh_api_client.post("/auth/login", json={"username": "testuser"})
        
        # Verify - FastAPI returns 422 for validation errors
        assert response.status_code == 422, f"Expected 422, got {response.status_code}"
    
    @pytest.mark.api
    @pytest.mark.negative
    @pytest.mark.p1
    def test_login_with_empty_credentials(self, fresh_api_client):
        """
        Test Case: TC-AUTH-005
        Verify that login fails with empty credentials.
        
        Preconditions:
            - None
        
        Steps:
            1. POST /auth/login with empty username and password
        
        Expected Result:
            - Status code 422 or 401
        """
        # Execute
        response = fresh_api_client.post("/auth/login", json={"username": "", "password": ""})
        
        # Verify - Should fail validation or auth
        assert response.status_code in [401, 422], f"Expected 401 or 422, got {response.status_code}"


class TestAuthRegister:
    """Tests for the registration endpoint."""
    
    @pytest.mark.smoke
    @pytest.mark.api
    @pytest.mark.p0
    def test_register_new_user(self, fresh_api_client, test_user_data):
        """
        Test Case: TC-AUTH-006
        Verify that a new user can register successfully.
        
        Preconditions:
            - Username and email are not already registered
        
        Steps:
            1. POST /auth/register with valid user data
        
        Expected Result:
            - Status code 201
            - Response contains user details
            - Default balance is assigned
        """
        # Execute
        response = fresh_api_client.register(
            test_user_data["username"],
            test_user_data["email"],
            test_user_data["password"]
        )
        
        # Verify
        assert response.status_code == 201, f"Expected 201, got {response.status_code}"
        
        data = response.json()
        assert data["username"] == test_user_data["username"]
        assert data["email"] == test_user_data["email"]
        assert "balance" in data, "Response should include balance"
        assert data["balance"] > 0, "New user should have initial balance"
    
    @pytest.mark.api
    @pytest.mark.negative
    @pytest.mark.p1
    def test_register_duplicate_username(self, fresh_api_client, api_helper):
        """
        Test Case: TC-AUTH-007
        Verify that registration fails for duplicate username.
        
        Preconditions:
            - A user with the same username already exists
        
        Steps:
            1. Create a user
            2. Try to register another user with the same username
        
        Expected Result:
            - Status code 400
            - Error indicates username already exists
        """
        # Setup - Create first user
        user = api_helper.create_test_user()
        
        # Execute - Try to create with same username
        response = fresh_api_client.register(
            user["username"],
            "different@email.com",
            "DifferentPass123"
        )
        
        # Verify
        assert response.status_code == 400, f"Expected 400, got {response.status_code}"
        
        data = response.json()
        assert "already" in data["detail"].lower() or "registered" in data["detail"].lower()
    
    @pytest.mark.api
    @pytest.mark.negative
    @pytest.mark.p1
    def test_register_invalid_email_format(self, fresh_api_client, test_user_data):
        """
        Test Case: TC-AUTH-008
        Verify that registration fails with invalid email format.
        
        Preconditions:
            - None
        
        Steps:
            1. POST /auth/register with invalid email format
        
        Expected Result:
            - Status code 422 (validation error)
        """
        # Execute with invalid email
        response = fresh_api_client.register(
            test_user_data["username"],
            "not-a-valid-email",
            test_user_data["password"]
        )
        
        # Verify
        assert response.status_code == 422, f"Expected 422, got {response.status_code}"


class TestAuthTokenValidation:
    """Tests for token validation and protected endpoints."""
    
    @pytest.mark.api
    @pytest.mark.regression
    @pytest.mark.p1
    def test_access_protected_endpoint_with_valid_token(self, authenticated_client):
        """
        Test Case: TC-AUTH-009
        Verify that authenticated user can access protected endpoints.
        
        Preconditions:
            - User is logged in with valid token
        
        Steps:
            1. GET /auth/me with valid bearer token
        
        Expected Result:
            - Status code 200
            - Response contains user profile data
        """
        client, user = authenticated_client
        
        # Execute
        response = client.get_me()
        
        # Verify
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert data["username"] == user["username"]
        assert "balance" in data
    
    @pytest.mark.api
    @pytest.mark.negative
    @pytest.mark.regression
    @pytest.mark.p1
    def test_access_protected_endpoint_without_token(self, fresh_api_client):
        """
        Test Case: TC-AUTH-010
        Verify that unauthenticated requests are rejected.
        
        Preconditions:
            - No authentication token provided
        
        Steps:
            1. GET /auth/me without authorization header
        
        Expected Result:
            - Status code 401 or 403
        """
        # Execute without token
        response = fresh_api_client.get_me()
        
        # Verify
        assert response.status_code in [401, 403], f"Expected 401 or 403, got {response.status_code}"
    
    @pytest.mark.api
    @pytest.mark.negative
    @pytest.mark.regression
    @pytest.mark.p1
    def test_access_protected_endpoint_with_invalid_token(self, fresh_api_client):
        """
        Test Case: TC-AUTH-011
        Verify that invalid tokens are rejected.
        
        Preconditions:
            - None
        
        Steps:
            1. GET /auth/me with an invalid/expired token
        
        Expected Result:
            - Status code 401
        """
        # Set an invalid token
        fresh_api_client.token = "invalid.token.here"
        
        # Execute
        response = fresh_api_client.get_me()
        
        # Verify
        assert response.status_code == 401, f"Expected 401, got {response.status_code}"
