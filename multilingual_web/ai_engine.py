"""Google Gemini AI engine with multilingual prompting and Demo Mode fallback."""

from __future__ import annotations

from dataclasses import dataclass
import os
from typing import Sequence


@dataclass(frozen=True)
class LanguageConfig:
    """Language codes for AI prompting, SpeechRecognition, and gTTS."""

    name: str
    tts_code: str
    stt_locale: str


SUPPORTED_LANGUAGES: dict[str, LanguageConfig] = {
    "English": LanguageConfig("English", "en", "en-US"),
    "Hindi": LanguageConfig("Hindi", "hi", "hi-IN"),
    "Spanish": LanguageConfig("Spanish", "es", "es-ES"),
    "French": LanguageConfig("French", "fr", "fr-FR"),
    "German": LanguageConfig("German", "de", "de-DE"),
    "Japanese": LanguageConfig("Japanese", "ja", "ja-JP"),
    "Tamil": LanguageConfig("Tamil", "ta", "ta-IN"),
    "Arabic": LanguageConfig("Arabic", "ar", "ar-SA"),
    "Portuguese": LanguageConfig("Portuguese", "pt", "pt-PT"),
    "Chinese (Simplified)": LanguageConfig("Chinese (Simplified)", "zh-CN", "zh-CN"),
}

DEFAULT_MODEL = "gemini-2.5-flash"

_DEMO_TEMPLATES: dict[str, str] = {
    "English": (
        "[Demo Mode] I heard: \"{prompt}\". Add your GEMINI_API_KEY in .env or the sidebar "
        "to unlock live Google Gemini AI responses."
    ),
    "Hindi": (
        "[डेमो मोड] आपने कहा: \"{prompt}\"। लाइव Google Gemini AI उत्तर पाने के लिए "
        ".env या साइडबार में अपना GEMINI_API_KEY जोड़ें।"
    ),
    "Spanish": (
        "[Modo Demo] Recibí: \"{prompt}\". Agrega tu GEMINI_API_KEY en .env o en la barra "
        "lateral para activar respuestas en vivo de Google Gemini AI."
    ),
    "French": (
        "[Mode Démo] J'ai reçu : « {prompt} ». Ajoutez votre GEMINI_API_KEY dans .env ou "
        "la barre latérale pour activer Google Gemini AI."
    ),
}


@dataclass(frozen=True)
class AssistantReply:
    """Structured response returned by GeminiAssistant."""

    text: str
    is_demo: bool = False
    error: str | None = None


class GeminiAssistant:
    """Wrapper around the Google GenAI SDK with a safe Demo Mode fallback."""

    def __init__(
        self,
        api_key: str | None = None,
        model: str = DEFAULT_MODEL,
    ) -> None:
        resolved_key = (api_key if api_key is not None else os.getenv("GEMINI_API_KEY", "")).strip()
        self.api_key = resolved_key
        self.model = model
        self._client = self._build_client(resolved_key) if resolved_key else None

    @property
    def is_live(self) -> bool:
        """Return True when a live Gemini client is configured."""
        return self._client is not None

    @staticmethod
    def _build_client(api_key: str):
        """Instantiate google.genai.Client if the package is installed."""
        try:
            from google import genai

            return genai.Client(api_key=api_key)
        except Exception:
            return None

    @staticmethod
    def _system_instruction(language: str) -> str:
        """Build a concise multilingual assistant instruction."""
        return (
            "You are JARVIS, a helpful, intelligent personal AI voice assistant. "
            f"Always respond clearly and naturally in {language}. "
            "Keep answers concise and easy to listen to when read aloud, unless the user "
            "explicitly asks for a detailed breakdown."
        )

    @staticmethod
    def _format_history(history: Sequence[dict[str, str]] | None) -> str:
        """Format recent conversation turns as plain context."""
        if not history:
            return ""
        lines = []
        for msg in history[-6:]:
            role = "User" if msg.get("role") == "user" else "JARVIS"
            content = msg.get("content", "").strip()
            if content:
                lines.append(f"{role}: {content}")
        return "\n".join(lines)

    def _demo_reply(self, prompt: str, language: str) -> AssistantReply:
        """Return an informative offline Demo Mode reply when no API key is active."""
        template = _DEMO_TEMPLATES.get(language, _DEMO_TEMPLATES["English"])
        return AssistantReply(text=template.format(prompt=prompt), is_demo=True)

    def ask_text(
        self,
        prompt: str,
        *,
        language: str = "English",
        history: Sequence[dict[str, str]] | None = None,
    ) -> AssistantReply:
        """Generate a multilingual response for a text prompt."""
        cleaned = prompt.strip()
        if not cleaned:
            return AssistantReply(text="Please enter or say a question first.", is_demo=not self.is_live)

        if self._client is None:
            return self._demo_reply(cleaned, language)

        context = self._format_history(history)
        full_prompt = f"{context}\nUser: {cleaned}" if context else cleaned

        try:
            from google.genai import types

            response = self._client.models.generate_content(
                model=self.model,
                contents=full_prompt,
                config=types.GenerateContentConfig(
                    system_instruction=self._system_instruction(language),
                    temperature=0.7,
                ),
            )
            text = (response.text or "").strip()
            if not text:
                return AssistantReply(text="I received an empty response from Gemini.")
            return AssistantReply(text=text, is_demo=False)
        except Exception as exc:
            return AssistantReply(
                text=f"Could not reach Gemini AI ({exc}).",
                is_demo=False,
                error=str(exc),
            )

    def ask_audio(
        self,
        audio_bytes: bytes,
        *,
        mime_type: str = "audio/wav",
        language: str = "English",
        transcript_hint: str | None = None,
    ) -> AssistantReply:
        """Send recorded voice audio directly to Gemini, or fall back to transcript/demo."""
        if self._client is None:
            label = transcript_hint or "Voice message"
            return self._demo_reply(label, language)

        try:
            from google.genai import types

            audio_part = types.Part.from_bytes(data=audio_bytes, mime_type=mime_type)
            prompt = (
                f"Listen to the user's spoken request and reply naturally in {language}. "
                "Keep the answer concise and conversational."
            )
            response = self._client.models.generate_content(
                model=self.model,
                contents=[prompt, audio_part],
                config=types.GenerateContentConfig(
                    system_instruction=self._system_instruction(language),
                    temperature=0.7,
                ),
            )
            text = (response.text or "").strip()
            if not text:
                return AssistantReply(text="I could not generate a response from that audio.")
            return AssistantReply(text=text, is_demo=False)
        except Exception as exc:
            if transcript_hint:
                return self.ask_text(transcript_hint, language=language)
            return AssistantReply(
                text=f"Audio processing error ({exc}).",
                is_demo=False,
                error=str(exc),
            )
