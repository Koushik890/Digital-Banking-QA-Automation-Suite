# Defect Report Template

Use this template when reporting bugs discovered during testing.

---

## [DEFECT-XXX] Title - Brief description of the issue

### Environment
| Field | Value |
|-------|-------|
| Environment | Local / CI / Staging |
| Browser | Chrome XX / Firefox XX / N/A |
| OS | Windows 11 / Ubuntu 22.04 |
| API Version | Commit SHA or version |
| Test Run | Link to CI run or local timestamp |

### Severity & Priority
| Field | Value |
|-------|-------|
| Severity | Critical / High / Medium / Low |
| Priority | P0 / P1 / P2 / P3 |
| Affects Production | Yes / No |

### Description
A clear description of what the bug is.

### Steps to Reproduce
1. Step one
2. Step two
3. Step three

### Expected Result
What should happen according to the requirement.

### Actual Result
What actually happens.

### Evidence
- Screenshot: [Attach screenshot]
- Video: [Attach video if available]
- Logs: [Attach relevant log snippets]

```
[Paste relevant log output here]
```

### API Request/Response (if applicable)
**Request:**
```json
{
  "endpoint": "POST /transfers",
  "body": {
    "beneficiary_id": 1,
    "amount": 100
  }
}
```

**Response:**
```json
{
  "status": 500,
  "body": {
    "detail": "Internal server error"
  }
}
```

### Database State (if applicable)
```sql
-- Query to reproduce
SELECT * FROM transfers WHERE id = 123;

-- Result
(no rows returned)
```

### Impact Analysis
- **User Impact:** How does this affect end users?
- **Business Impact:** What business functionality is affected?
- **Workaround:** Is there a temporary workaround?

### Related Items
- **Test Case:** TC-XXX-XXX
- **User Story:** US-X
- **Related Defects:** DEFECT-XXX

### Assignee
@developer-name

---

## Severity Definitions

| Level | Definition | Examples |
|-------|------------|----------|
| Critical | System crash, data loss, security vulnerability | App crashes on login, funds transferred incorrectly |
| High | Major feature broken, no workaround | Cannot add beneficiary, transfers fail |
| Medium | Feature partially broken, workaround exists | Error message unclear, minor UI glitch |
| Low | Cosmetic issue, minor inconvenience | Typo in message, alignment issue |

## Priority Definitions

| Level | Definition | SLA |
|-------|------------|-----|
| P0 | Blocks release, must fix immediately | Same day |
| P1 | Should fix before release | 1-2 days |
| P2 | Should fix in next sprint | 1-2 weeks |
| P3 | Nice to have, low impact | Backlog |
