# Voice Assistant (Telegram) - Coqui TTS + whisper.cpp (or fallback)

## Summary
This project implements a multilingual, voice-capable assistant deployed on Telegram using:
- Local Ollama (LLM) as the generative brain.
- FastAPI backend (`main.py`) that implements agentic tool calls (`get_time`, `remember`, `recall`).
- Telegram bot (`telegram_bot_coqui_whispercpp.py`) that accepts text and voice, transcribes voice using **whisper.cpp** (preferred) or **faster-whisper** fallback, and returns text + voice replies using **Coqui TTS** (fully offline).
- Frontend `index.html` (optional) for local browser demo using SpeechRecognition & SpeechSynthesis.

Languages supported:
- English (en-US)
- Hindi (hi-IN)

## Requirements & Setup
- Ollama installed and running: `ollama serve`
- `ffmpeg` installed and available in PATH
- (Preferred) whisper.cpp compiled binary and ggml model:
  - Set environment variables: `WHISPER_CPP_BIN` (path to whisper.cpp binary) and `WHISPER_CPP_MODEL` (path to ggml model like `ggml-base.en.bin` or multilingual model)
  - Example usage: export WHISPER_CPP_BIN="/path/to/whisper.cpp/main" ; export WHISPER_CPP_MODEL="/path/to/models/ggml-small.bin"
- Python 3.10+ and virtualenv

## Install Python deps
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**Notes:**
- If you don't have whisper.cpp set up, the bot will use `faster-whisper` as a fallback (still local).
- Coqui TTS model default is `tts_models/en/vctk/vits`. For Hindi/multilingual voices, set `TTS_MODEL` environment variable to a suitable model you have downloaded, e.g., `tts_models/multilingual/multi-dataset/your_tts` if available.

## Run backend
```bash
uvicorn main:app --reload --port 8000
```

## Run Telegram bot
Set your bot token and optional env vars, then run:
```bash
export TELEGRAM_BOT_TOKEN="123456:ABC-DEF..."
# optional:
# export WHISPER_CPP_BIN="/home/user/whisper.cpp/main"
# export WHISPER_CPP_MODEL="/home/user/models/ggml-small.bin"
# export TTS_MODEL="tts_models/multilingual/multi-dataset/your_tts"

python telegram_bot_coqui_whispercpp.py
```

## Demo
- Send text or voice notes to your bot on Telegram. It will reply with text and an offline-generated voice note using Coqui TTS.

## Files
- `main.py` - FastAPI backend
- `telegram_bot_coqui_whispercpp.py` - Telegram bot
- `index.html` - optional browser demo
- `requirements.txt` - Python dependencies
- `README.md` - this file

## Troubleshooting
- If Coqui TTS installation is heavy, ensure you have sufficient disk space. Choose lighter TTS models if necessary.
- If whisper.cpp binary isn't working, check paths and that the binary is executable. The bot falls back to faster-whisper automatically.
