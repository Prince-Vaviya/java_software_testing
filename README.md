# English → Hindi Query Translator (Python App + Full STQA Testing Suite)

A Python **English-to-Hindi** query translator built with `uv`, Streamlit, FastAPI, and a local `Helsinki-NLP/opus-mt-en-hi` model—paired with a complete **STQA testing & CI/CD suite**.

## Application Stack (100% Python)
- **Core Modules (`src/`)**:
  - `src/validator.py`: Fail-fast input validation (`ValidationError`) and sentence chunking (`max_chars=350`).
  - `src/translator.py`: Local MarianMT translation with numeric/alphanumeric token preservation and `time.perf_counter()` latency tracking.
  - `src/unicode_utils.py`: UTF-8 round-trip, NFC normalization, and Devanagari block (`U+0900–U+097F`) checks.
- **Streamlit UI (`app.py`)**: Interactive web interface on port `8501` with 6 test presets and Session History.
- **FastAPI Endpoint (`api.py`)**: REST endpoint on port `8000` (`GET /health`, `POST /translate`) for JMeter load testing.

## STQA Deliverables
1. **Java Selenium POM + 6 Critical Scenarios**: `selenium-tests/` (Maven + TestNG + Microsoft EdgeDriver)
2. **1 Cypress E2E Scenario**: `cypress/e2e/translate.cy.js`
3. **3 JMeter Load Test Scenarios**: `jmeter/translator_load_test.jmx`
4. **Java Extent Reports**: `reports/ExtentReport.html` (`com.aventstack:extentreports`)
5. **Screenshots & Logging**: `reports/screenshots/*.png` and `reports/selenium_execution.log`
6. **Defect Report**: `docs/Defect_Report.md`
7. **Traceability Matrix**: `docs/Traceability_Matrix.md`
8. **Jenkins Pipeline**: `Jenkinsfile`

## Quick Commands

```bash
# 1. Python locked unit & model tests (19 tests)
uv run pytest -v

# 2. Start Streamlit UI (port 8501) and FastAPI endpoint (port 8000)
uv run streamlit run app.py
uv run uvicorn api:app --host 127.0.0.1 --port 8000

# 3. Run Java Selenium POM + Extent Reports (6 scenarios in Edge)
cd selenium-tests && mvn test -Dapp.url=http://localhost:8501 -Dheadless=true

# 4. Run Cypress (1 scenario)
env -u ELECTRON_RUN_AS_NODE npx cypress run --browser edge --headless

# 5. Run JMeter (3 load scenarios -> HTML dashboard)
jmeter -n -t jmeter/translator_load_test.jmx -l reports/jmeter_results.jtl -e -o reports/jmeter_report
```
