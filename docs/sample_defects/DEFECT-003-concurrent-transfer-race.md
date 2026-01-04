# [DEFECT-003] Transaction history shows incorrect balance_after for concurrent transfers

## Environment
| Field | Value |
|-------|-------|
| Environment | CI (nightly run) |
| Browser | N/A |
| OS | Ubuntu 22.04 |
| API Version | def456ghi |
| Test Run | Nightly #142 |

## Severity & Priority
| Field | Value |
|-------|-------|
| Severity | High |
| Priority | P1 |
| Affects Production | Yes |

## Description
When multiple transfers are created in rapid succession (within 100ms), the `balance_after` field in transaction records shows incorrect values due to a race condition. The balance calculations don't use proper locking.

## Steps to Reproduce
1. Login as user with $10,000 balance
2. Using parallel API calls, create 5 transfers of $100 each within 100ms
3. Query the transactions table

## Expected Result
Transactions should show correct sequential balances:
- Transfer 1: balance_after = $9,900
- Transfer 2: balance_after = $9,800
- Transfer 3: balance_after = $9,700
- Transfer 4: balance_after = $9,600
- Transfer 5: balance_after = $9,500

Final user balance = $9,500

## Actual Result
Some transactions show same balance_after value:
- Transfer 1: balance_after = $9,900
- Transfer 2: balance_after = $9,900 ❌
- Transfer 3: balance_after = $9,800
- Transfer 4: balance_after = $9,700
- Transfer 5: balance_after = $9,700 ❌

Final user balance = $9,500 (correct, but history is wrong)

## Evidence

**Database Query Results:**
```sql
SELECT id, amount, balance_after, created_at 
FROM transactions 
WHERE user_id = 1 
ORDER BY created_at DESC;

-- Results:
-- id | amount | balance_after | created_at
-- 5  | 100    | 9700          | 2024-01-15 02:00:00.150
-- 4  | 100    | 9700          | 2024-01-15 02:00:00.120
-- 3  | 100    | 9800          | 2024-01-15 02:00:00.090
-- 2  | 100    | 9900          | 2024-01-15 02:00:00.060
-- 1  | 100    | 9900          | 2024-01-15 02:00:00.030
```

**Test Log:**
```
test_concurrent_transfers FAILED
AssertionError: Expected unique balance_after values
  Found duplicates: [9900, 9700]
```

## Impact Analysis
- **User Impact:** Transaction history shows incorrect running balance
- **Business Impact:** Audit trail is incorrect, potential compliance issue
- **Workaround:** Single-threaded transfers (not practical)

## Root Cause Analysis
The transfer endpoint reads balance, creates transfer, and updates balance in separate operations without database-level locking:

```python
# Current code (race condition)
balance = get_user_balance(user_id)  # Read
new_balance = balance - amount
# <-- Another request reads old balance here
update_user_balance(user_id, new_balance)  # Write
```

## Related Items
- **Test Case:** TC-DB-004
- **User Story:** US-5, US-6

## Suggested Fix
Use database transactions with row-level locking:

```python
# Fixed code (with locking)
with db.begin():
    cursor.execute(
        "SELECT balance FROM users WHERE id = ? FOR UPDATE",
        (user_id,)
    )
    balance = cursor.fetchone()[0]
    new_balance = balance - amount
    cursor.execute(
        "UPDATE users SET balance = ? WHERE id = ?",
        (new_balance, user_id)
    )
    # Transaction record uses locked balance
```
