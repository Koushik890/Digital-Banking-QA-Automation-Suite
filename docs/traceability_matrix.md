# Traceability Matrix

This document maps user stories to test cases and tracks automation status.

## User Stories to Test Cases

| Story ID | User Story | Test Cases | Automation |
|----------|------------|------------|------------|
| US-1 | As a user, I can log in with valid credentials | TC-AUTH-001, TC-UI-LOGIN-002 | ✅ 100% |
| US-2 | As a user, I cannot log in with invalid credentials | TC-AUTH-002, TC-AUTH-003, TC-UI-LOGIN-003 | ✅ 100% |
| US-3 | As a user, I can add a beneficiary with valid details | TC-BEN-001, TC-UI-E2E-002, TC-DB-005 | ✅ 100% |
| US-4 | As a user, I cannot add a beneficiary with missing required fields | TC-BEN-002, TC-BEN-003, TC-BEN-005 | ✅ 100% |
| US-5 | As a user, I can initiate a funds transfer to a saved beneficiary | TC-TXF-001, TC-UI-E2E-001, TC-DB-001 | ✅ 100% |
| US-6 | As a user, I can view transfer history and see new transactions | TC-TXF-008, TC-TXN-001, TC-UI-E2E-001 | ✅ 100% |

## Test Coverage Summary

### By Module

| Module | Total Tests | Smoke | Regression | Negative | Automated |
|--------|-------------|-------|------------|----------|-----------|
| Auth API | 11 | 3 | 3 | 5 | 11 (100%) |
| Beneficiaries API | 9 | 1 | 3 | 5 | 9 (100%) |
| Transfers API | 10 | 1 | 4 | 5 | 10 (100%) |
| UI Login | 5 | 3 | 1 | 1 | 5 (100%) |
| UI E2E | 4 | 1 | 3 | 0 | 4 (100%) |
| DB Validation | 9 | 2 | 7 | 0 | 9 (100%) |
| **Total** | **48** | **11** | **21** | **16** | **48 (100%)** |

### By Priority

| Priority | Count | Description |
|----------|-------|-------------|
| P0 | 12 | Critical path - blocks release |
| P1 | 26 | High priority - should be fixed |
| P2 | 10 | Medium priority - nice to have |

## Requirements Coverage

| Requirement | Description | Test Coverage |
|-------------|-------------|---------------|
| FR-1 | Test Plan | ✅ docs/test_plan.md |
| FR-2 | Test Case Design | ✅ docs/test_cases.md |
| FR-3 | UI Automation Suite | ✅ tests/ui/ (9 tests) |
| FR-4 | Resilience Controls | ✅ Screenshot capture, waits |
| FR-5 | API Functional Tests | ✅ tests/api/ (30 tests) |
| FR-6 | API Data Setup | ✅ Fixtures in conftest.py |
| FR-7 | Data Integrity Checks | ✅ tests/db/ (9 tests) |
| FR-8 | DB Performance Checks | ✅ 3 performance tests |
| FR-9 | Local Execution | ✅ pytest commands |
| FR-10 | CI Execution | ✅ GitHub Actions |
| FR-11 | Test Report | ✅ pytest-html |
| FR-12 | Trend Tracking | ✅ Artifact retention |
| FR-13 | Bug Report Template | ✅ docs/defect_template.md |
| FR-14 | Sample Defects | ✅ docs/sample_defects/ |

## Uncovered Areas

| Area | Reason | Risk |
|------|--------|------|
| Mobile Testing | Out of scope per PRD | Low |
| Load Testing | Not a primary goal | Low |
| Security Testing | Limited to auth negative tests | Medium |
