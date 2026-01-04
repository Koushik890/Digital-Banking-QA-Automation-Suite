"""
Database Helper Utility

Provides SQL validation utilities for testing data integrity.
"""

import sqlite3
from typing import Optional, List, Dict, Any
from contextlib import contextmanager
import logging
import time

logger = logging.getLogger(__name__)

DEFAULT_DB_PATH = "mockbank/database/mockbank.db"


class DatabaseHelper:
    """Helper class for database validations."""
    
    def __init__(self, db_path: str = DEFAULT_DB_PATH):
        self.db_path = db_path
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()
    
    def execute_query(self, query: str, params: tuple = ()) -> List[Dict[str, Any]]:
        """Execute a query and return results as list of dicts."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            columns = [description[0] for description in cursor.description] if cursor.description else []
            rows = cursor.fetchall()
            return [dict(zip(columns, row)) for row in rows]
    
    def execute_scalar(self, query: str, params: tuple = ()) -> Any:
        """Execute a query and return a single value."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            result = cursor.fetchone()
            return result[0] if result else None
    
    # ============== User Validations ==============
    
    def get_user_by_username(self, username: str) -> Optional[Dict]:
        """Get user by username."""
        results = self.execute_query(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        )
        return results[0] if results else None
    
    def get_user_balance(self, user_id: int) -> float:
        """Get user's current balance."""
        return self.execute_scalar(
            "SELECT balance FROM users WHERE id = ?",
            (user_id,)
        ) or 0.0
    
    def verify_user_exists(self, username: str) -> bool:
        """Verify a user exists in the database."""
        count = self.execute_scalar(
            "SELECT COUNT(*) FROM users WHERE username = ?",
            (username,)
        )
        return count > 0
    
    # ============== Beneficiary Validations ==============
    
    def get_beneficiaries_for_user(self, user_id: int) -> List[Dict]:
        """Get all beneficiaries for a user."""
        return self.execute_query(
            "SELECT * FROM beneficiaries WHERE user_id = ?",
            (user_id,)
        )
    
    def verify_beneficiary_exists(self, user_id: int, account_number: str) -> bool:
        """Verify a beneficiary exists."""
        count = self.execute_scalar(
            "SELECT COUNT(*) FROM beneficiaries WHERE user_id = ? AND account_number = ?",
            (user_id, account_number)
        )
        return count > 0
    
    # ============== Transfer Validations ==============
    
    def get_transfer_by_id(self, transfer_id: int) -> Optional[Dict]:
        """Get transfer by ID."""
        results = self.execute_query(
            "SELECT * FROM transfers WHERE id = ?",
            (transfer_id,)
        )
        return results[0] if results else None
    
    def get_transfers_for_user(self, user_id: int) -> List[Dict]:
        """Get all transfers for a user."""
        return self.execute_query(
            "SELECT * FROM transfers WHERE from_user_id = ? ORDER BY created_at DESC",
            (user_id,)
        )
    
    def verify_transfer_status(self, transfer_id: int, expected_status: str) -> bool:
        """Verify transfer has expected status."""
        status = self.execute_scalar(
            "SELECT status FROM transfers WHERE id = ?",
            (transfer_id,)
        )
        return status == expected_status
    
    def verify_transfer_created(self, user_id: int, beneficiary_id: int, amount: float) -> bool:
        """Verify a transfer record was created with correct details."""
        count = self.execute_scalar(
            """SELECT COUNT(*) FROM transfers 
               WHERE from_user_id = ? AND beneficiary_id = ? AND amount = ?""",
            (user_id, beneficiary_id, amount)
        )
        return count > 0
    
    # ============== Transaction Validations ==============
    
    def get_transactions_for_user(self, user_id: int, limit: int = 50) -> List[Dict]:
        """Get transactions for a user."""
        return self.execute_query(
            "SELECT * FROM transactions WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
            (user_id, limit)
        )
    
    def get_latest_transaction(self, user_id: int) -> Optional[Dict]:
        """Get the most recent transaction for a user."""
        results = self.execute_query(
            "SELECT * FROM transactions WHERE user_id = ? ORDER BY created_at DESC LIMIT 1",
            (user_id,)
        )
        return results[0] if results else None
    
    def verify_transaction_created(self, user_id: int, transaction_type: str, amount: float) -> bool:
        """Verify a transaction record was created."""
        count = self.execute_scalar(
            """SELECT COUNT(*) FROM transactions 
               WHERE user_id = ? AND type = ? AND amount = ?""",
            (user_id, transaction_type, amount)
        )
        return count > 0
    
    def verify_balance_after_transfer(self, user_id: int, expected_balance: float, tolerance: float = 0.01) -> bool:
        """Verify user balance matches expected value after transfer."""
        actual_balance = self.get_user_balance(user_id)
        return abs(actual_balance - expected_balance) <= tolerance
    
    # ============== Data Integrity Checks ==============
    
    def verify_transfer_transaction_consistency(self, transfer_id: int) -> Dict[str, bool]:
        """
        Verify that a transfer has a corresponding transaction entry
        and the amounts match.
        """
        transfer = self.get_transfer_by_id(transfer_id)
        if not transfer:
            return {"transfer_exists": False}
        
        # Find matching transaction
        matching_txn = self.execute_query(
            """SELECT * FROM transactions 
               WHERE user_id = ? AND type = 'debit' AND amount = ?
               ORDER BY created_at DESC LIMIT 1""",
            (transfer["from_user_id"], transfer["amount"])
        )
        
        return {
            "transfer_exists": True,
            "transaction_exists": len(matching_txn) > 0,
            "amounts_match": len(matching_txn) > 0 and matching_txn[0]["amount"] == transfer["amount"],
            "transfer_status": transfer["status"]
        }
    
    # ============== Performance Checks ==============
    
    def measure_query_time(self, query: str, params: tuple = (), max_time_ms: int = 100) -> Dict:
        """
        Execute a query and measure execution time.
        Returns timing info and whether it met the threshold.
        """
        start = time.perf_counter()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            cursor.fetchall()
        elapsed_ms = (time.perf_counter() - start) * 1000
        
        return {
            "query": query,
            "elapsed_ms": elapsed_ms,
            "max_time_ms": max_time_ms,
            "passed": elapsed_ms <= max_time_ms
        }
    
    def verify_indexes_exist(self) -> Dict[str, bool]:
        """Verify that expected indexes exist in the database."""
        expected_indexes = [
            "idx_beneficiaries_user_id",
            "idx_transfers_user_id",
            "idx_transactions_user_id"
        ]
        
        existing_indexes = self.execute_query(
            "SELECT name FROM sqlite_master WHERE type = 'index'"
        )
        existing_names = {idx["name"] for idx in existing_indexes}
        
        return {
            idx: idx in existing_names
            for idx in expected_indexes
        }
    
    # ============== Table Counts ==============
    
    def get_table_counts(self) -> Dict[str, int]:
        """Get row counts for all tables."""
        tables = ["users", "beneficiaries", "transfers", "transactions"]
        counts = {}
        for table in tables:
            counts[table] = self.execute_scalar(f"SELECT COUNT(*) FROM {table}") or 0
        return counts
    
    # ============== Cleanup ==============
    
    def delete_test_user(self, username: str):
        """Delete a test user and all related data."""
        user = self.get_user_by_username(username)
        if not user:
            return
        
        user_id = user["id"]
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            # Delete in order due to foreign keys
            cursor.execute("DELETE FROM transactions WHERE user_id = ?", (user_id,))
            cursor.execute("DELETE FROM transfers WHERE from_user_id = ?", (user_id,))
            cursor.execute("DELETE FROM beneficiaries WHERE user_id = ?", (user_id,))
            cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
            conn.commit()
