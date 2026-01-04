"""
API Tests - Transfers

Tests for fund transfer operations.
"""

import pytest


class TestTransferCreate:
    """Tests for creating transfers."""
    
    @pytest.mark.smoke
    @pytest.mark.api
    @pytest.mark.p0
    def test_create_transfer_with_valid_data(self, user_with_beneficiary, test_transfer_data):
        """
        Test Case: TC-TXF-001
        Verify that a user can initiate a funds transfer.
        
        Preconditions:
            - User is authenticated
            - User has a saved beneficiary
            - User has sufficient balance
        
        Steps:
            1. POST /transfers with valid transfer data
        
        Expected Result:
            - Status code 201
            - Transfer record is created
            - Status is 'completed'
        """
        client, user = user_with_beneficiary
        beneficiary_id = user["beneficiary"]["id"]
        
        # Execute
        response = client.create_transfer(
            beneficiary_id,
            test_transfer_data["amount"],
            test_transfer_data["description"]
        )
        
        # Verify
        assert response.status_code == 201, f"Expected 201, got {response.status_code}"
        
        data = response.json()
        assert data["beneficiary_id"] == beneficiary_id
        assert data["amount"] == test_transfer_data["amount"]
        assert data["status"] == "completed", "Transfer should be completed"
        assert "id" in data, "Response should include transfer ID"
        assert "created_at" in data, "Response should include creation timestamp"
    
    @pytest.mark.api
    @pytest.mark.negative
    @pytest.mark.p0
    def test_transfer_with_insufficient_balance(self, user_with_beneficiary):
        """
        Test Case: TC-TXF-002
        Verify that transfer fails with insufficient balance.
        
        Preconditions:
            - User is authenticated
            - User has a saved beneficiary
            - Transfer amount exceeds user balance
        
        Steps:
            1. POST /transfers with amount > user balance
        
        Expected Result:
            - Status code 400
            - Error indicates insufficient balance
        """
        client, user = user_with_beneficiary
        beneficiary_id = user["beneficiary"]["id"]
        
        # User has $10,000 initial balance, try to transfer more
        excessive_amount = 999999.99
        
        # Execute
        response = client.create_transfer(
            beneficiary_id,
            excessive_amount
        )
        
        # Verify
        assert response.status_code == 400, f"Expected 400, got {response.status_code}"
        
        data = response.json()
        assert "insufficient" in data["detail"].lower() or "balance" in data["detail"].lower()
    
    @pytest.mark.api
    @pytest.mark.negative
    @pytest.mark.p1
    def test_transfer_to_invalid_beneficiary(self, authenticated_client, test_transfer_data):
        """
        Test Case: TC-TXF-003
        Verify that transfer to non-existent beneficiary fails.
        
        Preconditions:
            - User is authenticated
        
        Steps:
            1. POST /transfers with invalid beneficiary_id
        
        Expected Result:
            - Status code 404
        """
        client, _ = authenticated_client
        
        # Execute with invalid beneficiary
        response = client.create_transfer(
            99999,  # Non-existent beneficiary
            test_transfer_data["amount"]
        )
        
        # Verify
        assert response.status_code == 404, f"Expected 404, got {response.status_code}"
    
    @pytest.mark.api
    @pytest.mark.negative
    @pytest.mark.p2
    def test_transfer_with_zero_amount(self, user_with_beneficiary):
        """
        Test Case: TC-TXF-004
        Verify that transfer with zero amount fails.
        
        Preconditions:
            - User is authenticated
            - User has a saved beneficiary
        
        Steps:
            1. POST /transfers with amount = 0
        
        Expected Result:
            - Status code 422 (validation error)
        """
        client, user = user_with_beneficiary
        beneficiary_id = user["beneficiary"]["id"]
        
        # Execute with zero amount
        response = client.create_transfer(beneficiary_id, 0)
        
        # Verify
        assert response.status_code == 422, f"Expected 422, got {response.status_code}"
    
    @pytest.mark.api
    @pytest.mark.negative
    @pytest.mark.p2
    def test_transfer_with_negative_amount(self, user_with_beneficiary):
        """
        Test Case: TC-TXF-005
        Verify that transfer with negative amount fails.
        
        Preconditions:
            - User is authenticated
            - User has a saved beneficiary
        
        Steps:
            1. POST /transfers with negative amount
        
        Expected Result:
            - Status code 422 (validation error)
        """
        client, user = user_with_beneficiary
        beneficiary_id = user["beneficiary"]["id"]
        
        # Execute with negative amount
        response = client.create_transfer(beneficiary_id, -100)
        
        # Verify
        assert response.status_code == 422, f"Expected 422, got {response.status_code}"
    
    @pytest.mark.api
    @pytest.mark.regression
    @pytest.mark.p1
    def test_transfer_updates_user_balance(self, user_with_beneficiary, test_transfer_data):
        """
        Test Case: TC-TXF-006
        Verify that user balance is updated after transfer.
        
        Preconditions:
            - User is authenticated
            - User has a saved beneficiary
        
        Steps:
            1. Get user's current balance
            2. Create a transfer
            3. Get user's new balance
        
        Expected Result:
            - New balance = original balance - transfer amount
        """
        client, user = user_with_beneficiary
        beneficiary_id = user["beneficiary"]["id"]
        
        # Get initial balance
        me_response = client.get_me()
        initial_balance = me_response.json()["balance"]
        
        # Execute transfer
        transfer_amount = test_transfer_data["amount"]
        client.create_transfer(beneficiary_id, transfer_amount)
        
        # Get new balance
        me_response = client.get_me()
        new_balance = me_response.json()["balance"]
        
        # Verify
        expected_balance = initial_balance - transfer_amount
        assert abs(new_balance - expected_balance) < 0.01, \
            f"Expected balance {expected_balance}, got {new_balance}"


class TestTransferList:
    """Tests for listing transfers."""
    
    @pytest.mark.api
    @pytest.mark.regression
    @pytest.mark.p1
    def test_list_transfers_empty(self, authenticated_client):
        """
        Test Case: TC-TXF-007
        Verify that listing transfers returns empty for new user.
        
        Preconditions:
            - User is authenticated
            - User has no transfers
        
        Steps:
            1. GET /transfers
        
        Expected Result:
            - Status code 200
            - Response is an empty list
        """
        client, _ = authenticated_client
        
        # Execute
        response = client.list_transfers()
        
        # Verify
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert isinstance(data, list), "Response should be a list"
        assert len(data) == 0, "New user should have no transfers"
    
    @pytest.mark.api
    @pytest.mark.regression
    @pytest.mark.p1
    def test_list_transfers_with_data(self, user_with_beneficiary, test_transfer_data):
        """
        Test Case: TC-TXF-008
        Verify that listing transfers returns created transfers.
        
        Preconditions:
            - User is authenticated
            - User has at least one transfer
        
        Steps:
            1. Create a transfer
            2. GET /transfers
        
        Expected Result:
            - Status code 200
            - Response contains the created transfer
        """
        client, user = user_with_beneficiary
        beneficiary_id = user["beneficiary"]["id"]
        
        # Setup - Create a transfer
        create_response = client.create_transfer(
            beneficiary_id,
            test_transfer_data["amount"],
            test_transfer_data["description"]
        )
        transfer_id = create_response.json()["id"]
        
        # Execute
        response = client.list_transfers()
        
        # Verify
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert len(data) >= 1, "Should have at least one transfer"
        
        # Find our transfer
        transfer = next((t for t in data if t["id"] == transfer_id), None)
        assert transfer is not None, "Created transfer should be in the list"
        assert transfer["amount"] == test_transfer_data["amount"]


class TestTransactions:
    """Tests for transaction history."""
    
    @pytest.mark.api
    @pytest.mark.regression
    @pytest.mark.p1
    def test_transfer_creates_transaction_record(self, user_with_beneficiary, test_transfer_data):
        """
        Test Case: TC-TXN-001
        Verify that a transfer creates a transaction record.
        
        Preconditions:
            - User is authenticated
            - User has a saved beneficiary
        
        Steps:
            1. Create a transfer
            2. GET /transactions
        
        Expected Result:
            - A debit transaction is created
            - Transaction amount matches transfer amount
        """
        client, user = user_with_beneficiary
        beneficiary_id = user["beneficiary"]["id"]
        
        # Setup - Create a transfer
        client.create_transfer(
            beneficiary_id,
            test_transfer_data["amount"],
            test_transfer_data["description"]
        )
        
        # Execute - Get transactions
        response = client.list_transactions()
        
        # Verify
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        data = response.json()
        assert len(data) >= 1, "Should have at least one transaction"
        
        # Find our transaction
        txn = data[0]  # Most recent should be first
        assert txn["type"] == "debit", "Transfer should create debit transaction"
        assert txn["amount"] == test_transfer_data["amount"]
    
    @pytest.mark.api
    @pytest.mark.regression
    @pytest.mark.p1
    def test_transaction_includes_balance_after(self, user_with_beneficiary, test_transfer_data):
        """
        Test Case: TC-TXN-002
        Verify that transaction includes balance_after field.
        
        Preconditions:
            - User is authenticated
        
        Steps:
            1. Create a transfer
            2. GET /transactions
        
        Expected Result:
            - Transaction includes accurate balance_after
        """
        client, user = user_with_beneficiary
        beneficiary_id = user["beneficiary"]["id"]
        
        # Get initial balance
        me_response = client.get_me()
        initial_balance = me_response.json()["balance"]
        
        # Create transfer
        client.create_transfer(
            beneficiary_id,
            test_transfer_data["amount"]
        )
        
        # Get transactions
        response = client.list_transactions()
        data = response.json()
        
        # Verify
        txn = data[0]
        expected_balance_after = initial_balance - test_transfer_data["amount"]
        assert abs(txn["balance_after"] - expected_balance_after) < 0.01, \
            f"Expected balance_after {expected_balance_after}, got {txn['balance_after']}"
