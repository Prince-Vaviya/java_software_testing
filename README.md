# English → Hindi Query Translator

A lightweight, self-contained Python application for **English-to-Hindi** translation with input validation, long-text chunking, numeric/special-character handling, and UTF-8 Devanagari verification.

## Features
- **Local Lightweight Translation Engine (`src/translator.py`)**: Runs `Helsinki-NLP/opus-mt-en-hi` locally (offline-capable after first download).
- **Input Validator & Chunker (`src/validator.py`)**: Rejects empty/whitespace-only/non-string inputs and splits long multi-sentence paragraphs cleanly before translation.
- **Unicode Verification (`src/unicode_utils.py`)**: Verifies UTF-8 round-trip integrity, NFC normalization, Devanagari script range (`U+0900–U+097F`), and absence of corrupted/replacement characters.
- **Streamlit UI (`app.py`)**: Interactive web interface with quick-test preset buttons for all 6 test scenarios and live session translation history.
- **Automated `pytest` Suite (`tests/test_translation_suite.py`)**: Standalone test suite covering all 6 core test cases with zero external dataset dependencies.

## Project Structure
```text
.
├── app.py                          # Streamlit web UI
├── pyproject.toml                  # uv project & dependencies (Python 3.12)
├── src/
│   ├── __init__.py
│   ├── translator.py               # Local MarianMT English -> Hindi engine
│   ├── unicode_utils.py            # UTF-8 / NFC / Devanagari verification
│   └── validator.py                # Input validation & sentence chunking
└── tests/
    └── test_translation_suite.py   # Pytest suite for Test Cases 1–6
```

## Setup & Usage (with `uv`)

```bash
# 1. Install dependencies into .venv
uv sync

# 2. Run the automated test suite (all 6 test cases)
uv run pytest -v

# 3. Launch the Streamlit UI
uv run streamlit run app.py
```

## Covered Test Cases
1. **Valid Text Translation** — Translates standard English sentences into Devanagari Hindi.
2. **Long Sentence Translation** — Splits multi-clause paragraphs into chunks to avoid model truncation.
3. **Special Characters Handling** — Handles punctuation, currency symbols, and mixed symbols cleanly.
4. **Empty Input Validation** — Rejects `""`, whitespace-only, `None`, and non-string inputs with `ValidationError`.
5. **Numeric and Alphanumeric Input Handling** — Preserves pure numeric strings and retains numbers/codes inside translated sentences.
6. **Unicode Language Rendering Verification** — Verifies valid UTF-8, NFC normalization, Devanagari block characters, and Indic font styling in the UI.
