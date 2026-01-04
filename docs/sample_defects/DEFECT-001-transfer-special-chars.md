# [DEFECT-001] Transfer API returns 500 when beneficiary has special characters in name

## Environment
| Field | Value |
|-------|-------|
| Environment | Local |
| Browser | N/A (API test) |
| OS | Windows 11 |
| API Version | abc123def |
| Test Run | 2024-01-15 14:32:00 UTC |

## Severity & Priority
| Field | Value |
|-------|-------|
| Severity | High |
| Priority | P1 |
| Affects Production | Yes (if deployed) |

## Description
When a beneficiary name contains special characters (e.g., apostrophes, accents), the transfer API returns a 500 Internal Server Error instead of processing the transfer or returning a validation error.

## Steps to Reproduce
1. Login as a valid user
2. Create a beneficiary with name containing apostrophe: "O'Connor"
3. Attempt to create a transfer to this beneficiary

## Expected Result
- Transfer should complete successfully (names with apostrophes are valid)
- OR return a 400 with clear validation error

## Actual Result
- API returns 500 Internal Server Error
- No error details in response body
- Transfer is not created

## Evidence

**Screenshot:**
![API Error Response](error_500_response.png)

**Logs:**
```
2024-01-15 14:32:15 ERROR sqlalchemy.exc.OperationalError: 
unrecognized token: "'" at position 45
```

## API Request/Response

**Request:**
```json
{
  "endpoint": "POST /transfers",
  "headers": {
    "Authorization": "Bearer eyJhbG..."
  },
  "body": {
    "beneficiary_id": 42,
    "amount": 100.00,
    "description": "Payment to O'Connor"
  }
}
```

**Response:**
```json
{
  "status": 500,
  "body": {
    "detail": "Internal Server Error"
  }
}
```

## Database State
```sql
-- Beneficiary record (created successfully)
SELECT * FROM beneficiaries WHERE id = 42;
-- Result: name = "O'Connor", account_number = "1234567890"

-- Transfer record (not created)
SELECT * FROM transfers WHERE beneficiary_id = 42;
-- Result: (no rows)
```

## Impact Analysis
- **User Impact:** Users cannot transfer funds to beneficiaries with names containing apostrophes or special characters
- **Business Impact:** ~5% of beneficiary names may contain special characters
- **Workaround:** User can edit beneficiary name to remove special characters

## Root Cause Analysis
SQL query in transfer creation uses string interpolation instead of parameterized queries, causing SQL injection vulnerability.

## Related Items
- **Test Case:** TC-TXF-001
- **User Story:** US-5

## Suggested Fix
Use parameterized queries for all database operations.

```python
# Before (vulnerable)
cursor.execute(f"INSERT INTO transfers (description) VALUES ('{description}')")

# After (fixed)
cursor.execute("INSERT INTO transfers (description) VALUES (?)", (description,))
```
