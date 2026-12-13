"""Unit tests for both Personal AI Voice Assistant modules."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
import sys
import unittest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from jarvis_cli.commands import handle_command, time_based_greeting
from multilingual_web.ai_engine import SUPPORTED_LANGUAGES, GeminiAssistant


class TestJarvisCommands(unittest.TestCase):
    """Tests for Module 1 (JARVIS CLI Voice Assistant) command routing."""

    def test_time_based_greeting(self) -> None:
        self.assertEqual(time_based_greeting(datetime(2026, 1, 1, 9, 0)), "Good morning")
        self.assertEqual(time_based_greeting(datetime(2026, 1, 1, 14, 0)), "Good afternoon")
        self.assertEqual(time_based_greeting(datetime(2026, 1, 1, 20, 0)), "Good evening")

    def test_time_and_date_commands(self) -> None:
        fixed = datetime(2026, 5, 10, 15, 30)
        time_res = handle_command("what time is it", now=fixed)
        self.assertIn("03:30 PM", time_res.response)
        self.assertFalse(time_res.should_exit)

        date_res = handle_command("tell me today's date", now=fixed)
        self.assertIn("Sunday, May 10, 2026", date_res.response)

    def test_exit_command(self) -> None:
        res = handle_command("exit")
        self.assertTrue(res.should_exit)
        self.assertIn("Goodbye", res.response)

    def test_wikipedia_lookup_uses_injected_handler(self) -> None:
        res = handle_command(
            "wikipedia Python programming",
            wiki_lookup=lambda topic: f"Summary for {topic}.",
        )
        self.assertIn("According to Wikipedia: Summary for python programming.", res.response)

    def test_open_website_and_app(self) -> None:
        opened_urls: list[str] = []
        launched_cmds: list[list[str]] = []

        site_res = handle_command("open youtube", open_url=opened_urls.append)
        self.assertEqual(opened_urls, ["https://www.youtube.com"])
        self.assertIn("Youtube", site_res.response)

        wiki_site_res = handle_command("open wikipedia", open_url=opened_urls.append)
        self.assertEqual(opened_urls[-1], "https://www.wikipedia.org")
        self.assertIn("Wikipedia", wiki_site_res.response)

        app_res = handle_command("open notepad", launch_app=launched_cmds.append)
        self.assertEqual(len(launched_cmds), 1)
        self.assertIn("notepad", app_res.response)

    def test_play_music_falls_back_to_youtube_search(self) -> None:
        opened_urls: list[str] = []
        res = handle_command("play ambient space music", open_url=opened_urls.append)
        self.assertEqual(len(opened_urls), 1)
        self.assertIn("youtube.com/results?search_query=ambient+space+music", opened_urls[0])
        self.assertIn("ambient space music", res.response)


class TestMultilingualAssistant(unittest.TestCase):
    """Tests for Module 2 (Multilingual AI Assistant) engine."""

    def test_supported_languages_have_codes(self) -> None:
        self.assertIn("English", SUPPORTED_LANGUAGES)
        self.assertIn("Hindi", SUPPORTED_LANGUAGES)
        self.assertEqual(SUPPORTED_LANGUAGES["Hindi"].tts_code, "hi")

    def test_demo_mode_text_reply(self) -> None:
        assistant = GeminiAssistant(api_key="")
        self.assertFalse(assistant.is_live)

        reply = assistant.ask_text("Explain neural networks", language="English")
        self.assertTrue(reply.is_demo)
        self.assertIn("Demo Mode", reply.text)
        self.assertIn("Explain neural networks", reply.text)

    def test_demo_mode_empty_prompt(self) -> None:
        assistant = GeminiAssistant(api_key="")
        reply = assistant.ask_text("   ")
        self.assertTrue(reply.is_demo)
        self.assertIn("Please enter or say a question", reply.text)

    def test_demo_mode_audio_reply(self) -> None:
        assistant = GeminiAssistant(api_key="")
        reply = assistant.ask_audio(b"fake-wav", language="Spanish", transcript_hint="Hola")
        self.assertTrue(reply.is_demo)
        self.assertIn("Hola", reply.text)


if __name__ == "__main__":
    unittest.main()
