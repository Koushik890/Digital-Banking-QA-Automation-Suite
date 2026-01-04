"""
Database Tests - Transfer Integrity

SQL validation tests for transfer data integrity.
"""

import pytest


@pytest.mark.db
class TestTransferIntegrity:
    """Database integrity tests for transfers."""
    
    @pytest.mark.smoke
    @pytest.mark.p0
    def test_transfer_creates_database_record(self, user_with_beneficiary, db_helper):
        """
        Test Case: TC-DB-001
        Verify that a transfer creates a record in the database.
        
        Preconditions:
            - User with beneficiary exists
        
        Steps:
            1. Create a transfer via API
            2. Query the database for the transfer record
        
        Expected Result:
            - Transfer record exists in transfers table
            - All fields are populated correctly
        
        SQL Validation:
            SELECT * FROM transfers WHERE from_user_id = ? AND amount = ?
        """
        client, user = user_with_beneficiary
        user_id = user["user_data"]["id"]
        beneficiary_id = user["beneficiary"]["id"]
        amount = 150.50
        
        # Create transfer
        response = client.create_transfer(beneficiary_id, amount, "DB test transfer")
        assert response.status_code == 201
        
        # Validate in database
        assert db_helper.verify_transfer_created(user_id, beneficiary_id, amount), \
            "Transfer record should exist in database"
        
        # Get and validate transfer details
        transfers = db_helper.get_transfers_for_user(user_id)
        assert len(transfers) >= 1, "Should have at least one transfer"
        
        latest_transfer = transfers[0]
        assert latest_transfer["amount"] == amount
        assert latest_transfer["beneficiary_id"] == beneficiary_id
        assert latest_transfer["status"] == "completed"
    
    @pytest.mark.smoke
    @pytest.mark.p0
    def test_transfer_updates_user_balance_in_db(self, user_with_beneficiary, db_helper):
        """
        Test Case: TC-DB-002
        Verify that user balance is updated in database after transfer.
        
        Preconditions:
            - User with beneficiary exists
        
        Steps:
            1. Get initial balance from database
            2. Create a transfer
            3. Query new balance from database
        
        Expected Result:
            - New balance = initial balance - transfer amount
        
        SQL Validation:
            SELECT balance FROM users WHERE id = ?
        """
        client, user = user_with_beneficiary
        user_id = user["user_data"]["id"]
        beneficiary_id = user["beneficiary"]["id"]
        
        # Get initial balance
        initial_balance = db_helper.get_user_balance(user_id)
        
        # Create transfer
        amount = 200.00
        response = client.create_transfer(beneficiary_id, amount)
        assert response.status_code == 201
        
        # Validate balance updated
        expected_balance = initial_balance - amount
        assert db_helper.verify_balance_after_transfer(user_id, expected_balance), \
            f"Balance should be {expected_balance} after transfer"
    
    @pytest.mark.regression
    @pytest.mark.p1
    def test_transfer_creates_transaction_record(self, user_with_beneficiary, db_helper):
        """
        Test Case: TC-DB-003
        Verify that a transfer creates a transaction ledger entry.
        
        Preconditions:
            - User with beneficiary exists
        
        Steps:
            1. Create a transfer
            2. Query transactions table
        
        Expected Result:
            - Transaction record exists with type 'debit'
            - Amount matches transfer amount
        
        SQL Validation:
            SELECT * FROM transactions WHERE user_id = ? AND type = 'debit'
        """
        client, user = user_with_beneficiary
        user_id = user["user_data"]["id"]
        beneficiary_id = user["beneficiary"]["id"]
        amount = 75.25
        
        # Create transfer
        client.create_transfer(beneficiary_id, amount)
        
        # Validate transaction created
        assert db_helper.verify_transaction_created(user_id, "debit", amount), \
            "Debit transaction should be created"
        
        # Verify transaction details
        latest_txn = db_helper.get_latest_transaction(user_id)
        assert latest_txn is not None, "Should have a transaction"
        assert latest_txn["type"] == "debit"
        assert latest_txn["amount"] == amount
    
    @pytest.mark.regression
    @pytest.mark.p1
    def test_transfer_transaction_consistency(self, user_with_beneficiary, db_helper):
        """
        Test Case: TC-DB-004
        Verify consistency between transfer and transaction records.
        
        Preconditions:
            - User with beneficiary exists
        
        Steps:
            1. Create a transfer
            2. Verify transfer-transaction consistency
        
        Expected Result:
            - Transfer record exists
            - Matching transaction record exists
            - Amounts match
        
        SQL Validation:
            Cross-table consistency check
        """
        client, user = user_with_beneficiary
        beneficiary_id = user["beneficiary"]["id"]
        amount = 500.00
        
        # Create transfer
        response = client.create_transfer(beneficiary_id, amount)
        transfer_id = response.json()["id"]
        
        # Check consistency
        consistency = db_helper.verify_transfer_transaction_consistency(transfer_id)
        
        assert consistency["transfer_exists"], "Transfer should exist"
        assert consistency["transaction_exists"], "Transaction should exist"
        assert consistency["amounts_match"], "Amounts should match"
        assert consistency["transfer_status"] == "completed", "Transfer should be completed"
    
    @pytest.mark.regression
    @pytest.mark.p1
    def test_beneficiary_persisted_in_database(self, authenticated_client, db_helper, test_beneficiary_data):
        """
        Test Case: TC-DB-005
        Verify beneficiary is correctly stored in database.
        
        Preconditions:
            - User is authenticated
        
        Steps:
            1. Create a beneficiary via API
            2. Query database for beneficiary
        
        Expected Result:
            - Beneficiary record exists
            - All fields match API input
        
        SQL Validation:
            SELECT * FROM beneficiaries WHERE user_id = ? AND account_number = ?
        """
        client, user = authenticated_client
        user_id = user["user_data"]["id"]
        
        # Create beneficiary
        client.create_beneficiary(
            test_beneficiary_data["name"],
            test_beneficiary_data["account_number"],
            test_beneficiary_data["bank_code"]
        )
        
        # Verify in database
        assert db_helper.verify_beneficiary_exists(user_id, test_beneficiary_data["account_number"]), \
            "Beneficiary should exist in database"
        
        # Get beneficiaries and verify details
        beneficiaries = db_helper.get_beneficiaries_for_user(user_id)
        assert len(beneficiaries) >= 1
        
        beneficiary = next(
            (b for b in beneficiaries if b["account_number"] == test_beneficiary_data["account_number"]),
            None
        )
        assert beneficiary is not None
        assert beneficiary["name"] == test_beneficiary_data["name"]
        assert beneficiary["bank_code"] == test_beneficiary_data["bank_code"]
    
    @pytest.mark.regression
    @pytest.mark.p1
    def test_user_registration_persisted(self, fresh_api_client, db_helper, test_user_data):
        """
        Test Case: TC-DB-006
        Verify user registration is persisted in database.
        
        Preconditions:
            - None
        
        Steps:
            1. Register a new user via API
            2. Query database for user
        
        Expected Result:
            - User record exists
            - Balance is set to initial value
        
        SQL Validation:
            SELECT * FROM users WHERE username = ?
        """
        # Register user
        fresh_api_client.register(
            test_user_data["username"],
            test_user_data["email"],
            test_user_data["password"]
        )
        
        # Verify in database
        assert db_helper.verify_user_exists(test_user_data["username"]), \
            "User should exist in database"
        
        # Get user details
        user = db_helper.get_user_by_username(test_user_data["username"])
        assert user is not None
        assert user["email"] == test_user_data["email"]
        assert user["balance"] == 10000.00, "Initial balance should be 10000"


@pytest.mark.db
class TestDatabasePerformance:
    """Database performance sanity checks."""
    
    @pytest.mark.regression
    @pytest.mark.p2
    def test_user_query_performance(self, db_helper, api_helper):
        """
        Test Case: TC-DB-PERF-001
        Verify user lookup query completes within threshold.
        
        Expected Result:
            - Query completes in < 100ms
        """
        # Create a user first
        user = api_helper.create_test_user()
        
        # Measure query time
        result = db_helper.measure_query_time(
            "SELECT * FROM users WHERE username = ?",
            (user["username"],),
            max_time_ms=100
        )
        
        assert result["passed"], \
            f"Query took {result['elapsed_ms']:.2f}ms, expected < {result['max_time_ms']}ms"
    
    @pytest.mark.regression
    @pytest.mark.p2
    def test_transactions_query_performance(self, user_with_beneficiary, db_helper):
        """
        Test Case: TC-DB-PERF-002
        Verify transactions list query completes within threshold.
        
        Expected Result:
            - Query completes in < 100ms
        """
        client, user = user_with_beneficiary
        user_id = user["user_data"]["id"]
        beneficiary_id = user["beneficiary"]["id"]
        
        # Create some transactions
        for _ in range(5):
            client.create_transfer(beneficiary_id, 10.00)
        
        # Measure query time
        result = db_helper.measure_query_time(
            "SELECT * FROM transactions WHERE user_id = ? ORDER BY created_at DESC LIMIT 50",
            (user_id,),
            max_time_ms=100
        )
        
        assert result["passed"], \
            f"Query took {result['elapsed_ms']:.2f}ms, expected < {result['max_time_ms']}ms"
    
    @pytest.mark.regression
    @pytest.mark.p2
    def test_indexes_exist(self, db_helper):
        """
        Test Case: TC-DB-PERF-003
        Verify that expected indexes exist for performance.
        
        Expected Result:
            - All expected indexes are present
        """
        indexes = db_helper.verify_indexes_exist()
        
        for index_name, exists in indexes.items():
            assert exists, f"Index {index_name} should exist"
