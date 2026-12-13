"""Entry point for Module 1: JARVIS CLI Voice Assistant."""

from __future__ import annotations

import argparse
from pathlib import Path

from jarvis_cli.assistant import JarvisAssistant


def main() -> None:
    """Parse CLI arguments and launch the JARVIS assistant."""
    parser = argparse.ArgumentParser(
        description="JARVIS CLI Voice Assistant (Module 1 of Personal AI Voice Assistant System)"
    )
    parser.add_argument(
        "--text",
        action="store_true",
        help="Run in text-only mode (type commands instead of using a microphone).",
    )
    parser.add_argument(
        "--music-dir",
        type=Path,
        default=Path.home() / "Music",
        help="Directory containing local audio files for 'play music' (default: ~/Music).",
    )
    args = parser.parse_args()

    assistant = JarvisAssistant(text_only=args.text, music_dir=args.music_dir)
    assistant.run()


if __name__ == "__main__":
    main()
