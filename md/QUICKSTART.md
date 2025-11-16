# Quick Start Guide

Get your Multi-Channel Voice Assistant up and running in minutes!

## Prerequisites Check

Before starting, ensure you have:
- ✅ Python 3.10 or higher
- ✅ FFmpeg installed
- ✅ Ollama installed and running
- ✅ 8GB+ RAM available
- ✅ 10GB+ disk space

## 5-Minute Setup

### Step 1: Install Ollama (2 min)

**Windows:**
```powershell
# Download from https://ollama.ai/download/windows
# Run installer
# Open command prompt and run:
ollama serve
```

**Linux/Mac:**
```bash
curl https://ollama.ai/install.sh | sh
ollama serve
```

**Pull Model:**
```bash
ollama pull llama3
```

### Step 2: Install FFmpeg (1 min)

**Windows (PowerShell as Admin):**
```powershell
choco install ffmpeg
```

**Linux:**
```bash
sudo apt-get install ffmpeg
```

**Mac:**
```bash
brew install ffmpeg
```

### Step 3: Setup Project (2 min)

```bash
# Navigate to project directory
cd voice_assistant_telegram_coqui_whispercpp_with_static

# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies (may take a few minutes)
pip install -r requirements.txt
```

## Quick Launch Options

### Option 1: Web Interface Only (Fastest)

```bash
python run.py --mode web
```

Then open: http://localhost:8000

### Option 2: All Channels

```bash
# First, configure Telegram token (optional)
# Create .env file:
echo TELEGRAM_BOT_TOKEN=your_token_here > .env

# Run
python run.py --mode all
```

### Option 3: Direct Run

```bash
python app.py
```

## First Test

### Test Web Interface

1. Open http://localhost:8000
2. You should see a modern chat interface
3. Select language (English, Hindi, Telugu, Tamil, or Spanish)
4. Type or speak: "Hello!"
5. Bot should respond with text and voice

### Test Memory

1. Say: "Remember my favorite color is blue"
2. Bot confirms
3. Say: "What's my favorite color?"
4. Bot recalls: "Your favorite color is blue"

### Test Tools

1. Say: "What time is it?"
2. Bot uses the `get_time` tool
3. Returns current time

1. Say: "What's 25 times 4?"
2. Bot uses the `calculate` tool
3. Returns: "100"

## Configure Telegram Bot

### Create Bot (2 min)

1. Open Telegram
2. Search for @BotFather
3. Send: `/newbot`
4. Follow instructions
5. Copy the bot token

### Add Token

Create or edit `.env`:
```env
TELEGRAM_ENABLED=True
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrs
```

### Start Bot

```bash
python app.py
```

### Test

1. Find your bot on Telegram
2. Send: "Hello"
3. Bot responds with text + voice
4. Send voice message
5. Bot transcribes and responds

## Common Issues

### "Ollama not running"

```bash
# Start Ollama in a separate terminal
ollama serve
```

### "FFmpeg not found"

```bash
# Verify installation
ffmpeg -version

# If not installed, install it (see Step 2)
```

### "Import error: TTS"

```bash
# Reinstall requirements
pip install -r requirements.txt --force-reinstall
```

### "Port 8000 already in use"

```bash
# Use different port
uvicorn app:app --port 8001
```

## Next Steps

### Add More Languages

Supported out of the box:
- 🇺🇸 English (en-US)
- 🇮🇳 Hindi (hi-IN)
- 🇮🇳 Telugu (te-IN)
- 🇮🇳 Tamil (ta-IN)
- 🇪🇸 Spanish (es-ES)

Just select in the web interface!

### Configure Facebook Messenger

See [DEPLOYMENT.md](DEPLOYMENT.md#facebook-messenger) for detailed setup.

### Deploy to Production

See [DEPLOYMENT.md](DEPLOYMENT.md) for full deployment guide.

### Customize

- Edit `static/web/index.html` for UI changes
- Add custom tools in `core/agent.py`
- Add custom intents in `core/nlu.py`
- Modify conversation flow in `core/conversation.py`

## Verification Checklist

Run these checks to ensure everything works:

```bash
# Check Python version
python --version  # Should be 3.10+

# Check FFmpeg
ffmpeg -version

# Check Ollama
curl http://localhost:11434/api/version

# Check application health
curl http://localhost:8000/health

# Check API status
curl http://localhost:8000/api/status
```

All should return success!

## Getting Help

- 📚 [Full Documentation](README_NEW.md)
- 🏗️ [Architecture Guide](ARCHITECTURE.md)
- 🚀 [Deployment Guide](DEPLOYMENT.md)
- 🔧 API Docs: http://localhost:8000/docs

## What's Next?

You now have a fully functional multi-channel voice assistant! Here's what you can do:

1. **Try all features**: Memory, tools, multi-language
2. **Add Telegram**: Follow the Telegram setup above
3. **Deploy**: Use Docker or cloud deployment
4. **Customize**: Add your own intents, tools, and logic
5. **Scale**: Deploy to production environment

Enjoy your voice assistant! 🎉
