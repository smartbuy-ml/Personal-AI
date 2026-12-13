"""Speech input (STT) and output (TTS) helpers with safe text fallbacks."""

from __future__ import annotations


class SpeechEngine:
    """Handles spoken output via pyttsx3 and spoken input via SpeechRecognition.

    Falls back gracefully to console I/O when `text_only=True` or when audio
    libraries/microphones are unavailable.
    """

    def __init__(self, text_only: bool = False, rate: int = 175) -> None:
        self.text_only = text_only
        self._tts_engine = None
        self._recognizer = None
        self._sr_module = None

        if not self.text_only:
            self._init_tts(rate)
            self._init_stt()

    def _init_tts(self, rate: int) -> None:
        """Initialize pyttsx3 if available."""
        try:
            import pyttsx3

            engine = pyttsx3.init()
            engine.setProperty("rate", rate)
            voices = engine.getProperty("voices")
            if voices:
                engine.setProperty("voice", voices[0].id)
            self._tts_engine = engine
        except Exception:
            self._tts_engine = None

    def _init_stt(self) -> None:
        """Initialize SpeechRecognition if available."""
        try:
            import speech_recognition as sr

            self._sr_module = sr
            self._recognizer = sr.Recognizer()
        except Exception:
            self._sr_module = None
            self._recognizer = None

    def speak(self, text: str) -> None:
        """Print JARVIS's response and speak it aloud when TTS is enabled."""
        print(f"JARVIS: {text}")
        if self._tts_engine is not None and not self.text_only:
            try:
                self._tts_engine.say(text)
                self._tts_engine.runAndWait()
            except Exception:
                # Keep running even if the audio device is busy or unavailable.
                pass

    def listen(self, timeout: int = 5, phrase_time_limit: int = 8) -> str:
        """Listen for a voice command, or prompt for typed input as fallback."""
        if self.text_only or self._recognizer is None or self._sr_module is None:
            return self._read_text_input()

        sr = self._sr_module
        try:
            with sr.Microphone() as source:
                print("\nListening... (speak now)")
                self._recognizer.adjust_for_ambient_noise(source, duration=0.4)
                audio = self._recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit,
                )
            print("Recognizing...")
            text = self._recognizer.recognize_google(audio)
            print(f"You: {text}")
            return text.strip()
        except sr.WaitTimeoutError:
            return ""
        except sr.UnknownValueError:
            self.speak("Sorry, I did not catch that. Please try again.")
            return ""
        except (OSError, AttributeError):
            # Missing PyAudio or microphone hardware -> switch smoothly to text input.
            print("Microphone unavailable; falling back to text input.")
            self.text_only = True
            return self._read_text_input()
        except Exception as exc:
            print(f"Speech recognition error ({exc}); please type your command.")
            return self._read_text_input()

    @staticmethod
    def _read_text_input() -> str:
        """Read a command from standard input."""
        try:
            return input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            return "exit"
