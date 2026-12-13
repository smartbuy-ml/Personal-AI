"""Main loop for the JARVIS CLI Voice Assistant."""

from __future__ import annotations

from pathlib import Path

from jarvis_cli.commands import handle_command, time_based_greeting
from jarvis_cli.speech import SpeechEngine


class JarvisAssistant:
    """Coordinates listening, command execution, and spoken replies."""

    def __init__(
        self,
        *,
        text_only: bool = False,
        music_dir: Path | None = None,
        speech: SpeechEngine | None = None,
    ) -> None:
        self.speech = speech or SpeechEngine(text_only=text_only)
        self.music_dir = music_dir

    def greet(self) -> None:
        """Announce JARVIS startup with a time-aware greeting."""
        greeting = time_based_greeting()
        self.speech.speak(
            f"{greeting}! I am JARVIS, your personal voice assistant. "
            "Say 'help' to hear what I can do."
        )

    def process_once(self, query: str) -> bool:
        """Execute one command and return True to keep running, False to exit."""
        result = handle_command(query, music_dir=self.music_dir)
        if result.response:
            self.speech.speak(result.response)
        return not result.should_exit

    def run(self) -> None:
        """Run the interactive assistant loop until the user exits."""
        self.greet()
        while True:
            query = self.speech.listen()
            if not query:
                continue
            if not self.process_once(query):
                break
