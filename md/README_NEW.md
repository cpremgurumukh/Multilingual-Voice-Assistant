# Multi-Channel Voice Assistant

A comprehensive, multi-lingual, voice-based AI assistant that can be deployed across multiple channels (Web, Telegram, and Facebook Messenger) with advanced AI capabilities including tool use, reasoning, and memory.

## 🌟 Features

### Core Capabilities
- **Multi-lingual Support**: English, Hindi, Telugu, Tamil, and Spanish
- **Voice Interaction**: Full voice input/output support
- **Advanced NLU**: Intent recognition, entity extraction, and slot filling
- **Agentic AI**: Tool use, multi-step reasoning, and persistent memory
- **Multi-turn Conversations**: Context-aware dialogue management
- **Real-time Processing**: Fast response times with optimized pipelines

### Supported Channels
1. **Web Interface**: Modern React-based UI with voice support
2. **Telegram**: Full-featured bot with text and voice messages
3. **Facebook Messenger**: Webhook-based integration with audio support

### AI Features
- **Intent Recognition**: Automatically detects user intent from natural language
- **Entity Extraction**: Extracts dates, numbers, key-value pairs
- **Slot Filling**: Intelligent conversation flow for complex tasks
- **Tool Use**: Can execute various tools (calculator, memory, time, etc.)
- **Memory System**: Persistent memory for user preferences
- **Multi-step Reasoning**: Handles complex, multi-turn tasks

## 📋 Prerequisites

- Python 3.10 or higher
- [Ollama](https://ollama.ai/) installed and running
- FFmpeg installed and in PATH
- (Optional) whisper.cpp for faster transcription

### System Requirements
- CPU: 4+ cores recommended
- RAM: 8GB minimum, 16GB recommended
- Disk: 10GB free space for models

## 🚀 Quick Start

### 1. Clone and Setup

```bash
# Navigate to project directory
cd voice_assistant_telegram_coqui_whispercpp_with_static

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Install FFmpeg

**Windows:**
```powershell
# Using chocolatey
choco install ffmpeg

# Or download from https://ffmpeg.org/download.html
```

**Linux:**
```bash
sudo apt-get install ffmpeg
```

**Mac:**
```bash
brew install ffmpeg
```

### 3. Install and Start Ollama

```bash
# Download from https://ollama.ai/
# Then pull a model
ollama pull llama3
ollama serve
```

### 4. Configure Environment

Create a `.env` file in the project root:

```env
# LLM Configuration
OLLAMA_BASE=http://localhost:11434
OLLAMA_MODEL=llama3

# Telegram (optional)
TELEGRAM_ENABLED=True
TELEGRAM_BOT_TOKEN=your_bot_token_here

# Facebook Messenger (optional)
FB_ENABLED=False
FB_PAGE_ACCESS_TOKEN=
FB_VERIFY_TOKEN=my_verify_token

# Web Interface
WEB_ENABLED=True
WEB_PORT=8000
```

### 5. Run the Application

```bash
# Start the unified application
python app.py

# Or use uvicorn directly
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

The application will be available at:
- Web Interface: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

## 🎯 Channel-Specific Setup

### Web Interface

The web interface is enabled by default. Just navigate to http://localhost:8000 in your browser.

**Features:**
- Real-time chat with voice input/output
- Multi-language support
- Intent and tool visualization
- Modern, responsive design

### Telegram Bot

1. **Create a bot with BotFather:**
   - Open Telegram and search for @BotFather
   - Send `/newbot` and follow instructions
   - Copy the bot token

2. **Configure:**
   ```env
   TELEGRAM_ENABLED=True
   TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz
   ```

3. **Run:**
   ```bash
   python app.py
   ```

4. **Test:**
   - Search for your bot in Telegram
   - Send text or voice messages
   - Bot will reply with both text and voice

### Facebook Messenger

1. **Create a Facebook App:**
   - Go to https://developers.facebook.com/
   - Create a new app
   - Add Messenger product
   - Create a Facebook Page
   - Generate Page Access Token

2. **Configure Webhook:**
   ```env
   FB_ENABLED=True
   FB_PAGE_ACCESS_TOKEN=your_token_here
   FB_VERIFY_TOKEN=your_custom_verify_token
   FB_APP_SECRET=your_app_secret
   ```

3. **Setup Webhook:**
   - Deploy app to public server (use ngrok for testing)
   - In Facebook App settings, add webhook URL:
     `https://your-domain.com/webhook/facebook`
   - Subscribe to `messages` and `messaging_postbacks`

4. **Test:**
   - Message your Facebook Page
   - Bot will respond with text and audio

## 🏗️ Project Structure

```
voice_assistant/
├── app.py                      # Main FastAPI application
├── config/                     # Configuration management
│   ├── __init__.py
│   └── settings.py            # Pydantic settings
├── core/                       # Core AI components
│   ├── __init__.py
│   ├── nlu.py                 # Natural Language Understanding
│   ├── conversation.py        # Conversation management
│   └── agent.py               # Agentic AI system
├── services/                   # Service layer
│   ├── __init__.py
│   ├── stt.py                 # Speech-to-Text
│   └── tts.py                 # Text-to-Speech
├── channels/                   # Channel adapters
│   ├── __init__.py
│   ├── base.py                # Base adapter classes
│   ├── telegram_channel.py    # Telegram integration
│   ├── facebook_channel.py    # Facebook integration
│   └── web_channel.py         # Web interface
├── utils/                      # Utility functions
│   ├── __init__.py
│   └── audio.py               # Audio processing
├── static/web/                 # Web frontend
│   └── index.html             # React-based UI
├── tests/                      # Unit tests
├── tmp_files/                  # Temporary files
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## 🔧 Configuration

### Environment Variables

All configuration can be done via environment variables or a `.env` file:

```env
# Application
ENVIRONMENT=development
DEBUG=True
LOG_LEVEL=INFO

# Ollama LLM
OLLAMA_BASE=http://localhost:11434
OLLAMA_MODEL=llama3
OLLAMA_TEMPERATURE=0.7

# Whisper STT
FALLBACK_WHISPER_SIZE=small  # tiny, base, small, medium, large
WHISPER_DEVICE=cpu
WHISPER_CPP_BIN=            # Optional: path to whisper.cpp binary
WHISPER_CPP_MODEL=          # Optional: path to ggml model

# Coqui TTS
TTS_MODEL=tts_models/en/vctk/vits
TTS_MULTILINGUAL_MODEL=tts_models/multilingual/multi-dataset/xtts_v2

# Telegram
TELEGRAM_ENABLED=True
TELEGRAM_BOT_TOKEN=
TELEGRAM_USE_WEBHOOK=False

# Facebook
FB_ENABLED=False
FB_PAGE_ACCESS_TOKEN=
FB_VERIFY_TOKEN=
FB_APP_SECRET=

# Web
WEB_ENABLED=True
WEB_HOST=0.0.0.0
WEB_PORT=8000

# Storage
TEMP_DIR=./tmp_files
MEMORY_FILE=memory_store.json
CONVERSATION_FILE=conversations.json
```

## 📚 API Documentation

Once running, visit http://localhost:8000/docs for interactive API documentation.

### Key Endpoints

**Chat API:**
```bash
POST /api/chat
{
  "text": "What time is it?",
  "language": "en-US",
  "user_id": "optional_user_id"
}
```

**WebSocket Chat:**
```javascript
ws://localhost:8000/ws/chat
```

**Health Check:**
```bash
GET /health
```

**System Status:**
```bash
GET /api/status
```

## 🎨 Features Demo

### 1. Basic Conversation
```
User: "Hello!"
Assistant: "Hello! How can I help you today?"
```

### 2. Memory & Recall
```
User: "Remember my favorite color is blue"
Assistant: "I'll remember that your favorite color is blue."

User: "What's my favorite color?"
Assistant: "Your favorite color is blue."
```

### 3. Time & Date
```
User: "What time is it?"
Assistant: "The current time is 14:30:45"
```

### 4. Calculations
```
User: "What's 25 times 4?"
Assistant: "25 * 4 = 100"
```

### 5. Multi-lingual
```
User (Hindi): "समय क्या है?"
Assistant: "वर्तमान समय 14:30 है"
```

## 🧪 Testing

### Manual Testing

1. **Web Interface:**
   - Open http://localhost:8000
   - Select language
   - Try text and voice input
   - Verify responses

2. **Telegram:**
   - Send text message
   - Send voice message
   - Try different languages in caption

3. **API Testing:**
   ```bash
   curl -X POST http://localhost:8000/api/chat \
     -H "Content-Type: application/json" \
     -d '{"text": "Hello", "language": "en-US"}'
   ```

### Unit Tests

```bash
# Run tests
pytest tests/

# With coverage
pytest --cov=. tests/
```

## 🚀 Deployment

### Docker Deployment (Recommended)

```bash
# Build image
docker build -t voice-assistant .

# Run container
docker run -p 8000:8000 \
  -e TELEGRAM_BOT_TOKEN=your_token \
  -e OLLAMA_BASE=http://host.docker.internal:11434 \
  voice-assistant
```

### Production Deployment

1. **Use production ASGI server:**
   ```bash
   gunicorn app:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
   ```

2. **Setup reverse proxy (nginx):**
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       location / {
           proxy_pass http://localhost:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
       
       location /ws/ {
           proxy_pass http://localhost:8000;
           proxy_http_version 1.1;
           proxy_set_header Upgrade $http_upgrade;
           proxy_set_header Connection "upgrade";
       }
   }
   ```

3. **Setup SSL with Let's Encrypt:**
   ```bash
   certbot --nginx -d your-domain.com
   ```

## 🛠️ Troubleshooting

### Common Issues

1. **Ollama not connecting:**
   - Ensure Ollama is running: `ollama serve`
   - Check OLLAMA_BASE URL is correct

2. **Audio issues:**
   - Verify FFmpeg is installed: `ffmpeg -version`
   - Check audio file permissions

3. **Import errors:**
   - Ensure virtual environment is activated
   - Reinstall dependencies: `pip install -r requirements.txt`

4. **Telegram bot not responding:**
   - Verify bot token is correct
   - Check bot is started: `python app.py`
   - Review logs for errors

### Logs

Application logs are printed to console. Set log level:
```env
LOG_LEVEL=DEBUG  # DEBUG, INFO, WARNING, ERROR
```

## 📊 Performance Optimization

1. **Use whisper.cpp** for faster transcription:
   ```bash
   # Build whisper.cpp
   git clone https://github.com/ggerganov/whisper.cpp
   cd whisper.cpp
   make
   
   # Download model
   ./models/download-ggml-model.sh base
   
   # Configure
   export WHISPER_CPP_BIN=/path/to/whisper.cpp/main
   export WHISPER_CPP_MODEL=/path/to/models/ggml-base.bin
   ```

2. **Use GPU** for faster inference:
   ```env
   WHISPER_DEVICE=cuda
   ```

3. **Optimize TTS models:**
   - Use lighter models for faster synthesis
   - Cache commonly used phrases

## 🔒 Security

- **API Keys:** Store in environment variables, never commit
- **HTTPS:** Use SSL in production
- **Input Validation:** All inputs are validated
- **Rate Limiting:** Implement rate limiting for public deployments
- **Webhook Security:** Verify signatures for Facebook webhooks

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📝 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- [Ollama](https://ollama.ai/) for LLM infrastructure
- [Coqui TTS](https://github.com/coqui-ai/TTS) for text-to-speech
- [Whisper](https://github.com/openai/whisper) for speech recognition
- [FastAPI](https://fastapi.tiangolo.com/) for the web framework

## 📧 Support

For issues and questions:
- Open an issue on GitHub
- Check documentation at `/docs` endpoint
- Review logs for error messages

---

Built with ❤️ for multi-channel voice AI experiences
