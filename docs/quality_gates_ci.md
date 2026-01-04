# Quality Gates in CI

Structured CI/CD quality gates ensuring code quality through automated testing at PR merge and nightly regression stages.

---

## 1. Gate Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        QUALITY GATES                             │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│   PR Gate (Blocking)          Nightly Gate (Monitoring)        │
│   ┌─────────────────┐        ┌─────────────────────────┐       │
│   │ • Smoke Tests   │        │ • Full Regression       │       │
│   │ • Fast (<2 min) │        │ • API + DB Validation   │       │
│   │ • Chromium Only │        │ • Cross-Browser         │       │
│   └─────────────────┘        │ • Mobile Suite          │       │
│          │                   └─────────────────────────┘       │
│          ▼                              │                       │
│   ┌─────────────────┐                   ▼                       │
│   │ MERGE ALLOWED   │        ┌─────────────────────────┐       │
│   └─────────────────┘        │ REPORT + NOTIFICATIONS  │       │
│                              └─────────────────────────┘       │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. PR Gate: Smoke Only (Fast)

### Configuration

| Setting | Value | Rationale |
|---------|-------|-----------|
| **Trigger** | Pull Request to `main`, `develop` | Every code change |
| **Suite** | Smoke tests only (`-m smoke`) | Critical paths |
| **Target Duration** | <2 minutes | Fast feedback |
| **Browser** | Chromium only | Reduce time |
| **Blocking** | Yes | Must pass to merge |

### Exit Criteria

| Criterion | Threshold | Action on Fail |
|-----------|-----------|----------------|
| Smoke Pass Rate | 100% | Block merge |
| P0 Test Failures | 0 | Block merge |
| Timeout | >3 min | Warning |

### Workflow: `pr-smoke.yml`

```yaml
name: PR Smoke Tests
on:
  pull_request:
    branches: [main, develop]

jobs:
  smoke-tests:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    
    steps:
      - uses: actions/checkout@v4
      
      - name: Setup Python & Dependencies
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'
          cache: 'pip'
      
      - name: Run Smoke Tests
        run: pytest -m smoke --html=reports/smoke_report.html -v
      
      - name: Upload Report
        uses: actions/upload-artifact@v4
        if: always()
        with:
          name: smoke-test-report
          path: reports/smoke_report.html
```

---

## 3. Nightly Gate: Regression + API + DB

### Configuration

| Setting | Value | Rationale |
|---------|-------|-----------|
| **Trigger** | Scheduled (2 AM UTC daily) | Off-peak hours |
| **Suite** | Full regression + API + DB | Comprehensive coverage |
| **Target Duration** | <10 minutes | Complete validation |
| **Browsers** | Chromium + Firefox | Cross-browser |
| **Blocking** | No | Monitoring/alerting |

### Test Execution Order

| Phase | Tests | Duration | Purpose |
|-------|-------|----------|---------|
| 1. API Tests | 30 tests | ~3 min | Backend validation |
| 2. DB Validation | 9 tests | ~1 min | Data integrity |
| 3. UI Regression | 9 tests | ~4 min | Frontend flows |
| 4. Cross-Browser | UI on Firefox | ~4 min | Compatibility |
| 5. Mobile Smoke | 5 tests | ~2.5 min | Mobile responsive |

### Exit Criteria

| Criterion | Threshold | Action on Fail |
|-----------|-----------|----------------|
| Overall Pass Rate | ≥95% | Alert + investigation |
| P0 Failures | 0 | Critical alert |
| P1 Failures | ≤2 | Warning alert |
| API Health | 100% | Block next deploy |
| DB Integrity | 100% | Critical alert |

---

## 4. Artifacts

### Generated Artifacts

| Artifact | Path | Retention | Purpose |
|----------|------|-----------|---------|
| **Regression Report** | `reports/regression_report.html` | 30 days | Full test results |
| **API Report** | `reports/api_report.html` | 30 days | API test details |
| **DB Report** | `reports/db_report.html` | 30 days | DB validation |
| **Browser Reports** | `reports/{browser}_report.html` | 14 days | Cross-browser |
| **Failure Screenshots** | `reports/screenshots/fail/` | 30 days | Debug evidence |
| **Execution Logs** | `reports/logs/` | 14 days | Troubleshooting |
| **Mobile Evidence** | `reports/mobile/` | 14 days | Mobile test proof |

### Artifact Upload Configuration

```yaml
- name: Upload Test Artifacts
  uses: actions/upload-artifact@v4
  if: always()
  with:
    name: regression-report-${{ github.run_number }}
    path: |
      reports/regression_report.html
      reports/api_report.html
      reports/db_report.html
      reports/screenshots/
      reports/logs/
    retention-days: 30
```

### Screenshot Capture on Failure

```python
@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    result = outcome.get_result()
    
    if result.failed and hasattr(item, 'funcargs'):
        page = item.funcargs.get('page')
        if page:
            screenshot_path = f"reports/screenshots/fail/{item.name}.png"
            page.screenshot(path=screenshot_path)
```

---

## 5. Notifications

### Summary Output (GitHub Step Summary)

```yaml
- name: Generate Test Summary
  if: always()
  run: |
    echo "## 🧪 Nightly Regression Summary" >> $GITHUB_STEP_SUMMARY
    echo "" >> $GITHUB_STEP_SUMMARY
    echo "| Metric | Value |" >> $GITHUB_STEP_SUMMARY
    echo "|--------|-------|" >> $GITHUB_STEP_SUMMARY
    echo "| **Status** | ${{ job.status }} |" >> $GITHUB_STEP_SUMMARY
    echo "| **Date** | $(date -u +'%Y-%m-%d %H:%M UTC') |" >> $GITHUB_STEP_SUMMARY
    echo "| **Commit** | ${{ github.sha }} |" >> $GITHUB_STEP_SUMMARY
    echo "| **Report** | [Download](actions/runs/${{ github.run_id }}) |" >> $GITHUB_STEP_SUMMARY
```

### Slack Integration (Optional)

```yaml
- name: Notify Slack on Failure
  if: failure()
  uses: slackapi/slack-github-action@v1
  with:
    payload: |
      {
        "text": "❌ Nightly Regression Failed",
        "blocks": [
          {
            "type": "section",
            "text": {
              "type": "mrkdwn",
              "text": "*Nightly Regression Failed*\n• Commit: ${{ github.sha }}\n• <${{ github.server_url }}/${{ github.repository }}/actions/runs/${{ github.run_id }}|View Run>"
            }
          }
        ]
      }
  env:
    SLACK_WEBHOOK_URL: ${{ secrets.SLACK_WEBHOOK }}
```

### Email Summary (Optional)

```yaml
- name: Send Email Report
  if: always()
  uses: dawidd6/action-send-mail@v3
  with:
    server_address: smtp.gmail.com
    username: ${{ secrets.EMAIL_USER }}
    password: ${{ secrets.EMAIL_PASS }}
    subject: "MockBank Nightly: ${{ job.status }}"
    to: qa-team@example.com
    body: |
      Nightly Regression Run Complete
      Status: ${{ job.status }}
      Report: ${{ github.server_url }}/${{ github.repository }}/actions/runs/${{ github.run_id }}
```

---

## 6. Gate Decision Matrix

| Scenario | PR Gate | Nightly Gate | Action |
|----------|---------|--------------|--------|
| All tests pass | ✅ Allow merge | ✅ Green status | Normal flow |
| 1 smoke failure | ❌ Block merge | ⚠️ Alert sent | Fix before retry |
| P0 regression failure | N/A | 🚨 Critical alert | Hotfix priority |
| Flaky test detected | ⚠️ Retry once | 📊 Track in dashboard | Investigate |
| Timeout exceeded | ❌ Block merge | ⚠️ Performance alert | Optimize tests |

---

## 7. Related Documentation

- [Test Plan](test_plan.md) - Testing strategy
- [Mobile QA Module](mobile_qa_module.md) - Mobile testing integration
- [Traceability Dashboard](traceability_dashboard.md) - Coverage tracking
