"""Automated test suite covering all 6 English-to-Hindi translation test cases."""

from __future__ import annotations

import pytest

from src.translator import EnglishToHindiTranslator
from src.unicode_utils import (
    contains_devanagari,
    extract_numeric_tokens,
    has_replacement_or_control_chars,
    verify_unicode_rendering,
    verify_utf8_roundtrip,
)
from src.validator import ValidationError, split_into_chunks, validate_input


@pytest.fixture(scope="module")
def translator() -> EnglishToHindiTranslator:
    """Load the local MarianMT English-to-Hindi model once for the test module."""
    return EnglishToHindiTranslator()


# ---------------------------------------------------------------------------
# 1. Valid Text Translation
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "sentence",
    [
        "Where is the nearest railway station?",
        "Please send me the meeting schedule for tomorrow morning.",
        "Good morning! How can I help you today?",
    ],
)
def test_valid_text_translation(
    translator: EnglishToHindiTranslator, sentence: str
) -> None:
    result = translator.translate(sentence)
    assert result.translated_text
    assert contains_devanagari(result.translated_text)
    assert result.unicode_report["is_valid_utf8"] is True
    assert result.chunks_count == 1


# ---------------------------------------------------------------------------
# 2. Long Sentence Translation
# ---------------------------------------------------------------------------
def test_long_sentence_chunking_unit() -> None:
    long_text = (
        "Yesterday I visited the city library to borrow two science textbooks for my exam. "
        "Because the main counter was closed for lunch, the assistant asked me to wait. "
        "I completed the online renewal form on my phone while sitting in the reading hall. "
        "Please let me know what time the library closes on Saturdays and public holidays."
    )
    chunks = split_into_chunks(long_text, max_chars=150)
    assert len(chunks) >= 3
    assert all(len(c) <= 150 for c in chunks)


def test_long_sentence_translation(translator: EnglishToHindiTranslator) -> None:
    long_text = (
        "Yesterday I visited the city library to borrow two science textbooks for my "
        "upcoming semester exam. Because the main counter was closed for lunch, the "
        "assistant asked me to wait for twenty minutes and complete the online renewal "
        "form on my phone. Please let me know what time the library closes on Saturdays "
        "and whether late fees apply during public holidays."
    )
    result = translator.translate(long_text, max_chunk_chars=200)
    assert result.chunks_count >= 2
    assert contains_devanagari(result.translated_text)
    assert len(result.translated_text) > 100
    assert not has_replacement_or_control_chars(result.translated_text)


# ---------------------------------------------------------------------------
# 3. Special Characters Handling
# ---------------------------------------------------------------------------
def test_special_characters_handling(translator: EnglishToHindiTranslator) -> None:
    query = "Urgent! Can you check my order (#ORD-2026 & ₹1,450/item) — is there a 10% discount?"
    result = translator.translate(query)
    assert result.translated_text
    assert contains_devanagari(result.translated_text)
    assert not has_replacement_or_control_chars(result.translated_text)
    assert verify_utf8_roundtrip(result.translated_text)


# ---------------------------------------------------------------------------
# 4. Empty Input Validation
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("bad_input", ["", "   ", "\n\t  ", None, 12345])
def test_empty_input_validation_unit(bad_input: object) -> None:
    with pytest.raises(ValidationError):
        validate_input(bad_input)


@pytest.mark.parametrize("bad_input", ["", "   ", "\n\t  "])
def test_empty_input_rejected_by_translator(
    translator: EnglishToHindiTranslator, bad_input: str
) -> None:
    with pytest.raises(ValidationError):
        translator.translate(bad_input)


# ---------------------------------------------------------------------------
# 5. Numeric and Alphanumeric Input Handling
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("numeric_only", ["12345", "2026-12-05", "₹1,500"])
def test_pure_numeric_input_preserved(
    translator: EnglishToHindiTranslator, numeric_only: str
) -> None:
    result = translator.translate(numeric_only)
    assert result.translated_text == numeric_only


def test_mixed_numeric_and_alphanumeric_translation(
    translator: EnglishToHindiTranslator,
) -> None:
    cases = [
        ("Your OTP is 482910 and ID is AB123.", ["482910", "AB123"]),
        ("The fee is 1500 rupees for code B2B.", ["1500", "B2B"]),
        ("My ticket number 4029 was created in 2026.", ["4029", "2026"]),
    ]
    for query, expected_tokens in cases:
        result = translator.translate(query)
        assert contains_devanagari(result.translated_text)
        for token in expected_tokens:
            assert token in result.translated_text
        assert extract_numeric_tokens(query) == expected_tokens


# ---------------------------------------------------------------------------
# 6. Unicode Language Rendering Verification
# ---------------------------------------------------------------------------
def test_unicode_language_rendering_verification(
    translator: EnglishToHindiTranslator,
) -> None:
    result = translator.translate("Good morning! How are you doing today?")
    report = verify_unicode_rendering(result.translated_text)
    assert report["is_valid_utf8"] is True
    assert report["is_nfc_normalized"] is True
    assert report["has_devanagari"] is True
    assert report["has_corrupted_chars"] is False
    assert int(report["devanagari_char_count"]) > 0
