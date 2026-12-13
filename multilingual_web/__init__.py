"""Module 2: Multilingual AI Assistant (Google Gemini + Streamlit)."""

from multilingual_web.ai_engine import (
    DEFAULT_MODEL,
    SUPPORTED_LANGUAGES,
    AssistantReply,
    GeminiAssistant,
    LanguageConfig,
)
from multilingual_web.voice_io import synthesize_speech, transcribe_wav_bytes

__all__ = [
    "AssistantReply",
    "DEFAULT_MODEL",
    "GeminiAssistant",
    "LanguageConfig",
    "SUPPORTED_LANGUAGES",
    "synthesize_speech",
    "transcribe_wav_bytes",
]
