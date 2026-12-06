# Requirements Traceability Matrix (RTM)

**Project:** English-to-Hindi Query Translator (Python + Edge Selenium POM + Cypress + JMeter + Jenkins)

| Req ID | Requirement / Locked Scenario | App Module(s) | Python `pytest` Coverage (`tests/test_translation_suite.py`) | Java Selenium POM (`TranslatorTests.java`) | Cypress E2E (`translate.cy.js`) | JMeter Load Plan (`translator_load_test.jmx`) | Status |
|---|---|---|---|---|---|---|---|
| **REQ-01** | **Valid Text Translation** — Translate standard English queries into Hindi Devanagari | `src/translator.py`, `app.py`, `api.py` | `test_valid_text_translation` (3 cases) | `test01_ValidTextTranslation` | `translates a valid English query...` | Scenario 1: `GET /health`, `POST /translate (Valid)` | **Covered** |
| **REQ-02** | **Long Sentence Translation** — Chunk paragraphs > 350 chars to prevent 512-token truncation | `src/validator.py` (`split_into_chunks`), `src/translator.py` | `test_long_sentence_chunking_unit`, `test_long_sentence_translation` (2 cases) | `test02_LongSentenceTranslation` | — | Scenario 2: `POST /translate (Long Paragraph)` | **Covered** |
| **REQ-03** | **Special Characters Handling** — Handle punctuation, symbols (`₹`, `#`, `&`, `%`, `—`) without corruption or HTML breakage | `src/validator.py`, `src/translator.py`, `app.py` | `test_special_characters_handling` (1 case) | `test03_SpecialCharactersHandling` | — | Covered via Scenario 1/2 UTF-8 payload checks | **Covered** |
| **REQ-04** | **Empty Input Validation** — Reject empty, whitespace-only, `None`, and non-string inputs before model inference | `src/validator.py` (`validate_input`), `app.py`, `api.py` | `test_empty_input_validation_unit` (5 cases), `test_empty_input_rejected_by_translator` (3 cases) | `test04_EmptyInputValidation` | — | Scenario 3: `POST /translate (Whitespace Invalid)` expecting HTTP `400` | **Covered** |
| **REQ-05** | **Numeric & Alphanumeric Input Handling** — Preserve pure numeric inputs and mixed IDs/OTPs during translation | `src/translator.py` (`_mask_protected_tokens`, `_restore_protected_tokens`) | `test_pure_numeric_input_preserved` (3 cases), `test_mixed_numeric_and_alphanumeric_translation` (1 case) | `test05_NumericAndAlphanumericInputHandling` | — | Scenario 2: `POST /translate (Alphanumeric)` (`482910`, `AB123`) | **Covered** |
| **REQ-06** | **Unicode Language Rendering Verification** — Verify UTF-8 round-trip, NFC normalization, Devanagari (`U+0900–U+097F`), and Indic CSS font stack | `src/unicode_utils.py`, `app.py` | `test_unicode_language_rendering_verification` (1 case) | `test06_UnicodeLanguageRenderingVerification` | Devanagari regex assertion `/[\u0900-\u097F]/` | UTF-8 response assertions across all scenarios | **Covered** |

---

### Reporting & Artifacts Mapping

| Deliverable | Tool | Generated Output Path |
|---|---|---|
| **POM + 6 Selenium Scenarios + Extent Report** | Java 21 + Maven + TestNG + ExtentReports 5 | `reports/ExtentReport.html` |
| **Screenshots & Execution Logs** | Selenium `TakesScreenshot` + `java.util.logging` | `reports/screenshots/*.png`, `reports/selenium_execution.log` |
| **1 Cypress Scenario** | Cypress E2E | `npx cypress run` console & XML/status |
| **3 JMeter Load Test Scenarios** | Apache JMeter 5.6.3 | `reports/jmeter_results.jtl`, `reports/jmeter_report/index.html` |
| **Python Unit & Integration Tests** | `uv` + `pytest` (19 tests) | JUnit XML `reports/pytest_results.xml` |
| **CI/CD Pipeline** | Jenkins (`Jenkinsfile`) | Orchestrates all stages & archives `reports/**` |

