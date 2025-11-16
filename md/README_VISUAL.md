# 🎙️ Multi-Channel Voice Assistant

> **A production-grade, multi-lingual AI assistant supporting Web, Telegram, and Facebook Messenger**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109.0-green.svg)](https://fastapi.tiangolo.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## 🌟 Features at a Glance

| Feature | Description |
|---------|-------------|
| 🌍 **Multi-Lingual** | English, Hindi, Telugu, Tamil, Spanish |
| 🎤 **Voice-Enabled** | Speech input & output in all languages |
| 🤖 **Agentic AI** | Tool use, reasoning, and memory |
| 📱 **Multi-Channel** | Web, Telegram, Facebook Messenger |
| 🧠 **Smart NLU** | Intent recognition & entity extraction |
| 💬 **Conversations** | Multi-turn dialogues with context |
| 🔧 **Tools** | Time, calculator, memory, search |
| 🐳 **Docker Ready** | One-command deployment |

---

## ⚡ Quick Start

### Prerequisites
```bash
# Install Ollama (AI engine)
https://ollama.ai/

# Start Ollama
ollama serve
ollama pull llama3

# Install FFmpeg
# Windows: choco install ffmpeg
# Linux: sudo apt-get install ffmpeg
# Mac: brew install ffmpeg
```

### Run in 3 Commands
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run application
python app.py

# 3. Open browser
# http://localhost:8000
```

**That's it!** 🎉

---

## 📱 Supported Channels

<table>
<tr>
<td width="33%" align="center">

### 🌐 Web

<img src="https://img.shields.io/badge/React-18-blue" />

✅ Modern UI  
✅ Real-time chat  
✅ Voice I/O  
✅ Multi-language  

**Access**: `http://localhost:8000`

</td>
<td width="33%" align="center">

### 📱 Telegram

<img src="https://img.shields.io/badge/Telegram-Bot-blue" />

✅ Text messages  
✅ Voice messages  
✅ Auto-transcribe  
✅ Voice replies  

**Setup**: 2 minutes

</td>
<td width="33%" align="center">

### 💬 Facebook

<img src="https://img.shields.io/badge/Facebook-Messenger-blue" />

✅ Message handling  
✅ Audio support  
✅ Webhooks  
✅ Verified  

**Setup**: 5 minutes

</td>
</tr>
</table>

---

## 🌍 Supported Languages

| Language | Code | Script | Voice |
|----------|------|--------|-------|
| 🇺🇸 English | en-US | Latin | ✅ |
| 🇮🇳 Hindi | hi-IN | देवनागरी | ✅ |
| 🇮🇳 Telugu | te-IN | తెలుగు | ✅ |
| 🇮🇳 Tamil | ta-IN | தமிழ் | ✅ |
| 🇪🇸 Spanish | es-ES | Latin | ✅ |

---

## 🧠 AI Capabilities

### Intent Recognition (15+ intents)
- Greeting, farewell, help
- Time/date queries
- Calculations
- Memory operations
- Weather, search, translate
- Appointments, reminders
- And more...

### Tools (6+ built-in)
```python
get_time()           # Current date/time
calculate(expr)      # Math operations
remember(key, val)   # Store info
recall(key)          # Retrieve info
search_memory(q)     # Search storage
get_date()          # Current date
```

### Advanced Features
- 🧩 Entity extraction (dates, numbers, key-values)
- 💭 Multi-turn conversations
- 🎯 Slot filling with prompts
- 🔄 Context awareness
- 💾 Persistent memory
- 🤔 Multi-step reasoning

---

## 🏗️ Architecture

```
┌─────────────────────────────────────┐
│   User Interfaces (3 channels)      │
│  Web | Telegram | Facebook          │
└──────────────┬──────────────────────┘
               ↓
┌──────────────────────────────────────┐
│      Channel Abstraction Layer       │
└──────────────┬───────────────────────┘
               ↓
┌──────────────────────────────────────┐
│        Message Processor             │
│  ┌────────────┬───────────────┐     │
│  │ NLU Engine │ Conversation  │     │
│  │            │   Manager     │     │
│  └────────────┴───────────────┘     │
└──────────────┬───────────────────────┘
               ↓
┌──────────────────────────────────────┐
│         Agentic AI (Ollama)          │
│  ┌──────────┬──────────┬──────────┐ │
│  │   LLM    │  Tools   │  Memory  │ │
│  └──────────┴──────────┴──────────┘ │
└──────────────┬───────────────────────┘
               ↓
┌──────────────┴───────────────────────┐
│  Services: STT (Whisper) | TTS (Coqui) │
└──────────────────────────────────────┘
```

---

## 📖 Documentation

| Document | Description |
|----------|-------------|
| [START_HERE.md](START_HERE.md) | 👈 **Start reading here** |
| [QUICKSTART.md](QUICKSTART.md) | 5-minute setup guide |
| [README_NEW.md](README_NEW.md) | Complete documentation |
| [ARCHITECTURE.md](ARCHITECTURE.md) | System architecture |
| [DEPLOYMENT.md](DEPLOYMENT.md) | Production deployment |
| [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) | Feature summary |

---

## 🚀 Deployment Options

### 🐳 Docker (Recommended)
```bash
docker-compose up --build
```

### ☁️ Cloud Platforms
- AWS EC2
- Google Cloud Platform
- DigitalOcean
- Heroku

See [DEPLOYMENT.md](DEPLOYMENT.md) for details.

---

## 🧪 Testing

### Web Interface
```
1. Open http://localhost:8000
2. Select language
3. Type or speak: "Hello!"
4. Bot responds with text + voice
```

### Memory Test
```
You: "Remember my favorite color is blue"
Bot: "I'll remember that"

You: "What's my favorite color?"
Bot: "Your favorite color is blue"
```

### Tool Test
```
You: "What time is it?"
Bot: [Uses get_time] "14:30:45"

You: "Calculate 25 * 4"
Bot: [Uses calculate] "100"
```

---

## 📊 Project Stats

- **Files Created**: 25+
- **Lines of Code**: 5,000+
- **Languages**: 5
- **Channels**: 3
- **Intents**: 15+
- **Tools**: 6+
- **Docs**: 6 comprehensive guides

---

## 🛠️ Tech Stack

**Backend**
- FastAPI (REST + WebSocket)
- Python 3.10+
- Uvicorn (ASGI)

**AI/ML**
- Ollama (LLM)
- Whisper (STT)
- Coqui TTS
- Custom NLU

**Frontend**
- React 18
- JavaScript
- HTML5/CSS3

**Infrastructure**
- Docker
- Nginx
- Let's Encrypt

---

## 🎯 Use Cases

- ✅ Multi-lingual customer support
- ✅ Voice-enabled chatbots
- ✅ Personal AI assistants
- ✅ Educational tools
- ✅ Accessibility features
- ✅ Smart home integration
- ✅ Business automation

---

## 🤝 Contributing

Contributions welcome! This project demonstrates:
- Clean architecture
- Best practices
- Comprehensive documentation
- Production-ready code

---

## 📜 License

This project is licensed under the MIT License.

---

## 🙏 Acknowledgments

- [Ollama](https://ollama.ai/) - LLM infrastructure
- [Coqui TTS](https://github.com/coqui-ai/TTS) - Text-to-Speech
- [Whisper](https://github.com/openai/whisper) - Speech recognition
- [FastAPI](https://fastapi.tiangolo.com/) - Web framework

---

## 📞 Support

- 📖 [Documentation](README_NEW.md)
- 🐛 [Issue Tracker](https://github.com/your-repo/issues)
- 💬 [Discussions](https://github.com/your-repo/discussions)

---

<div align="center">

### ⭐ Star this project if you find it useful!

**Built with ❤️ for multi-channel voice AI experiences**

[Get Started](START_HERE.md) | [Documentation](README_NEW.md) | [Deploy](DEPLOYMENT.md)

</div>
