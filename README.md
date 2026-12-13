# Personal AI Voice Assistant System (Python Mega Project)

An easy-to-understand, modular Python project inspired by **JARVIS** from *Iron Man*. It demonstrates two independent approaches to building AI-powered voice assistants:

1. **JARVIS CLI Voice Assistant (`jarvis_cli/`)** — A command-line voice assistant that listens to spoken commands (with a `--text` fallback mode) and performs tasks such as telling time/date, searching Wikipedia, opening websites and apps, and playing music.
2. **Multilingual AI Assistant (`multilingual_web/`)** — A web-based assistant built with **Streamlit** and **Google Gemini AI** that accepts voice or text queries in multiple languages and responds with both AI-generated text and spoken audio (`gTTS`).

---

## Project Structure

```text
personal-ai-voice-assistant/
├── jarvis_cli/                 # Module 1: JARVIS CLI Voice Assistant
│   ├── __init__.py
│   ├── speech.py               # Text-to-Speech (pyttsx3) & Speech-to-Text
│   ├── commands.py             # Intent matching & task execution
│   └── assistant.py            # Main assistant loop
├── multilingual_web/           # Module 2: Multilingual Gemini + Streamlit Web App
│   ├── __init__.py
│   ├── ai_engine.py            # Google Gemini client & multilingual prompting
│   ├── voice_io.py             # Audio transcription & gTTS audio synthesis
│   └── app.py                  # Streamlit web frontend
├── tests/
│   └── test_assistant.py       # Unit tests (unittest, no API key/mic needed)
├── run_jarvis.py               # Entry point for Module 1 (CLI)
├── requirements.txt            # Python dependencies
├── .env.example                # Example environment variables
└── README.md
```

---

## Setup Instructions

### 1. Create and activate a virtual environment

```bash
python -m venv .venv
```

- **Windows (PowerShell):**
  ```powershell
  .venv\Scripts\Activate.ps1
  ```
- **macOS / Linux:**
  ```bash
  source .venv/bin/activate
  ```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

> **Windows Microphone Note:** `SpeechRecognition` requires `PyAudio` for live microphone input in the CLI module. If `pip install pyaudio` fails on Windows, you can still run the CLI in text mode (`python run_jarvis.py --text`) or use the Streamlit web app's built-in browser microphone (`st.audio_input`).

### 3. Configure your Gemini API key (for Module 2)

Copy `.env.example` to `.env` and add your key from [Google AI Studio](https://aistudio.google.com/):

```bash
copy .env.example .env   # Windows
# or: cp .env.example .env
```

Edit `.env`:

```env
GEMINI_API_KEY=your_actual_api_key_here
```

*(If no API key is provided, the web app automatically starts in **Demo Mode** so you can still explore the UI and voice playback.)*

---

## Running the Project

### Module 1: JARVIS CLI Voice Assistant

- **Voice Mode** (uses microphone + speakers):
  ```bash
  python run_jarvis.py
  ```
- **Text Mode** (type commands in terminal — great for testing without a mic):
  ```bash
  python run_jarvis.py --text
  ```

**Example commands:**
- `"what time is it"` / `"what is today's date"`
- `"wikipedia artificial intelligence"`
- `"open youtube"` / `"open google"`
- `"open notepad"` / `"open calculator"`
- `"play music"` or `"play lo-fi beats"`
- `"tell me a joke"`
- `"help"` / `"exit"`

### Module 2: Multilingual AI Assistant (Website)

Launch the Streamlit web app:

```bash
streamlit run multilingual_web/app.py
```

Then open the local URL printed in the terminal (usually `http://localhost:8501`).

---

## Running Tests

```bash
python -m unittest discover -s tests -v
```
