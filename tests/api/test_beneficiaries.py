"""
API Tests - Beneficiaries

Tests for beneficiary CRUD operations.
"""

import pytest


class TestBeneficiaryCreate:
    """Tests for creating beneficiaries."""
    
    @pytest.mark.smoke
    @pytest.mark.api
    @pytest.mark.p0
    def test_create_beneficiary_with_valid_data(self, authenticated_client, test_beneficiary_data):
        """
        Test Case: TC-BEN-001
        Verify that a user can add a beneficiary with valid details.
        
        Preconditions:
            - User is authenticated
        
        Steps:
            1. POST /beneficiaries with valid beneficiary data
        
        Expected Result:
            - Status code 201
            - Response contains beneficiary details
            - Beneficiary is associated with the user
        """
        client, user = authenticated_client
        
        # Execute
        response = client.create_beneficiary(
            test_beneficiary_data["name"],
            test_beneficiary_data["account_number"],
            test_beneficiary_data["bank_code"]
        )
        
        # Verify
        assert response.status_code == 201, f"Expected 201, got {response.status_code}"
        
        data = response.json()
        assert data["name"] == test_beneficiary_data["name"]
        assert data["account_number"] == test_beneficiary_data["account_number"]
        assert data["bank_code"] == test_beneficiary_data["bank_code"]
        assert data["user_id"] == user["user_data"]["id"]
        assert "id" in data, "Response should include beneficiary ID"
        assert "created_at" in data, "Response should include creation timestamp"
    
    @pytest.mark.api
    @pytest.mark.negative
    @pytest.mark.p1
    def test_create_beneficiary_missing_name(self, authenticated_client, test_beneficiary_data):
        """
        Test Case: TC-BEN-002
        Verify that beneficiary creation fails when name is missing.
        
        Preconditions:
            - User is authenticated
        
        Steps:
            1. POST /beneficiaries without name field
        
        Expected Result:
            - Status code 422 (validation error)
        """
        client, _ = authenticated_client
        
        # Execute without name
        response = client.post("/beneficiaries", json={
            "account_number": test_beneficiary_data["account_number"],
            "bank_code": test_beneficiary_data["bank_code"]
        })
        
        # Verify
        assert response.status_code == 422, f"Expected 422, got {response.status_code}"
    
    @pytest.mark.api
    @pytest.mark.negative
    @pytest.mark.p1
    def test_create_beneficiary_missing_account_number(self, authenticated_client, test_beneficiary_data):
        """
        Test Case: TC-BEN-003
        Verify that beneficiary creation fails when account number is missing.
        
        Preconditions:
            - User is authenticated
        
        Steps:
            1. POST /beneficiaries without account_number field
        
        Expected Result:
            - Status code 422 (validation error)
        """
        client, _ = authenticated_client
        
        # Execute without account_number
        response = client.post("/beneficiaries", json={
            "name": test_beneficiary_data["name"],
            "bank_code": test_beneficiary_data["bank_code"]
        })
        
        # Verify
        assert response.status_code == 422, f"Expected 422, got {response.status_code}"
    
    @pytest.mark.api
    @pytest.mark.negative
    @pytest.mark.p2
    def test_create_duplicate_beneficiary(self, authenticated_client, test_beneficiary_data):
        """
        Test Case: TC-BEN-004
        Verify that duplicate beneficiary creation is rejected.
        
        Preconditions:
            - User is authenticated
            - A beneficiary with the same account number exists
        
        Steps:
            1. Create a beneficiary
            2. Try to create another with the same account number
        
        Expected Result:
            - Status code 400
            - Error indicates duplicate
        """
        client, _ = authenticated_client
        
        # Create first beneficiary
        client.create_beneficiary(
            test_beneficiary_data["name"],
            test_beneficiary_data["account_number"],
            test_beneficiary_data["bank_code"]
        )
        
        # Try to create duplicate
        response = client.create_beneficiary(
            "Different Name",
            test_beneficiary_data["account_number"],  # Same account number
            test_beneficiary_data["bank_code"]
        )
        
        # Verify
        assert response.status_code == 400, f"Expected 400, got {response.status_code}"
        
        data = response.json()
        assert "already" in data["detail"].lower() or "exists" in data["detail"].lower()
    
    @pytest.mark.api
    @pytest.mark.negative
    @pytest.mark.p2
    def test_create_beneficiary_short_account_number(self, authenticated_client, test_beneficiary_data):
        """
        Test Case: TC-BEN-005
        Verify that account numbers too short are rejected.
        
        Preconditions:
            - User is authenticated
        
        Steps:
            1. POST /beneficiaries with account number < 10 digits
        
        Expected Result:
            - Status code 422 (validation error)
        """
        client, _ = authenticated_client
        
        # Execute with short account number
        response = client.create_beneficiary(
            test_beneficiary_data["name"],
            "123",  # Too short
            test_beneficiary_data["bank_code"]
        )
        
        # Verify
        assert response.status_code == 422, f"Expected 422, got {response.status_code}"


class TestBeneficiaryList:
    """Tests for listing beneficiaries."""
    
    @pytest.mark.api
    @pytest.mark.regression
    @pytest.mark.p1
    def test_list_beneficiaries_empty(self, authenticated_client):
        """
        Test Case: TC-BEN-006
        Verify that listing beneficiaries returns empty list for new user.
        
        Preconditions:
            - User is authenticated
            - User has no beneficiaries
        
        Steps:
            1. GET /beneficiaries
        
        Expected Result:
            - Status code 200
            - Response is an empty list
        """
        client, _ = authenticated_client
        
        # Execute
        response = client.list_beneficiaries()
        
        # Verify
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert isinstance(data, list), "Response should be a list"
        assert len(data) == 0, "New user should have no beneficiaries"
    
    @pytest.mark.api
    @pytest.mark.regression
    @pytest.mark.p1
    def test_list_beneficiaries_with_data(self, authenticated_client, test_beneficiary_data):
        """
        Test Case: TC-BEN-007
        Verify that listing beneficiaries returns created beneficiaries.
        
        Preconditions:
            - User is authenticated
            - User has at least one beneficiary
        
        Steps:
            1. Create a beneficiary
            2. GET /beneficiaries
        
        Expected Result:
            - Status code 200
            - Response contains the created beneficiary
        """
        client, _ = authenticated_client
        
        # Setup - Create a beneficiary
        client.create_beneficiary(
            test_beneficiary_data["name"],
            test_beneficiary_data["account_number"],
            test_beneficiary_data["bank_code"]
        )
        
        # Execute
        response = client.list_beneficiaries()
        
        # Verify
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert len(data) >= 1, "Should have at least one beneficiary"
        
        # Find our beneficiary
        beneficiary = next(
            (b for b in data if b["account_number"] == test_beneficiary_data["account_number"]),
            None
        )
        assert beneficiary is not None, "Created beneficiary should be in the list"
        assert beneficiary["name"] == test_beneficiary_data["name"]


class TestBeneficiaryDelete:
    """Tests for deleting beneficiaries."""
    
    @pytest.mark.api
    @pytest.mark.regression
    @pytest.mark.p1
    def test_delete_beneficiary_success(self, authenticated_client, test_beneficiary_data):
        """
        Test Case: TC-BEN-008
        Verify that a user can delete their beneficiary.
        
        Preconditions:
            - User is authenticated
            - User has a beneficiary
        
        Steps:
            1. Create a beneficiary
            2. DELETE /beneficiaries/{id}
            3. Verify beneficiary is removed
        
        Expected Result:
            - Status code 204
            - Beneficiary no longer appears in list
        """
        client, _ = authenticated_client
        
        # Setup - Create a beneficiary
        create_response = client.create_beneficiary(
            test_beneficiary_data["name"],
            test_beneficiary_data["account_number"],
            test_beneficiary_data["bank_code"]
        )
        beneficiary_id = create_response.json()["id"]
        
        # Execute - Delete
        response = client.delete_beneficiary(beneficiary_id)
        
        # Verify
        assert response.status_code == 204, f"Expected 204, got {response.status_code}"
        
        # Verify it's gone from the list
        list_response = client.list_beneficiaries()
        beneficiaries = list_response.json()
        ids = [b["id"] for b in beneficiaries]
        assert beneficiary_id not in ids, "Deleted beneficiary should not be in list"
    
    @pytest.mark.api
    @pytest.mark.negative
    @pytest.mark.regression
    @pytest.mark.p1
    def test_delete_nonexistent_beneficiary(self, authenticated_client):
        """
        Test Case: TC-BEN-009
        Verify that deleting a non-existent beneficiary fails.
        
        Preconditions:
            - User is authenticated
        
        Steps:
            1. DELETE /beneficiaries/{nonexistent_id}
        
        Expected Result:
            - Status code 404
        """
        client, _ = authenticated_client
        
        # Execute - Try to delete non-existent beneficiary
        response = client.delete_beneficiary(99999)
        
        # Verify
        assert response.status_code == 404, f"Expected 404, got {response.status_code}"
