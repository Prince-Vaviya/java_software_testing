"""Unicode, Devanagari script, and numeric/alphanumeric verification utilities."""

from __future__ import annotations

import re
import unicodedata

_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
_LATIN_WORD_RE = re.compile(r"[A-Za-z]")
_NUMERIC_OR_ALNUM_RE = re.compile(r"\b(?=[A-Za-z0-9-]*\d)[A-Za-z0-9][A-Za-z0-9./,-]*\b")


def contains_devanagari(text: str) -> bool:
    """Return True if ``text`` contains at least one Devanagari character."""
    return bool(_DEVANAGARI_RE.search(text))


def count_devanagari_chars(text: str) -> int:
    """Count characters in the Unicode Devanagari block (U+0900–U+097F)."""
    return len(_DEVANAGARI_RE.findall(text))


def contains_latin_letters(text: str) -> bool:
    """Return True if ``text`` contains ASCII alphabetic characters."""
    return bool(_LATIN_WORD_RE.search(text))


def has_replacement_or_control_chars(text: str) -> bool:
    """Detect replacement glyphs (U+FFFD), null bytes, or unpaired surrogates."""
    if "\ufffd" in text or "\x00" in text:
        return True
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        return True
    return False


def verify_utf8_roundtrip(text: str) -> bool:
    """Verify lossless UTF-8 encoding/decoding and NFC normalization."""
    try:
        decoded = text.encode("utf-8").decode("utf-8")
    except UnicodeError:
        return False
    return decoded == text and unicodedata.is_normalized("NFC", text)


def extract_numeric_tokens(text: str) -> list[str]:
    """Extract numeric and alphanumeric identifier tokens (e.g. '2026', 'ID-104')."""
    return _NUMERIC_OR_ALNUM_RE.findall(text)


def verify_unicode_rendering(text: str) -> dict[str, object]:
    """Inspect a translated string for valid UTF-8, NFC normalization, and Devanagari script."""
    normalized = unicodedata.normalize("NFC", text)
    dev_count = count_devanagari_chars(normalized)
    return {
        "is_valid_utf8": verify_utf8_roundtrip(normalized),
        "is_nfc_normalized": unicodedata.is_normalized("NFC", normalized),
        "has_devanagari": dev_count > 0,
        "devanagari_char_count": dev_count,
        "total_chars": len(normalized),
        "has_corrupted_chars": has_replacement_or_control_chars(normalized),
    }

