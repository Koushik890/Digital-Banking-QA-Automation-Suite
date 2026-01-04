# MockBank Test Cases

## Test Case Format

Each test case includes:
- **ID**: Unique identifier
- **Title**: Brief description
- **Priority**: P0 (Critical), P1 (High), P2 (Medium)
- **Type**: Smoke, Regression, Negative
- **Preconditions**: Setup requirements
- **Steps**: Test steps
- **Expected Result**: What should happen
- **Automation Status**: Automated/Manual

---

## Authentication Tests

### TC-AUTH-001: Login with Valid Credentials
| Field | Value |
|-------|-------|
| Priority | P0 |
| Type | Smoke |
| Preconditions | User account exists |
| Steps | 1. POST /auth/login with valid username and password |
| Expected Result | Status 200, JWT token returned |
| Automation | ✅ Automated |

### TC-AUTH-002: Login with Invalid Password
| Field | Value |
|-------|-------|
| Priority | P0 |
| Type | Smoke, Negative |
| Preconditions | User account exists |
| Steps | 1. POST /auth/login with valid username, wrong password |
| Expected Result | Status 401, error message |
| Automation | ✅ Automated |

### TC-AUTH-003: Login with Non-existent User
| Field | Value |
|-------|-------|
| Priority | P1 |
| Type | Negative |
| Preconditions | None |
| Steps | 1. POST /auth/login with non-existent username |
| Expected Result | Status 401, error message |
| Automation | ✅ Automated |

### TC-AUTH-004: Login with Missing Password
| Field | Value |
|-------|-------|
| Priority | P1 |
| Type | Negative |
| Preconditions | None |
| Steps | 1. POST /auth/login without password field |
| Expected Result | Status 422, validation error |
| Automation | ✅ Automated |

### TC-AUTH-005: Login with Empty Credentials
| Field | Value |
|-------|-------|
| Priority | P1 |
| Type | Negative |
| Preconditions | None |
| Steps | 1. POST /auth/login with empty username and password |
| Expected Result | Status 401 or 422 |
| Automation | ✅ Automated |

### TC-AUTH-006: Register New User
| Field | Value |
|-------|-------|
| Priority | P0 |
| Type | Smoke |
| Preconditions | Username/email not taken |
| Steps | 1. POST /auth/register with valid data |
| Expected Result | Status 201, user created with initial balance |
| Automation | ✅ Automated |

### TC-AUTH-007: Register Duplicate Username
| Field | Value |
|-------|-------|
| Priority | P1 |
| Type | Negative |
| Preconditions | User with username exists |
| Steps | 1. POST /auth/register with existing username |
| Expected Result | Status 400, error message |
| Automation | ✅ Automated |

### TC-AUTH-008: Register Invalid Email
| Field | Value |
|-------|-------|
| Priority | P1 |
| Type | Negative |
| Preconditions | None |
| Steps | 1. POST /auth/register with invalid email format |
| Expected Result | Status 422, validation error |
| Automation | ✅ Automated |

### TC-AUTH-009: Access Protected Endpoint with Token
| Field | Value |
|-------|-------|
| Priority | P1 |
| Type | Regression |
| Preconditions | User logged in |
| Steps | 1. GET /auth/me with valid Bearer token |
| Expected Result | Status 200, user profile returned |
| Automation | ✅ Automated |

### TC-AUTH-010: Access Protected Endpoint without Token
| Field | Value |
|-------|-------|
| Priority | P1 |
| Type | Negative |
| Preconditions | None |
| Steps | 1. GET /auth/me without Authorization header |
| Expected Result | Status 401 or 403 |
| Automation | ✅ Automated |

### TC-AUTH-011: Access with Invalid Token
| Field | Value |
|-------|-------|
| Priority | P1 |
| Type | Negative |
| Preconditions | None |
| Steps | 1. GET /auth/me with invalid/malformed token |
| Expected Result | Status 401 |
| Automation | ✅ Automated |

---

## Beneficiary Tests

### TC-BEN-001: Create Beneficiary with Valid Data
| Field | Value |
|-------|-------|
| Priority | P0 |
| Type | Smoke |
| Preconditions | User authenticated |
| Steps | 1. POST /beneficiaries with valid name, account, bank code |
| Expected Result | Status 201, beneficiary created |
| Automation | ✅ Automated |

### TC-BEN-002: Create Beneficiary Missing Name
| Field | Value |
|-------|-------|
| Priority | P1 |
| Type | Negative |
| Preconditions | User authenticated |
| Steps | 1. POST /beneficiaries without name field |
| Expected Result | Status 422, validation error |
| Automation | ✅ Automated |

### TC-BEN-003: Create Beneficiary Missing Account
| Field | Value |
|-------|-------|
| Priority | P1 |
| Type | Negative |
| Preconditions | User authenticated |
| Steps | 1. POST /beneficiaries without account_number |
| Expected Result | Status 422, validation error |
| Automation | ✅ Automated |

### TC-BEN-004: Create Duplicate Beneficiary
| Field | Value |
|-------|-------|
| Priority | P2 |
| Type | Negative |
| Preconditions | Beneficiary with same account exists |
| Steps | 1. POST /beneficiaries with existing account number |
| Expected Result | Status 400, duplicate error |
| Automation | ✅ Automated |

### TC-BEN-005: Create Beneficiary Short Account
| Field | Value |
|-------|-------|
| Priority | P2 |
| Type | Negative |
| Preconditions | User authenticated |
| Steps | 1. POST /beneficiaries with account < 10 digits |
| Expected Result | Status 422, validation error |
| Automation | ✅ Automated |

### TC-BEN-006: List Beneficiaries Empty
| Field | Value |
|-------|-------|
| Priority | P1 |
| Type | Regression |
| Preconditions | User authenticated, no beneficiaries |
| Steps | 1. GET /beneficiaries |
| Expected Result | Status 200, empty list |
| Automation | ✅ Automated |

### TC-BEN-007: List Beneficiaries with Data
| Field | Value |
|-------|-------|
| Priority | P1 |
| Type | Regression |
| Preconditions | User has beneficiaries |
| Steps | 1. GET /beneficiaries |
| Expected Result | Status 200, list with beneficiaries |
| Automation | ✅ Automated |

### TC-BEN-008: Delete Beneficiary Success
| Field | Value |
|-------|-------|
| Priority | P1 |
| Type | Regression |
| Preconditions | User has a beneficiary |
| Steps | 1. DELETE /beneficiaries/{id} |
| Expected Result | Status 204, beneficiary removed |
| Automation | ✅ Automated |

### TC-BEN-009: Delete Non-existent Beneficiary
| Field | Value |
|-------|-------|
| Priority | P1 |
| Type | Negative |
| Preconditions | User authenticated |
| Steps | 1. DELETE /beneficiaries/{invalid_id} |
| Expected Result | Status 404 |
| Automation | ✅ Automated |

---

## Transfer Tests

### TC-TXF-001: Create Transfer Valid Data
| Field | Value |
|-------|-------|
| Priority | P0 |
| Type | Smoke |
| Preconditions | User has beneficiary and balance |
| Steps | 1. POST /transfers with valid data |
| Expected Result | Status 201, transfer completed |
| Automation | ✅ Automated |

### TC-TXF-002: Transfer Insufficient Balance
| Field | Value |
|-------|-------|
| Priority | P0 |
| Type | Negative |
| Preconditions | User has beneficiary |
| Steps | 1. POST /transfers with amount > balance |
| Expected Result | Status 400, insufficient balance error |
| Automation | ✅ Automated |

### TC-TXF-003: Transfer Invalid Beneficiary
| Field | Value |
|-------|-------|
| Priority | P1 |
| Type | Negative |
| Preconditions | User authenticated |
| Steps | 1. POST /transfers with invalid beneficiary_id |
| Expected Result | Status 404 |
| Automation | ✅ Automated |

### TC-TXF-004: Transfer Zero Amount
| Field | Value |
|-------|-------|
| Priority | P2 |
| Type | Negative |
| Preconditions | User has beneficiary |
| Steps | 1. POST /transfers with amount = 0 |
| Expected Result | Status 422, validation error |
| Automation | ✅ Automated |

### TC-TXF-005: Transfer Negative Amount
| Field | Value |
|-------|-------|
| Priority | P2 |
| Type | Negative |
| Preconditions | User has beneficiary |
| Steps | 1. POST /transfers with negative amount |
| Expected Result | Status 422, validation error |
| Automation | ✅ Automated |

### TC-TXF-006: Transfer Updates Balance
| Field | Value |
|-------|-------|
| Priority | P1 |
| Type | Regression |
| Preconditions | User has beneficiary |
| Steps | 1. Note balance 2. Transfer 3. Check new balance |
| Expected Result | Balance reduced by transfer amount |
| Automation | ✅ Automated |

### TC-TXF-007: List Transfers Empty
| Field | Value |
|-------|-------|
| Priority | P1 |
| Type | Regression |
| Preconditions | User authenticated, no transfers |
| Steps | 1. GET /transfers |
| Expected Result | Status 200, empty list |
| Automation | ✅ Automated |

### TC-TXF-008: List Transfers with Data
| Field | Value |
|-------|-------|
| Priority | P1 |
| Type | Regression |
| Preconditions | User has made transfers |
| Steps | 1. GET /transfers |
| Expected Result | Status 200, list of transfers |
| Automation | ✅ Automated |

---

## UI Tests

### TC-UI-LOGIN-001: Login Page Loads
| Field | Value |
|-------|-------|
| Priority | P0 |
| Type | Smoke |
| Preconditions | UI server running |
| Steps | 1. Navigate to login page |
| Expected Result | Login form visible, MockBank logo shown |
| Automation | ✅ Automated |

### TC-UI-LOGIN-002: Successful Login
| Field | Value |
|-------|-------|
| Priority | P0 |
| Type | Smoke |
| Preconditions | User account exists |
| Steps | 1. Enter credentials 2. Click login |
| Expected Result | Dashboard loads, balance shown |
| Automation | ✅ Automated |

### TC-UI-LOGIN-003: Invalid Login Shows Error
| Field | Value |
|-------|-------|
| Priority | P0 |
| Type | Smoke, Negative |
| Preconditions | User account exists |
| Steps | 1. Enter wrong password 2. Click login |
| Expected Result | Error message displayed |
| Automation | ✅ Automated |

### TC-UI-E2E-001: Complete Transfer Flow
| Field | Value |
|-------|-------|
| Priority | P0 |
| Type | Smoke, E2E |
| Preconditions | UI and API running |
| Steps | 1. Login 2. Add beneficiary 3. Transfer 4. Check history |
| Expected Result | All steps complete, transaction in history |
| Automation | ✅ Automated |

---

## Database Validation Tests

### TC-DB-001: Transfer Creates DB Record
| Field | Value |
|-------|-------|
| Priority | P0 |
| Type | Smoke |
| SQL | `SELECT * FROM transfers WHERE from_user_id = ?` |
| Expected Result | Transfer record exists with correct fields |
| Automation | ✅ Automated |

### TC-DB-002: Transfer Updates Balance in DB
| Field | Value |
|-------|-------|
| Priority | P0 |
| Type | Smoke |
| SQL | `SELECT balance FROM users WHERE id = ?` |
| Expected Result | Balance = initial - transfer amount |
| Automation | ✅ Automated |

### TC-DB-003: Transaction Record Created
| Field | Value |
|-------|-------|
| Priority | P1 |
| Type | Regression |
| SQL | `SELECT * FROM transactions WHERE user_id = ?` |
| Expected Result | Debit transaction record exists |
| Automation | ✅ Automated |

### TC-DB-004: Transfer-Transaction Consistency
| Field | Value |
|-------|-------|
| Priority | P1 |
| Type | Regression |
| SQL | Cross-table validation |
| Expected Result | Transfer and transaction amounts match |
| Automation | ✅ Automated |

### TC-DB-005: Beneficiary Persisted
| Field | Value |
|-------|-------|
| Priority | P1 |
| Type | Regression |
| SQL | `SELECT * FROM beneficiaries WHERE user_id = ?` |
| Expected Result | Beneficiary record matches API input |
| Automation | ✅ Automated |

### TC-DB-006: User Registration Persisted
| Field | Value |
|-------|-------|
| Priority | P1 |
| Type | Regression |
| SQL | `SELECT * FROM users WHERE username = ?` |
| Expected Result | User exists with $10,000 initial balance |
| Automation | ✅ Automated |
