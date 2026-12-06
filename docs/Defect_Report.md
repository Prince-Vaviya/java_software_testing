# Defect Report — English-to-Hindi Query Translator

**Project:** English-to-Hindi Query Translator  
**Environment:** Python 3.12 (`uv`), `Helsinki-NLP/opus-mt-en-hi`, Streamlit, FastAPI, Microsoft Edge + Selenium 4, macOS arm64  

---

| Defect ID | Summary | Severity | Priority | Module | Status |
|---|---|---|---|---|---|
| **DEF-001** | Seq2seq model drops/corrupts numeric & alphanumeric tokens | Critical | P1 | `src/translator.py` | **Fixed & Verified** |
| **DEF-002** | Adjacent 4-digit placeholders merged & converted to Devanagari numerals | High | P1 | `src/translator.py` | **Fixed & Verified** |
| **DEF-003** | PyTorch MPS backend hangs on test process exit on macOS | Medium | P2 | `src/translator.py` | **Fixed & Verified** |
| **DEF-004** | Unescaped `<` / `>` special characters could break UI HTML block | Medium | P2 | `app.py` | **Fixed & Verified** |

---

### Detailed Defect Entries

#### DEF-001 — Numeric and Alphanumeric Token Corruption
- **Test Case Reference:** TC-05 (Numeric & Alphanumeric Input Handling)
- **Steps to Reproduce:**
  1. Pass `"Your OTP is 482910 and ID is AB123."` or `"The fee is 1500 rupees for code B2B."` to `MarianMTModel.generate()`.
- **Expected Result:** Exact numeric and alphanumeric values (`482910`, `AB123`, `1500`, `B2B`) appear unchanged in the Hindi translation.
- **Actual Result (Before Fix):** Model output `48210` instead of `482910`, `183` instead of `AB123`, and `100` instead of `1500`.
- **Root Cause:** Subword seq2seq translation alters/hallucinates rare alphanumeric codes and numbers when processed directly.
- **Resolution:** Added `_mask_protected_tokens()` and `_restore_protected_tokens()` in `src/translator.py` plus pure-numeric bypass for inputs with no alphabetic words. Verified passing in `pytest` (`test_mixed_numeric_and_alphanumeric_translation`) and Selenium (`test05_NumericAndAlphanumericInputHandling`).

#### DEF-002 — Sequential Placeholder Collision & Devanagari Numeral Conversion
- **Test Case Reference:** TC-05 (Numeric & Alphanumeric Input Handling)
- **Steps to Reproduce:**
  1. Translate `"My ticket number 4029 was created in 2026."` using consecutive placeholders `9901`, `9902`.
- **Expected Result:** Both `4029` and `2026` restored accurately.
- **Actual Result (Before Fix):** Model output `"मेरा टिकट संख्या ९90२ में बनाया गया था ।"` (collapsed placeholders and converted digits to Devanagari `९`, `२`).
- **Root Cause:** Consecutive `990x` placeholders shared prefix subwords, and restoration only matched ASCII digits `[0-9]`.
- **Resolution:** Spaced numeric placeholders (`731`, stepping by `111`) and normalized Devanagari digits (`०–९` → `0–9`) in `_restore_protected_tokens()`. Verified passing in `pytest` (19/19).

#### DEF-003 — PyTorch MPS Exit Hang on macOS
- **Test Case Reference:** Suite Execution (`pytest`)
- **Steps to Reproduce:**
  1. Initialize `MarianMTModel` on `mps` device and execute `uv run pytest -v`.
- **Expected Result:** Process terminates cleanly right after test summary prints.
- **Actual Result (Before Fix):** Tests finished, then process stalled at exit requiring manual cancellation.
- **Resolution:** Configured `self.device = "cpu"` in `EnglishToHindiTranslator.__init__()`; full 19-test suite completes cleanly in ~10s.

#### DEF-004 — Raw HTML Rendering Risk with Special Characters
- **Test Case Reference:** TC-03 (Special Characters Handling) & TC-06 (Unicode Rendering)
- **Steps to Reproduce:**
  1. Render `result.translated_text` inside `<div class="hindi-output">{...}</div>` when input contains `<` or `>`.
- **Expected Result:** Special characters render safely as plain text inside the styled box.
- **Resolution:** Wrapped output with `html.escape(result.translated_text)` in `app.py`.

