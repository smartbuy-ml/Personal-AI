"""Command routing and task execution for the JARVIS CLI assistant."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import os
from pathlib import Path
import random
import subprocess
import sys
from typing import Callable
from urllib.parse import quote_plus
import webbrowser


@dataclass(frozen=True)
class CommandResult:
    """Outcome of handling a single user command."""

    response: str
    should_exit: bool = False


WEBSITE_URLS: dict[str, str] = {
    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "github": "https://github.com",
    "wikipedia": "https://www.wikipedia.org",
    "stackoverflow": "https://stackoverflow.com",
    "gmail": "https://mail.google.com",
}

# Maps user-friendly app names to per-platform executable command lists.
APP_COMMANDS: dict[str, dict[str, list[str]]] = {
    "notepad": {
        "win32": ["notepad.exe"],
        "darwin": ["open", "-a", "TextEdit"],
        "linux": ["gedit"],
    },
    "calculator": {
        "win32": ["calc.exe"],
        "darwin": ["open", "-a", "Calculator"],
        "linux": ["gnome-calculator"],
    },
    "chrome": {
        "win32": ["cmd", "/c", "start", "", "chrome"],
        "darwin": ["open", "-a", "Google Chrome"],
        "linux": ["google-chrome"],
    },
    "vs code": {
        "win32": ["code"],
        "darwin": ["open", "-a", "Visual Studio Code"],
        "linux": ["code"],
    },
    "terminal": {
        "win32": ["cmd.exe"],
        "darwin": ["open", "-a", "Terminal"],
        "linux": ["x-terminal-emulator"],
    },
}

JOKES: tuple[str, ...] = (
    "Why do programmers prefer dark mode? Because light attracts bugs.",
    "I told my computer I needed a break, and now it won't stop sending me KitKat ads.",
    "There are 10 types of people in the world: those who understand binary and those who don't.",
    "Why did the Python developer need glasses? Because they couldn't C sharp.",
)

EXIT_WORDS: frozenset[str] = frozenset({"exit", "quit", "bye", "goodbye", "stop", "shutdown"})
AUDIO_EXTENSIONS: frozenset[str] = frozenset({".mp3", ".wav", ".ogg", ".flac", ".m4a"})


def time_based_greeting(now: datetime | None = None) -> str:
    """Return an appropriate greeting based on the current hour."""
    current = now or datetime.now()
    hour = current.hour
    if 5 <= hour < 12:
        return "Good morning"
    if 12 <= hour < 17:
        return "Good afternoon"
    return "Good evening"


def _default_wiki_lookup(topic: str) -> str:
    """Fetch a two-sentence Wikipedia summary for the given topic."""
    import wikipedia

    return wikipedia.summary(topic, sentences=2, auto_suggest=True)


def _default_open_url(url: str) -> None:
    """Open a URL in the default web browser."""
    webbrowser.open(url)


def _default_launch_app(command: list[str]) -> None:
    """Launch a local application safely without invoking a shell."""
    subprocess.Popen(command)


def _platform_key() -> str:
    """Normalize sys.platform into win32, darwin, or linux."""
    if sys.platform.startswith("win"):
        return "win32"
    if sys.platform == "darwin":
        return "darwin"
    return "linux"


def _open_local_file(path: Path) -> None:
    """Open a local audio file with the OS default player."""
    platform = _platform_key()
    if platform == "win32":
        os.startfile(path)  # type: ignore[attr-defined]
    elif platform == "darwin":
        subprocess.Popen(["open", str(path)])
    else:
        subprocess.Popen(["xdg-open", str(path)])


def _handle_wikipedia(
    text: str,
    wiki_lookup: Callable[[str], str],
) -> CommandResult:
    """Search Wikipedia for the topic extracted from the command."""
    topic = text.replace("wikipedia", "").replace("search", "").strip()
    if not topic:
        return CommandResult("What topic would you like me to look up on Wikipedia?")

    try:
        summary = wiki_lookup(topic)
        return CommandResult(f"According to Wikipedia: {summary}")
    except Exception as exc:
        return CommandResult(f"I could not retrieve a Wikipedia summary for '{topic}': {exc}")


def _handle_open(
    text: str,
    open_url: Callable[[str], None],
    launch_app: Callable[[list[str]], None],
) -> CommandResult:
    """Open a known website or local desktop application."""
    for site_name, url in WEBSITE_URLS.items():
        if site_name in text:
            open_url(url)
            return CommandResult(f"Opening {site_name.capitalize()}.")

    platform = _platform_key()
    for app_name, platform_cmds in APP_COMMANDS.items():
        if app_name in text or (app_name == "vs code" and "vscode" in text):
            cmd = platform_cmds.get(platform)
            if not cmd:
                return CommandResult(f"{app_name} is not configured for this operating system.")
            try:
                launch_app(cmd)
                return CommandResult(f"Opening {app_name}.")
            except OSError as exc:
                return CommandResult(f"Unable to open {app_name}: {exc}")

    target = text.replace("open", "", 1).strip()
    if target:
        query_url = f"https://www.google.com/search?q={quote_plus(target)}"
        open_url(query_url)
        return CommandResult(f"Searching Google for {target}.")
    return CommandResult("Please tell me which website or application to open.")


def _handle_play_music(
    text: str,
    music_dir: Path | None,
    open_url: Callable[[str], None],
) -> CommandResult:
    """Play a local track from music_dir if present, otherwise search YouTube."""
    song_query = text.replace("play music", "").replace("play", "").strip()

    if music_dir is not None and music_dir.is_dir() and not song_query:
        tracks = [p for p in music_dir.iterdir() if p.suffix.lower() in AUDIO_EXTENSIONS]
        if tracks:
            chosen = random.choice(tracks)
            _open_local_file(chosen)
            return CommandResult(f"Playing {chosen.stem} from your music folder.")

    search_term = song_query or "chill lofi beats"
    open_url(f"https://www.youtube.com/results?search_query={quote_plus(search_term)}")
    return CommandResult(f"Searching YouTube for {search_term}.")


def _help_text() -> str:
    """Return a concise overview of supported CLI commands."""
    return (
        "You can ask me to: tell the time or date, search Wikipedia "
        "(e.g. 'wikipedia Alan Turing'), open websites ('open youtube', 'open google'), "
        "open apps ('open notepad', 'open calculator'), play music, tell a joke, or say 'exit'."
    )


def handle_command(
    query: str,
    *,
    now: datetime | None = None,
    music_dir: Path | None = None,
    wiki_lookup: Callable[[str], str] = _default_wiki_lookup,
    open_url: Callable[[str], None] = _default_open_url,
    launch_app: Callable[[list[str]], None] = _default_launch_app,
) -> CommandResult:
    """Parse a natural-language command and return JARVIS's response."""
    text = query.strip().lower()
    if not text:
        return CommandResult("")

    if any(word == text or f" {word} " in f" {text} " for word in EXIT_WORDS):
        return CommandResult("Goodbye! Powering down JARVIS.", should_exit=True)

    if "help" in text or "what can you do" in text:
        return CommandResult(_help_text())

    if "time" in text:
        current = now or datetime.now()
        return CommandResult(f"The current time is {current.strftime('%I:%M %p')}.")

    if "date" in text or "day is it" in text:
        current = now or datetime.now()
        return CommandResult(f"Today is {current.strftime('%A, %B %d, %Y')}.")

    if "open" in text:
        return _handle_open(text, open_url, launch_app)

    if "wikipedia" in text:
        return _handle_wikipedia(text, wiki_lookup)

    if text.startswith("search ") or "google " in text:
        term = text.replace("search", "", 1).replace("google", "", 1).strip()
        if not term:
            return CommandResult("What would you like me to search for?")
        open_url(f"https://www.google.com/search?q={quote_plus(term)}")
        return CommandResult(f"Searching Google for {term}.")

    if "play" in text:
        return _handle_play_music(text, music_dir, open_url)

    if "joke" in text:
        return CommandResult(random.choice(JOKES))

    if any(greet in text for greet in ("hello", "hi", "hey", "jarvis")):
        return CommandResult(f"{time_based_greeting(now)}! How can I assist you?")

    return CommandResult(
        "I am not sure how to do that yet. Say 'help' to see available commands."
    )
