# [DEFECT-002] Login error message reveals whether username exists

## Environment
| Field | Value |
|-------|-------|
| Environment | Local |
| Browser | Chrome 120 |
| OS | Windows 11 |
| API Version | abc123def |
| Test Run | 2024-01-15 15:45:00 UTC |

## Severity & Priority
| Field | Value |
|-------|-------|
| Severity | Medium |
| Priority | P2 |
| Affects Production | Yes (security concern) |

## Description
The login error messages differentiate between "user not found" and "invalid password", allowing attackers to enumerate valid usernames through brute-force attempts.

## Steps to Reproduce
1. Navigate to login page
2. Enter a non-existent username with any password
3. Observe error message
4. Enter an existing username with wrong password
5. Compare error messages

## Expected Result
Both scenarios should show the same generic error message:
> "Invalid username or password"

## Actual Result
- Non-existent user: "User not found"
- Wrong password: "Invalid password"

## Evidence

**Screenshot 1 - Non-existent user:**
![User Not Found](user_not_found.png)

**Screenshot 2 - Wrong password:**
![Invalid Password](invalid_password.png)

## Security Impact
- **Risk:** Username enumeration attack
- **OWASP Category:** A07:2021 – Identification and Authentication Failures
- **Attack Vector:** Attacker can determine which usernames exist in the system

## API Request/Response

**Request 1 (non-existent user):**
```json
{
  "endpoint": "POST /auth/login",
  "body": {
    "username": "nonexistent_user_12345",
    "password": "anything"
  }
}
```

**Response 1:**
```json
{
  "status": 401,
  "body": {
    "detail": "User not found"
  }
}
```

**Request 2 (existing user, wrong password):**
```json
{
  "endpoint": "POST /auth/login",
  "body": {
    "username": "testuser",
    "password": "wrongpassword"
  }
}
```

**Response 2:**
```json
{
  "status": 401,
  "body": {
    "detail": "Invalid password"
  }
}
```

## Impact Analysis
- **User Impact:** None directly visible
- **Business Impact:** Security vulnerability that could facilitate targeted attacks
- **Workaround:** None (backend change required)

## Related Items
- **Test Case:** TC-AUTH-002, TC-AUTH-003
- **User Story:** US-2
- **Security Standard:** OWASP Authentication Best Practices

## Suggested Fix
Return a generic error message for all authentication failures:

```python
# Before (information disclosure)
if not user:
    raise HTTPException(status_code=401, detail="User not found")
if not verify_password(password, user.password_hash):
    raise HTTPException(status_code=401, detail="Invalid password")

# After (secure)
if not user or not verify_password(password, user.password_hash):
    raise HTTPException(status_code=401, detail="Invalid username or password")
```
