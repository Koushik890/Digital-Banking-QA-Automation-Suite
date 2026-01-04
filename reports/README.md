# Reports Directory

Test reports will be generated here when tests are run.

## Report Types

| File | Description |
|------|-------------|
| `smoke_report.html` | PR smoke test results |
| `regression_report.html` | Full regression suite results |
| `api_report.html` | API tests only |
| `db_report.html` | Database validation tests |
| `screenshots/` | Failure screenshots |
| `logs/` | Test execution logs |

## Generating Reports

```powershell
# Smoke tests with report
pytest -m smoke --html=reports/smoke_report.html

# Full regression with report
pytest --html=reports/regression_report.html

# API tests only
pytest tests/api/ --html=reports/api_report.html
```
