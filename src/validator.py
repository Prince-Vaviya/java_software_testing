"""Input validation and sentence chunking for English-to-Hindi translation."""

from __future__ import annotations

import re
import unicodedata


class ValidationError(ValueError):
    """Raised when user input fails pre-translation validation."""


def validate_input(text: object, max_chars: int = 10_000) -> str:
    """Validate, NFC-normalize, and strip user input text.

    Raises:
        ValidationError: If text is None, not a string, empty/whitespace-only,
            or exceeds ``max_chars``.
    """
    if text is None or not isinstance(text, str):
        raise ValidationError("Input must be a text string.")

    normalized = unicodedata.normalize("NFC", text).strip()
    if not normalized:
        raise ValidationError("Input text cannot be empty or whitespace-only.")

    if len(normalized) > max_chars:
        raise ValidationError(
            f"Input exceeds maximum allowed length of {max_chars} characters."
        )

    return normalized


def _split_long_segment(segment: str, max_chars: int) -> list[str]:
    """Split a single long segment on clause boundaries or spaces without breaking words."""
    if len(segment) <= max_chars:
        return [segment]

    # Try clause boundaries first (comma, semicolon, colon), then spaces.
    tokens = re.split(r"(?<=[,;:])\s+", segment)
    if len(tokens) == 1:
        tokens = segment.split()

    chunks: list[str] = []
    current = ""
    for token in tokens:
        if len(token) > max_chars:
            if current:
                chunks.append(current)
                current = ""
            # Hard-split an abnormally long unbroken token as last resort.
            for idx in range(0, len(token), max_chars):
                chunks.append(token[idx : idx + max_chars])
            continue

        candidate = f"{current} {token}".strip() if current else token
        if len(candidate) <= max_chars:
            current = candidate
        else:
            chunks.append(current)
            current = token

    if current:
        chunks.append(current)
    return chunks


def split_into_chunks(text: str, max_chars: int = 350) -> list[str]:
    """Split validated text into chunks that fit safely within model limits."""
    if len(text) <= max_chars:
        return [text]

    sentences = re.split(r"(?<=[.!?।])\s+", text)
    chunks: list[str] = []
    current = ""

    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue

        if len(sentence) > max_chars:
            if current:
                chunks.append(current)
                current = ""
            chunks.extend(_split_long_segment(sentence, max_chars))
            continue

        candidate = f"{current} {sentence}".strip() if current else sentence
        if len(candidate) <= max_chars:
            current = candidate
        else:
            chunks.append(current)
            current = sentence

    if current:
        chunks.append(current)

    return chunks

