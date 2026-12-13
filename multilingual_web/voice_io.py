"""Voice input transcription and multilingual gTTS audio synthesis helpers."""

from __future__ import annotations

import io


def transcribe_wav_bytes(audio_bytes: bytes, stt_locale: str = "en-US") -> str | None:
    """Transcribe WAV audio bytes into text using SpeechRecognition.

    Returns None when transcription fails or SpeechRecognition is unavailable.
    """
    if not audio_bytes:
        return None
    try:
        import speech_recognition as sr

        recognizer = sr.Recognizer()
        with sr.AudioFile(io.BytesIO(audio_bytes)) as source:
            audio_data = recognizer.record(source)
        return recognizer.recognize_google(audio_data, language=stt_locale).strip()
    except Exception:
        return None


def synthesize_speech(text: str, lang_code: str = "en") -> bytes | None:
    """Convert response text into MP3 audio bytes using gTTS."""
    cleaned = text.strip()
    if not cleaned:
        return None
    try:
        from gtts import gTTS

        buffer = io.BytesIO()
        tts = gTTS(text=cleaned, lang=lang_code, slow=False)
        tts.write_to_fp(buffer)
        buffer.seek(0)
        return buffer.read()
    except Exception:
        return None
