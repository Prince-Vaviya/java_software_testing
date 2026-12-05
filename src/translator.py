"""Local lightweight English-to-Hindi translation engine using MarianMT."""

from __future__ import annotations

import re
import time
import unicodedata
from dataclasses import dataclass

import torch
from transformers import MarianMTModel, MarianTokenizer

from src.unicode_utils import verify_unicode_rendering
from src.validator import split_into_chunks, validate_input

DEFAULT_MODEL_NAME = "Helsinki-NLP/opus-mt-en-hi"
_HAS_ALPHA_WORD_RE = re.compile(r"[A-Za-z]{2,}")
_PROTECTED_TOKEN_RE = re.compile(r"\b(?=[A-Za-z0-9/-]*\d)[A-Za-z0-9][A-Za-z0-9./,-]*\b")


_DEVANAGARI_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")


def _mask_protected_tokens(text: str) -> tuple[str, dict[str, str]]:
    """Replace numeric/alphanumeric tokens with distinct placeholders for seq2seq."""
    mapping: dict[str, str] = {}
    counter = 731

    def _replace(match: re.Match[str]) -> str:
        nonlocal counter
        original = match.group(0)
        # Preserve trailing sentence punctuation if captured accidentally.
        trailing = ""
        if original.endswith((".", ",")):
            trailing = original[-1]
            original = original[:-1]
        while str(counter) in text or str(counter) in mapping:
            counter += 111
        placeholder = str(counter)
        counter += 111
        mapping[placeholder] = original
        return f"{placeholder}{trailing}"

    masked = _PROTECTED_TOKEN_RE.sub(_replace, text)
    return masked, mapping


def _restore_protected_tokens(text: str, mapping: dict[str, str]) -> str:
    """Restore original numeric/alphanumeric tokens from placeholders."""
    if not mapping:
        return text

    def _replace_match(match: re.Match[str]) -> str:
        ascii_token = match.group(0).translate(_DEVANAGARI_DIGITS)
        return mapping.get(ascii_token, match.group(0))

    return re.sub(r"[0-9०-९]+", _replace_match, text)


@dataclass(frozen=True)
class TranslationResult:
    """Structured output returned by the translation engine."""

    source_text: str
    translated_text: str
    chunks_count: int
    latency_ms: float
    model_name: str
    unicode_report: dict[str, object]


class EnglishToHindiTranslator:
    """Translates validated English text to Hindi using a local MarianMT model."""

    def __init__(self, model_name: str = DEFAULT_MODEL_NAME) -> None:
        self.model_name = model_name
        self.device = "cpu"
        self.tokenizer = MarianTokenizer.from_pretrained(model_name)
        self.model = MarianMTModel.from_pretrained(model_name).to(self.device)
        self.model.eval()

    def _translate_chunk(self, chunk: str) -> str:
        # Preserve purely numeric/symbolic inputs (e.g., "12345", "₹500", "2026-12-05")
        # instead of letting the seq2seq model hallucinate words.
        if not _HAS_ALPHA_WORD_RE.search(chunk):
            return chunk

        masked_chunk, token_map = _mask_protected_tokens(chunk)

        encoded = self.tokenizer(
            [masked_chunk],
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=512,
        )
        encoded = {k: v.to(self.device) for k, v in encoded.items()}

        with torch.no_grad():
            generated = self.model.generate(
                **encoded,
                num_beams=4,
                early_stopping=True,
            )

        decoded = self.tokenizer.decode(generated[0], skip_special_tokens=True)
        restored = _restore_protected_tokens(decoded.strip(), token_map)
        return unicodedata.normalize("NFC", restored)

    def translate(self, text: object, max_chunk_chars: int = 350) -> TranslationResult:
        """Validate ``text``, split long inputs into chunks, and translate to Hindi."""
        start = time.perf_counter()
        cleaned = validate_input(text)
        chunks = split_into_chunks(cleaned, max_chars=max_chunk_chars)

        translated_chunks = [self._translate_chunk(chunk) for chunk in chunks]
        translated_text = unicodedata.normalize(
            "NFC", " ".join(part for part in translated_chunks if part).strip()
        )

        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
        return TranslationResult(
            source_text=cleaned,
            translated_text=translated_text,
            chunks_count=len(chunks),
            latency_ms=elapsed_ms,
            model_name=self.model_name,
            unicode_report=verify_unicode_rendering(translated_text),
        )

