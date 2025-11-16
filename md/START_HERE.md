# START HERE - Multi-Channel Voice Assistant

**Quick reference for getting started with the voice assistant**

## What is This?

A production-grade, multi-lingual voice assistant that works on:
- 🌐 **Web** (browser-based chat)
- 📱 **Telegram** (messaging app)
- 💬 **Facebook Messenger**

Supports **5 languages**: English, Hindi, Telugu, Tamil, Spanish

## Fastest Way to Run

### Prerequisites (One-Time Setup)

1. **Install Ollama** (AI brain)
   - Download: https://ollama.ai/
   - Run: `ollama serve`
   - Pull model: `ollama pull llama3`

2. **Install FFmpeg** (audio processing)
   - Windows: `choco install ffmpeg`
   - Linux: `sudo apt-get install ffmpeg`
   - Mac: `brew install ffmpeg`

3. **Install Python packages**
   ```bash
   pip install -r requirements.txt
   ```

### Run It!

```bash
# Option 1: Use the run script
python run.py --mode web

# Option 2: Run directly
python app.py
```

Then open: **http://localhost:8000**

## Try It Out

### Test Web Interface
1. Open http://localhost:8000
2. Select language
3. Type: "Hello!"
4. Or click 🎤 and speak
5. Bot responds with text + voice

### Test Memory
```
You: "Remember my favorite color is blue"
Bot: "I'll remember that"

You: "What's my favorite color?"
Bot: "Your favorite color is blue"
```

### Test Tools
```
You: "What time is it?"
Bot: [uses get_time tool] "Current time is 14:30:45"

You: "What's 25 times 4?"
Bot: [uses calculate tool] "25 * 4 = 100"
```

## Add Telegram Bot (Optional)

1. **Create bot**: Message @BotFather on Telegram
2. **Get token**: Copy the token BotFather gives you
3. **Configure**: Create `.env` file:
   ```
   TELEGRAM_BOT_TOKEN=your_token_here
   ```
4. **Run**: `python app.py`
5. **Test**: Message your bot on Telegram

## File Structure

```
Important files:
├── app.py                 # Main application - RUN THIS
├── run.py                 # Helper script with options
├── requirements.txt       # Python dependencies
│
├── core/                  # AI brain
│   ├── nlu.py            # Understands what you say
│   ├── conversation.py   # Remembers context
│   └── agent.py          # Executes actions
│
├── channels/              # Communication channels
│   ├── web_channel.py    # Web interface
│   ├── telegram_channel.py  # Telegram bot
│   └── facebook_channel.py  # Facebook Messenger
│
├── services/
│   ├── stt.py            # Speech to text
│   └── tts.py            # Text to speech
│
└── static/web/
    └── index.html        # Web UI (React)
```

## Quick Commands

```bash
# Check if everything works
curl http://localhost:8000/health

# View available endpoints
curl http://localhost:8000/api/status

# Test API
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"text":"Hello", "language":"en-US"}'

# Run with specific mode
python run.py --mode web      # Web only
python run.py --mode telegram # Telegram only
python run.py --mode all      # All channels

# Run with Docker
docker-compose up
```

## Troubleshooting

**"Ollama not running"**
```bash
# In a separate terminal:
ollama serve
```

**"FFmpeg not found"**
```bash
# Check if installed:
ffmpeg -version

# If not, install it (see Prerequisites)
```

**"Port 8000 in use"**
```bash
# Use different port:
uvicorn app:app --port 8001
```

**Import errors**
```bash
# Reinstall dependencies:
pip install -r requirements.txt --force-reinstall
```

## What Can It Do?

✅ Understand 5 languages
✅ Voice input/output
✅ Remember information
✅ Answer questions
✅ Tell the time
✅ Do calculations
✅ Multi-turn conversations
✅ Work on 3 platforms

## More Information

- 📘 [Full README](README_NEW.md) - Complete documentation
- 🏗️ [Architecture](ARCHITECTURE.md) - How it works
- 🚀 [Deployment](DEPLOYMENT.md) - Production setup
- ⚡ [Quick Start](QUICKSTART.md) - Detailed setup
- 📊 [Project Summary](PROJECT_SUMMARY.md) - All features

## API Documentation

Once running, visit: **http://localhost:8000/docs**

## Support

Having issues? Check:
1. Health endpoint: http://localhost:8000/health
2. Logs in terminal
3. Full documentation in README_NEW.md

---

**Quick Test**: Run `python app.py` and open http://localhost:8000

**That's it!** You're ready to use your multi-channel voice assistant! 🎉
