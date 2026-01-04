# MockBank QA Test Plan

## 1. Introduction

### 1.1 Purpose
This test plan defines the testing strategy, scope, and approach for the MockBank digital banking application QA automation suite.

### 1.2 Scope
- **In Scope:**
  - User authentication (login/registration)
  - Beneficiary management (CRUD operations)
  - Fund transfers
  - Transaction history
  - API endpoints
  - Database integrity
  - UI functionality

- **Out of Scope:**
  - Performance/load testing (beyond sanity checks)
  - Security penetration testing
  - Mobile application testing
  - Third-party integrations

### 1.3 Test Environment

| Environment | URL | Purpose |
|-------------|-----|---------|
| Local | http://localhost:8000 (API), http://localhost:3000 (UI) | Development and testing |
| CI | GitHub Actions | Automated testing on PR and nightly |

## 2. Test Strategy

### 2.1 Test Levels

| Level | Description | Automation |
|-------|-------------|------------|
| Unit | API endpoint validation | Fully automated |
| Integration | Database + API consistency | Fully automated |
| E2E | Complete user flows via UI | Fully automated |
| Regression | Full suite across all levels | Fully automated |

### 2.2 Test Types

| Type | Tag | Description |
|------|-----|-------------|
| Smoke | `@smoke` | Critical path tests for PR validation |
| Regression | `@regression` | Comprehensive test coverage |
| Negative | `@negative` | Error handling and validation |
| P0 | `@p0` | Critical - blocks release |
| P1 | `@p1` | High priority |
| P2 | `@p2` | Medium priority |

### 2.3 Test Execution Strategy

| Trigger | Suite | Expected Duration |
|---------|-------|-------------------|
| Pull Request | Smoke tests only | < 2 minutes |
| Nightly (2 AM UTC) | Full regression | < 10 minutes |
| Manual | Configurable | Varies |

## 3. Entry/Exit Criteria

### 3.1 Entry Criteria
- Code is merged to feature branch
- API server can start successfully
- Database can be initialized
- All dependencies are installed

### 3.2 Exit Criteria (Smoke)
- All smoke tests pass
- No critical (P0) failures
- Test report is generated

### 3.3 Exit Criteria (Regression)
- Pass rate ≥ 95%
- No P0/P1 failures
- All modules have coverage
- Cross-browser tests pass

## 4. Test Coverage

### 4.1 Coverage by Module

| Module | Smoke | Regression | Negative | Total |
|--------|-------|------------|----------|-------|
| Auth API | 2 | 3 | 5 | 10 |
| Beneficiaries API | 1 | 3 | 4 | 8 |
| Transfers API | 1 | 3 | 4 | 8 |
| Login UI | 2 | 2 | 1 | 5 |
| E2E Flows | 1 | 3 | 1 | 5 |
| DB Validation | 2 | 6 | 0 | 8 |
| **Total** | **9** | **20** | **15** | **44** |

### 4.2 Automation vs Manual

| Category | Automated | Manual |
|----------|-----------|--------|
| Functional | 44 | 0 |
| Visual (spot checks) | 0 | As needed |
| Exploratory | 0 | As needed |

## 5. Risks and Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| UI test flakiness | Medium | Use explicit waits, stable selectors, retry policy |
| Environment instability | High | Use test isolation, fresh DB per run |
| Cross-browser issues | Medium | Test on Chromium + Firefox in CI |
| Data dependency | Medium | API-based test data setup |

## 6. Test Data Strategy

- **Approach:** API-based test data setup
- **Isolation:** Each test creates its own user/data
- **Cleanup:** Automatic via test fixtures
- **Initial Balance:** $10,000 for new test users

## 7. Defect Management

- **Severity Levels:** Critical, High, Medium, Low
- **Defect Template:** See [defect_template.md](defect_template.md)
- **Sample Defects:** See [sample_defects/](sample_defects/)

## 8. Reporting

- **Tool:** pytest-html
- **Reports Generated:**
  - `smoke_report.html` - PR smoke run
  - `regression_report.html` - Nightly full run
  - `api_report.html` - API tests only
  - `db_report.html` - DB validation only
  - Browser-specific reports for cross-browser runs

## 9. Tools and Technologies

| Category | Tool |
|----------|------|
| Test Framework | pytest |
| UI Automation | Playwright |
| API Testing | requests |
| Reporting | pytest-html |
| CI/CD | GitHub Actions |
| Database | SQLite |
