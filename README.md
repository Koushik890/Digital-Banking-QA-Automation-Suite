# Digital Banking QA Automation Suite

Comprehensive QA automation framework demonstrating end-to-end quality assurance for a digital banking product across Web UI, API, Database, and CI/CD.

## 🎯 Project Overview

This project provides a complete QA automation framework for **MockBank**, a simulated digital banking application, covering:

- **Web UI Automation** - Playwright and Selenium-based tests with Page Object Model
- **Mobile Testing** - Selenium with Chrome mobile emulation (Appium-ready)
- **API Testing** - Functional, negative, and contract validation
- **Database Validation** - SQL assertions for data integrity
- **CI/CD Integration** - GitHub Actions with smoke and regression pipelines
- **Reporting** - HTML reports with screenshots and failure evidence

## 📁 Project Structure

```
Digital Banking QA Automation Suite/
├── mockbank/                    # Demo banking application
│   ├── api/                     # FastAPI backend
│   ├── ui/                      # Web frontend
│   └── database/                # SQLite schema
├── tests/
│   ├── api/                     # API test suites
│   ├── ui/                      # UI automation tests
│   ├── mobile/                  # Mobile automation tests
│   ├── db/                      # Database validation tests
│   └── conftest.py              # Shared fixtures
├── utils/                       # Helper utilities
├── reports/                     # Test report outputs
├── docs/                        # Documentation
└── .github/workflows/           # CI pipelines
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- pip
- Chrome browser (for mobile tests)

### Installation

```powershell
# Clone the repository
git clone <repo-url>
cd "Digital Banking QA Automation Suite"

# Create virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium firefox
```

### Start MockBank Application

```powershell
# Start the API server
uvicorn mockbank.api.main:app --reload --port 8000

# In a new terminal, serve the UI
python -m http.server 3000 --directory mockbank/ui
```

### Run Tests

```powershell
# Run smoke tests only
pytest -m smoke --html=reports/smoke_report.html

# Run full regression suite
pytest --html=reports/regression_report.html

# Run API tests only
pytest tests/api/ -v

# Run UI tests only
pytest tests/ui/ -v

# Run DB validation tests
pytest tests/db/ -v

# Run with specific browser
pytest tests/ui/ --browser firefox

# Run mobile smoke tests
pytest tests/mobile/ -m smoke -v --html=reports/mobile_report.html
```

## 📊 Test Coverage Summary

| Module | Smoke | Regression | Negative | Total |
|--------|-------|------------|----------|-------|
| Auth API | 2 | 3 | 3 | 8 |
| Beneficiaries API | 1 | 2 | 2 | 5 |
| Transfers API | 1 | 1 | 3 | 5 |
| Login UI | 2 | 1 | 1 | 4 |
| E2E Flows UI | 1 | 2 | 0 | 3 |
| Mobile | 5 | 0 | 0 | 5 |
| DB Validation | 2 | 4 | 0 | 6 |
| **Total** | **14** | **13** | **9** | **36** |

## 📋 Documentation

- [Test Plan](docs/test_plan.md) - Scope, environments, risks, criteria
- [Test Cases](docs/test_cases.md) - Detailed test case specifications
- [Traceability Matrix](docs/traceability_matrix.md) - Requirements to tests mapping
- [Mobile QA Module](docs/mobile_qa_module.md) - Mobile testing strategy
- [Quality Gates](docs/quality_gates_ci.md) - CI/CD quality gate specifications
- [Traceability Dashboard](docs/traceability_dashboard.md) - Coverage and risk tracking
- [Defect Template](docs/defect_template.md) - Bug report template
- [Sample Defects](docs/sample_defects/) - Example defect reports

## 🔄 CI/CD Pipelines

| Pipeline | Trigger | Suite | Report |
|----------|---------|-------|--------|
| PR Smoke | Pull Request | Smoke tests | Artifact |
| Nightly Regression | Scheduled (daily) | Full suite + Mobile | Artifact |

## 🛠 Technology Stack

| Category | Technology |
|----------|------------|
| Language | Python 3.10+ |
| Test Framework | pytest |
| Web UI Automation | Playwright |
| Mobile Automation | Selenium, Appium |
| API Testing | requests, httpx |
| Reporting | pytest-html |
| CI/CD | GitHub Actions |
| Database | SQLite |
| Backend | FastAPI |

## 📈 Quality Metrics

| Metric | Target |
|--------|--------|
| Smoke Suite Pass Rate | 100% |
| Regression Pass Rate | ≥ 95% |
| Flake Rate | < 2% |
| Smoke Suite Duration | < 2 minutes |
| Regression Suite Duration | < 10 minutes |

