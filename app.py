"""Streamlit UI for the English-to-Hindi Translator."""

from __future__ import annotations

import html

import streamlit as st

from src.translator import DEFAULT_MODEL_NAME, EnglishToHindiTranslator
from src.validator import ValidationError

TEST_PRESETS: dict[str, str] = {
    "1. Valid Sentence": "Where is the nearest railway station?",
    "2. Long Paragraph": (
        "Yesterday I visited the city library to borrow two science textbooks for my "
        "upcoming semester exam. Because the main counter was closed for lunch, the "
        "assistant asked me to wait for twenty minutes and complete the online renewal "
        "form on my phone. Please let me know what time the library closes on Saturdays "
        "and whether late fees apply during public holidays."
    ),
    "3. Special Characters": (
        "Urgent! Can you check my order (#ORD-2026 & ₹1,450/item) — is there a 10% discount?"
    ),
    "4. Empty / Whitespace": "    \n\t   ",
    "5. Numeric & Alphanumeric": "Your OTP is 482910 and ID is AB123.",
    "6. Unicode Verification": "Good morning! How are you doing today?",
}


@st.cache_resource(show_spinner="Loading local English-to-Hindi model...")
def load_translator() -> EnglishToHindiTranslator:
    """Load and cache the MarianMT translator across Streamlit reruns."""
    return EnglishToHindiTranslator(DEFAULT_MODEL_NAME)


def main() -> None:
    st.set_page_config(
        page_title="English → Hindi Translator",
        page_icon="🇮🇳",
        layout="centered",
    )

    st.markdown(
        """
        <style>
        .hindi-output {
            font-family: "Kohinoor Devanagari", "Noto Sans Devanagari",
                         "Devanagari Sangam MN", sans-serif;
            font-size: 1.35rem;
            line-height: 1.75;
            padding: 1rem 1.25rem;
            border-radius: 0.5rem;
            background-color: #f0f7f4;
            border-left: 4px solid #1b7f5a;
            color: #111827;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.title("English → Hindi Query Translator")
    st.caption(
        f"Local inference via `{DEFAULT_MODEL_NAME}` • Input validation, "
        "long-text chunking, and UTF-8 Devanagari verification"
    )

    if "query_input" not in st.session_state:
        st.session_state["query_input"] = TEST_PRESETS["1. Valid Sentence"]
    if "history" not in st.session_state:
        st.session_state["history"] = []

    with st.sidebar:
        st.header("Test Case Presets")
        st.write("Click a preset to populate the input box:")
        for label, sample in TEST_PRESETS.items():
            if st.button(label, use_container_width=True):
                st.session_state["query_input"] = sample

        st.divider()
        st.subheader("Session History")
        if not st.session_state["history"]:
            st.caption("No translations in this session yet.")
        else:
            if st.button("Clear History", use_container_width=True):
                st.session_state["history"] = []
                st.rerun()
            for item in reversed(st.session_state["history"][-5:]):
                st.markdown(f"**EN:** {item['source']}")
                st.markdown(f"**HI:** {item['target']}")
                st.caption(f"{item['latency_ms']} ms • {item['chunks']} chunk(s)")
                st.divider()

    translator = load_translator()

    user_input = st.text_area(
        "Enter English query",
        key="query_input",
        height=140,
        placeholder="Type your English query here...",
    )

    if st.button("Translate to Hindi", type="primary"):
        try:
            result = translator.translate(user_input)
        except ValidationError as exc:
            st.error(f"Validation Error: {exc}")
            return

        st.session_state["history"].append(
            {
                "source": result.source_text,
                "target": result.translated_text,
                "latency_ms": result.latency_ms,
                "chunks": result.chunks_count,
            }
        )

        st.subheader("Hindi Translation")
        st.markdown(
            f'<div class="hindi-output">{html.escape(result.translated_text)}</div>',
            unsafe_allow_html=True,
        )

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Latency", f"{result.latency_ms} ms")
        col2.metric("Chunks", result.chunks_count)
        col3.metric("Devanagari Chars", result.unicode_report["devanagari_char_count"])
        col4.metric(
            "UTF-8 / NFC",
            "Valid" if result.unicode_report["is_valid_utf8"] else "Invalid",
        )

        with st.expander("Unicode & Validation Report"):
            st.json(result.unicode_report)


if __name__ == "__main__":
    main()
