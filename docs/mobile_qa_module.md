# Mobile QA Module

Comprehensive mobile testing strategy using **Appium** for native app interaction and **Selenium WebDriver** for mobile web testing on MockBank's responsive web application.

---

## 1. Technology Stack

| Tool | Version | Purpose |
|------|---------|---------|
| **Appium** | 2.x | Mobile automation server |
| **Selenium WebDriver** | 4.15+ | Mobile Chrome/Firefox automation |
| **Appium Python Client** | 3.x | Python bindings for Appium |
| **Android Studio** | Latest | Emulator management |
| **ADB** | Platform Tools | Real device connection |

```bash
# Installation
pip install Appium-Python-Client selenium
npm install -g appium
appium driver install uiautomator2
```

---

## 2. Device Support Matrix

### Emulators (CI Environment)

| Device Profile | Resolution | Android API | Status |
|---------------|------------|-------------|--------|
| Pixel 7 | 1080x2400 | 34 (Android 14) | ✅ Primary |
| Pixel 4 | 1080x2280 | 30 (Android 11) | ✅ Secondary |
| Nexus 7 Tablet | 1200x1920 | 33 (Android 13) | ✅ Tablet |

### Real Device (Optional)

| Requirement | Details |
|-------------|---------|
| Connection | USB debugging enabled via ADB |
| Min Android | Android 10 (API 29) |
| Verification | `adb devices` shows connected device |

```bash
# Real device setup
adb devices                    # Verify connection
adb shell getprop ro.build.version.sdk  # Check API level
```

---

## 3. Android Version Test Matrix

| Android Version | API Level | Priority | Coverage |
|-----------------|-----------|----------|----------|
| Android 14 | 34 | P0 | Full smoke + regression |
| Android 13 | 33 | P1 | Smoke suite |
| Android 12 | 31 | P1 | Smoke suite |
| Android 11 | 30 | P2 | Critical paths only |
| Android 10 | 29 | P2 | Login + Transfer only |

### Screen Size Matrix

| Category | Resolution | Aspect Ratio | Test Focus |
|----------|------------|--------------|------------|
| Small Phone | 720x1280 | 16:9 | Layout validation |
| Standard Phone | 1080x2400 | 20:9 | **Primary testing** |
| Large Phone | 1440x3200 | 20:9 | Responsive scaling |
| Tablet | 1200x1920 | 16:10 | Dashboard layout |

---

## 4. Mobile Smoke Suite (5 Tests)

| Test ID | Test Name | Priority | Est. Time |
|---------|-----------|----------|-----------|
| MOB-SMOKE-001 | Mobile Login Flow | P0 | 30s |
| MOB-SMOKE-002 | Dashboard Load & Navigation | P0 | 25s |
| MOB-SMOKE-003 | Add Beneficiary (Mobile) | P0 | 40s |
| MOB-SMOKE-004 | Quick Transfer Flow | P0 | 45s |
| MOB-SMOKE-005 | Transaction History View | P1 | 20s |

**Total Smoke Duration:** ~2.5 minutes

### Test Specifications

```python
@pytest.mark.mobile
@pytest.mark.smoke
class TestMobileSmoke:
    
    def test_mob_smoke_001_login(self, mobile_driver):
        """Verify user can login on mobile viewport"""
        login_page = MobileLoginPage(mobile_driver)
        login_page.enter_credentials("testuser", "password123")
        login_page.tap_login_button()
        assert login_page.is_dashboard_visible()
    
    def test_mob_smoke_002_dashboard(self, mobile_driver):
        """Verify dashboard loads with balance and menu"""
        dashboard = MobileDashboardPage(mobile_driver)
        assert dashboard.is_balance_displayed()
        assert dashboard.is_hamburger_menu_visible()
    
    def test_mob_smoke_003_add_beneficiary(self, mobile_driver):
        """Verify beneficiary can be added via mobile"""
        beneficiary_page = MobileBeneficiaryPage(mobile_driver)
        beneficiary_page.add_beneficiary("John Doe", "1234567890")
        assert beneficiary_page.is_success_toast_visible()
    
    def test_mob_smoke_004_transfer(self, mobile_driver):
        """Verify quick transfer works on mobile"""
        transfer_page = MobileTransferPage(mobile_driver)
        transfer_page.select_beneficiary("John Doe")
        transfer_page.enter_amount("100")
        transfer_page.tap_transfer()
        assert transfer_page.is_confirmation_visible()
    
    def test_mob_smoke_005_history(self, mobile_driver):
        """Verify transaction history loads"""
        history_page = MobileHistoryPage(mobile_driver)
        assert history_page.get_transaction_count() >= 1
```

---

## 5. Evidence Capture

### Screenshots (Automatic)

| Trigger | Storage Path | Retention |
|---------|--------------|-----------|
| Test Pass | `reports/mobile/screenshots/pass/` | 7 days |
| Test Fail | `reports/mobile/screenshots/fail/` | 30 days |
| Each Step | `reports/mobile/screenshots/steps/` | 7 days |

```python
# Screenshot capture utility
def capture_mobile_screenshot(driver, name):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = f"reports/mobile/screenshots/{name}_{timestamp}.png"
    driver.save_screenshot(path)
    allure.attach.file(path, name=name, attachment_type=AttachmentType.PNG)
    return path
```

### Video Recording (Optional)

| Tool | Platform | Configuration |
|------|----------|---------------|
| **Appium** | Android | `recordScreen` capability |
| **scrcpy** | Real Device | External screen capture |

```python
# Enable video recording in capabilities
capabilities = {
    "appium:automationName": "UiAutomator2",
    "appium:settings[enableRecordingScreen]": True
}

# Start/stop recording
driver.start_recording_screen()
# ... test execution ...
video_base64 = driver.stop_recording_screen()
```

---

## 6. CI Integration

### Mobile Test Job (Nightly)

```yaml
mobile-tests:
  runs-on: ubuntu-latest
  steps:
    - name: Setup Android Emulator
      uses: reactivecircus/android-emulator-runner@v2
      with:
        api-level: 34
        target: google_apis
        arch: x86_64
        profile: pixel_7
    
    - name: Start Appium Server
      run: appium &
    
    - name: Run Mobile Smoke Suite
      run: pytest tests/mobile/ -m smoke --html=reports/mobile_report.html
    
    - name: Upload Mobile Artifacts
      uses: actions/upload-artifact@v4
      with:
        name: mobile-test-evidence
        path: |
          reports/mobile_report.html
          reports/mobile/screenshots/
```

---

## 7. Appium Capabilities Reference

```python
# Android Chrome (Responsive Web)
MOBILE_WEB_CAPS = {
    "platformName": "Android",
    "appium:automationName": "UiAutomator2",
    "appium:deviceName": "Pixel_7_API_34",
    "browserName": "Chrome",
    "appium:chromedriverAutodownload": True
}

# Native App (if applicable)
NATIVE_APP_CAPS = {
    "platformName": "Android",
    "appium:automationName": "UiAutomator2",
    "appium:deviceName": "Pixel_7_API_34",
    "appium:app": "/path/to/mockbank.apk"
}
```

---

## 8. Related Documentation

- [Test Plan](test_plan.md) - Overall testing strategy
- [Test Cases](test_cases.md) - Detailed test specifications
- [Quality Gates](quality_gates_ci.md) - CI pipeline integration
