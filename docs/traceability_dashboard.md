# Traceability & Coverage Dashboard

Comprehensive quality tracking showing requirement-to-test mapping, coverage distribution, known issues, and release risk sign-off for MockBank.

---

## 1. Requirement-to-Test Bidirectional Mapping

### User Stories → Test Cases

| Story ID | User Story | Test Cases | Priority | Automation |
|----------|------------|------------|----------|------------|
| US-1 | Login with valid credentials | TC-AUTH-001, TC-UI-LOGIN-002, MOB-SMOKE-001 | P0 | ✅ 100% |
| US-2 | Reject invalid credentials | TC-AUTH-002, TC-AUTH-003, TC-UI-LOGIN-003 | P0 | ✅ 100% |
| US-3 | Add beneficiary with valid details | TC-BEN-001, TC-UI-E2E-002, TC-DB-005, MOB-SMOKE-003 | P0 | ✅ 100% |
| US-4 | Reject invalid beneficiary | TC-BEN-002, TC-BEN-003, TC-BEN-005 | P1 | ✅ 100% |
| US-5 | Transfer funds to beneficiary | TC-TXF-001, TC-UI-E2E-001, TC-DB-001, MOB-SMOKE-004 | P0 | ✅ 100% |
| US-6 | View transaction history | TC-TXF-008, TC-TXN-001, TC-UI-E2E-001, MOB-SMOKE-005 | P1 | ✅ 100% |

### Test Cases → Requirements (Reverse Traceability)

| Test Case | Requirement(s) | Layer | Type |
|-----------|---------------|-------|------|
| TC-AUTH-001 | US-1 | API | Smoke |
| TC-AUTH-002 | US-2 | API | Negative |
| TC-BEN-001 | US-3 | API | Smoke |
| TC-TXF-001 | US-5 | API | Smoke |
| TC-UI-E2E-001 | US-5, US-6 | UI | E2E |
| TC-DB-001 | US-5 | DB | Integration |
| MOB-SMOKE-001 | US-1 | Mobile | Smoke |

---

## 2. Coverage Breakdown

### Smoke vs Regression Distribution

```
┌────────────────────────────────────────────────────────────┐
│  SMOKE (14 tests)         ████████░░░░░░░░░░░░░░░░ 29%   │
│  REGRESSION (34 tests)    ████████████████████░░░░ 71%   │
│                                                            │
│  Total: 48 automated tests                                 │
└────────────────────────────────────────────────────────────┘
```

| Suite | Test Count | Execution Time | Trigger |
|-------|------------|----------------|---------|
| **Smoke** | 14 | ~2 min | Every PR |
| **Regression** | 34 | ~8 min | Nightly |
| **Mobile Smoke** | 5 | ~2.5 min | Nightly |

### Coverage by Test Type

| Type | Count | Percentage | Purpose |
|------|-------|------------|---------|
| Functional Positive | 22 | 46% | Verify happy paths |
| Negative/Boundary | 16 | 33% | Error handling |
| Integration (DB) | 9 | 19% | Data integrity |
| Cross-Browser | 2 | 4% | Browser compatibility |

### Coverage by Module

| Module | Tests | Smoke | Regression | Negative | Coverage |
|--------|-------|-------|------------|----------|----------|
| Auth API | 11 | 3 | 3 | 5 | 100% |
| Beneficiaries API | 9 | 1 | 3 | 5 | 100% |
| Transfers API | 10 | 1 | 4 | 5 | 100% |
| UI Login | 5 | 3 | 1 | 1 | 100% |
| UI E2E | 4 | 1 | 3 | 0 | 100% |
| DB Validation | 9 | 2 | 7 | 0 | 100% |
| **Total** | **48** | **11** | **21** | **16** | **100%** |

---

## 3. Coverage Metrics & Targets

| Metric | Current | Target | Status |
|--------|---------|--------|--------|
| **Requirement Coverage** | 100% | 100% | ✅ Met |
| **Smoke Path Coverage** | 100% | 100% | ✅ Met |
| **Negative Test Ratio** | 33% | ≥25% | ✅ Exceeded |
| **Automation Rate** | 100% | 100% | ✅ Met |
| **Cross-Browser** | 2 browsers | 2 browsers | ✅ Met |
| **Mobile Coverage** | 5 tests | 5 tests | ✅ Met |

---

## 4. Known Issues List

| ID | Summary | Severity | Module | Risk | Owner | Status |
|----|---------|----------|--------|------|-------|--------|
| KI-001 | Special chars in beneficiary name cause 500 | High | API | Payment failure | Backend | Open |
| KI-002 | Concurrent transfers may race on balance | Medium | API | Double charge | Backend | In Progress |
| KI-003 | Login doesn't rate-limit failed attempts | Low | Auth | Security | Backend | Deferred |
| KI-004 | Mobile viewport clips long account names | Low | UI | UX | Frontend | Open |

### Issue Trend (Last 30 Days)

| Week | Opened | Closed | Net |
|------|--------|--------|-----|
| Week 1 | 3 | 1 | +2 |
| Week 2 | 1 | 2 | -1 |
| Week 3 | 2 | 3 | -1 |
| Week 4 | 1 | 1 | 0 |
| **Total** | **7** | **7** | **0** |

---

## 5. Risk Sign-Off Matrix

### Release Readiness Criteria

| Criterion | Threshold | Current | Sign-Off |
|-----------|-----------|---------|----------|
| Smoke Pass Rate | 100% | 100% | ✅ QA Lead |
| Regression Pass Rate | ≥95% | 98% | ✅ QA Lead |
| P0 Bugs Open | 0 | 0 | ✅ Product |
| P1 Bugs Open | ≤2 | 1 | ✅ Product |
| Security Scan | No Critical | 0 Critical | ✅ Security |
| Performance Baseline | <500ms API | 320ms avg | ✅ DevOps |

### Risk Acceptance (If Applicable)

| Risk ID | Description | Impact | Mitigation | Accepted By | Date |
|---------|-------------|--------|------------|-------------|------|
| RISK-001 | No load testing | Performance unknown at scale | Monitor prod metrics | Product Owner | TBD |
| RISK-002 | Limited security testing | Vulnerability exposure | WAF + rate limiting | Security Lead | TBD |

---

## 6. Dashboard Visualization

### Test Health Summary

```
┌─────────────────────────────────────────────────────────┐
│  LAST 7 RUNS                                            │
│  ✅ ✅ ✅ ⚠️ ✅ ✅ ✅                                      │
│                                                         │
│  Pass Rate: 98.6%  |  Flake Rate: 1.4%                 │
│  Avg Duration: 8m 23s                                   │
└─────────────────────────────────────────────────────────┘
```

### Quality Trend

| Metric | Last Week | This Week | Trend |
|--------|-----------|-----------|-------|
| Pass Rate | 97.2% | 98.6% | 📈 +1.4% |
| Flake Rate | 2.1% | 1.4% | 📉 -0.7% |
| Avg Duration | 8m 45s | 8m 23s | 📉 -22s |

---

## 7. Related Documentation

- [Traceability Matrix](traceability_matrix.md) - Detailed test mapping
- [Test Plan](test_plan.md) - Testing strategy
- [Quality Gates](quality_gates_ci.md) - CI/CD integration
- [Sample Defects](sample_defects/) - Bug report examples
