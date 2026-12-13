"""Module 2: Streamlit web frontend for the Multilingual AI Voice Assistant."""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
import sys

from dotenv import load_dotenv
import streamlit as st

# Allow running `streamlit run multilingual_web/app.py` from any working directory.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from multilingual_web.ai_engine import (
    DEFAULT_MODEL,
    SUPPORTED_LANGUAGES,
    GeminiAssistant,
)
from multilingual_web.voice_io import synthesize_speech, transcribe_wav_bytes

load_dotenv(PROJECT_ROOT / ".env")

st.set_page_config(
    page_title="JARVIS | Personal AI Voice Assistant",
    page_icon="🎙️",
    layout="wide",
)

CUSTOM_CSS = """
<style>
    .hero-card {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 60%, #0ea5e9 140%);
        border: 1px solid rgba(56, 189, 248, 0.35);
        border-radius: 14px;
        padding: 1.25rem 1.5rem;
        margin-bottom: 1rem;
        color: #f8fafc;
    }
    .hero-title {
        font-size: 1.65rem;
        font-weight: 700;
        margin: 0 0 0.3rem 0;
        letter-spacing: 0.02em;
    }
    .hero-sub {
        color: #cbd5e1;
        margin: 0;
        font-size: 0.95rem;
    }
    .status-pill {
        display: inline-block;
        padding: 0.25rem 0.65rem;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }
    .status-live {
        background-color: rgba(16, 185, 129, 0.18);
        color: #34d399;
        border: 1px solid rgba(16, 185, 129, 0.45);
    }
    .status-demo {
        background-color: rgba(245, 158, 11, 0.18);
        color: #fbbf24;
        border: 1px solid rgba(245, 158, 11, 0.45);
    }
</style>
"""


def _init_session_state() -> None:
    """Initialize Streamlit session state defaults."""
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": (
                    "Hello! I am your **Multilingual AI Voice Assistant**. "
                    "Type a message below or record your voice in your chosen language."
                ),
                "audio": None,
            }
        ]
    if "last_audio_hash" not in st.session_state:
        st.session_state.last_audio_hash = None


def _render_sidebar() -> tuple[str, str, str, bool]:
    """Render configuration controls and return (api_key, language, model, enable_tts)."""
    with st.sidebar:
        st.header("Assistant Controls")

        env_key = os.getenv("GEMINI_API_KEY", "")
        api_key = st.text_input(
            "Gemini API Key",
            value=env_key,
            type="password",
            help="Loaded from .env if present. Leave blank to test in Demo Mode.",
        )

        language = st.selectbox(
            "Response Language",
            options=list(SUPPORTED_LANGUAGES.keys()),
            index=0,
        )

        model = st.selectbox(
            "Gemini Model",
            options=[DEFAULT_MODEL, "gemini-2.5-pro"],
            index=0,
        )

        enable_tts = st.toggle("Speak responses aloud (gTTS)", value=True)

        if st.button("Clear Chat History", use_container_width=True):
            st.session_state.messages = []
            st.session_state.last_audio_hash = None
            st.rerun()

        st.divider()
        st.subheader("Project Modules")
        st.markdown(
            "**1. JARVIS CLI Assistant**\n"
            "`python run_jarvis.py` (voice) or `python run_jarvis.py --text`\n\n"
            "**2. Multilingual Web AI**\n"
            "This Streamlit + Gemini interface."
        )

    return api_key, language, model, enable_tts


def _append_reply(
    user_label: str,
    reply_text: str,
    *,
    lang_code: str,
    enable_tts: bool,
) -> None:
    """Save a user-assistant exchange and synthesize voice audio when enabled."""
    st.session_state.messages.append({"role": "user", "content": user_label, "audio": None})
    audio_bytes = synthesize_speech(reply_text, lang_code=lang_code) if enable_tts else None
    st.session_state.messages.append(
        {"role": "assistant", "content": reply_text, "audio": audio_bytes}
    )


def main() -> None:
    """Render the Multilingual AI Voice Assistant web application."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
    _init_session_state()

    api_key, language, model, enable_tts = _render_sidebar()
    lang_cfg = SUPPORTED_LANGUAGES[language]
    assistant = GeminiAssistant(api_key=api_key, model=model)

    st.markdown(
        """
        <div class="hero-card">
            <div class="hero-title">🎙️ Personal AI Voice Assistant System</div>
            <p class="hero-sub">
                Multilingual Web Assistant powered by Google Gemini AI &amp; Streamlit
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if assistant.is_live:
        st.markdown(
            f'<span class="status-pill status-live">● Live Gemini AI ({model}) · {language}</span>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<span class="status-pill status-demo">● Demo Mode (No API key set) · {language}</span>',
            unsafe_allow_html=True,
        )

    # Display conversation history
    for idx, msg in enumerate(st.session_state.messages):
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("audio"):
                is_latest = idx == len(st.session_state.messages) - 1
                st.audio(msg["audio"], format="audio/mp3", autoplay=is_latest)

    # Voice input control
    voice_clip = st.audio_input(f"Speak to JARVIS ({language})")
    if voice_clip is not None:
        raw_audio = voice_clip.getvalue()
        audio_hash = hashlib.sha256(raw_audio).hexdigest()
        if audio_hash != st.session_state.last_audio_hash:
            st.session_state.last_audio_hash = audio_hash
            with st.spinner("Listening and thinking..."):
                transcript = transcribe_wav_bytes(raw_audio, stt_locale=lang_cfg.stt_locale)
                reply = assistant.ask_audio(
                    raw_audio,
                    mime_type="audio/wav",
                    language=language,
                    transcript_hint=transcript,
                )
                user_text = f"🎤 {transcript}" if transcript else "🎤 *(Voice query)*"
                _append_reply(
                    user_text,
                    reply.text,
                    lang_code=lang_cfg.tts_code,
                    enable_tts=enable_tts,
                )
            st.rerun()

    # Text input control
    prompt = st.chat_input(f"Ask anything in {language}...")
    if prompt:
        with st.spinner("Generating response..."):
            reply = assistant.ask_text(
                prompt,
                language=language,
                history=st.session_state.messages,
            )
            _append_reply(
                prompt,
                reply.text,
                lang_code=lang_cfg.tts_code,
                enable_tts=enable_tts,
            )
        st.rerun()


if __name__ == "__main__":
    main()
