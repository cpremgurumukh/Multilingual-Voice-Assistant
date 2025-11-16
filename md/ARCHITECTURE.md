# Architecture Documentation

## System Architecture

### High-Level Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     User Interfaces                          │
├─────────────┬──────────────┬────────────────────────────────┤
│  Web UI     │  Telegram    │  Facebook Messenger            │
│  (React)    │    Bot       │     Webhook                    │
└─────┬───────┴──────┬───────┴────────┬───────────────────────┘
      │              │                 │
      ▼              ▼                 ▼
┌─────────────────────────────────────────────────────────────┐
│              Channel Abstraction Layer                       │
│  ┌──────────┐  ┌──────────┐  ┌──────────────────┐          │
│  │   Web    │  │ Telegram │  │    Facebook      │          │
│  │ Adapter  │  │ Adapter  │  │    Adapter       │          │
│  └────┬─────┘  └────┬─────┘  └────┬─────────────┘          │
└───────┼─────────────┼──────────────┼────────────────────────┘
        │             │              │
        └─────────────┼──────────────┘
                      ▼
        ┌─────────────────────────────┐
        │  Message Processor (Base)    │
        └──────────┬──────────────────┘
                   │
        ┌──────────┴──────────┐
        ▼                     ▼
┌──────────────┐    ┌──────────────────┐
│  NLU Engine  │    │  Conversation    │
│              │    │    Manager       │
│ - Intent     │    │ - State          │
│ - Entities   │    │ - Context        │
│ - Language   │    │ - History        │
└──────┬───────┘    └────┬─────────────┘
       │                 │
       └────────┬────────┘
                ▼
       ┌─────────────────┐
       │  Agentic AI      │
       │                  │
       │ - LLM (Ollama)   │
       │ - Tool Registry  │
       │ - Memory Store   │
       │ - Reasoning      │
       └─────┬────────────┘
             │
    ┌────────┴────────┐
    ▼                 ▼
┌─────────┐      ┌─────────┐
│   STT   │      │   TTS   │
│ Service │      │ Service │
│         │      │         │
│ Whisper │      │  Coqui  │
└─────────┘      └─────────┘
```

## Component Architecture

### 1. Core Components (`core/`)

#### NLU Engine (`core/nlu.py`)
- **Purpose**: Natural Language Understanding
- **Responsibilities**:
  - Language detection (5 languages supported)
  - Intent recognition using pattern matching
  - Entity extraction (dates, numbers, key-value pairs)
  - Slot population
- **Key Classes**:
  - `NLUEngine`: Main processing engine
  - `Intent`: Enum of supported intents
  - `Entity`: Extracted entity structure
  - `NLUResult`: Processing result container

#### Conversation Manager (`core/conversation.py`)
- **Purpose**: Conversation state and context management
- **Responsibilities**:
  - Multi-turn dialogue tracking
  - Conversation state management
  - Slot filling coordination
  - Message history
  - User session management
- **Key Classes**:
  - `ConversationManager`: Main manager class
  - `ConversationContext`: Context storage
  - `Message`: Message structure
  - `ConversationState`: State enum

#### Agentic AI (`core/agent.py`)
- **Purpose**: Advanced AI with tool use and reasoning
- **Responsibilities**:
  - LLM integration (Ollama)
  - Tool execution
  - Multi-step reasoning
  - Memory management
  - Response generation
- **Key Classes**:
  - `AgenticAI`: Main AI agent
  - `ToolRegistry`: Tool management
  - `MemoryStore`: Persistent memory
  - `Tool`: Tool definition

### 2. Services Layer (`services/`)

#### STT Service (`services/stt.py`)
- **Purpose**: Speech-to-Text conversion
- **Technologies**:
  - Primary: whisper.cpp (if available)
  - Fallback: faster-whisper
- **Features**:
  - Multi-language support
  - Automatic fallback
  - GPU acceleration support

#### TTS Service (`services/tts.py`)
- **Purpose**: Text-to-Speech synthesis
- **Technologies**:
  - Coqui TTS
  - Multiple voice models
- **Features**:
  - Multi-language synthesis
  - Model caching
  - Format conversion (WAV, OGG, MP3)

### 3. Channel Adapters (`channels/`)

#### Base Adapter (`channels/base.py`)
- **Purpose**: Common interface for all channels
- **Key Abstractions**:
  - `ChannelAdapter`: Base class
  - `IncomingMessage`: Standardized input
  - `OutgoingMessage`: Standardized output
  - `BaseMessageProcessor`: Common AI logic

#### Telegram Adapter (`channels/telegram_channel.py`)
- **Mode**: Polling (default) or Webhook
- **Features**:
  - Text and voice messages
  - File downloads
  - Async processing
- **API**: Telegram Bot API

#### Facebook Adapter (`channels/facebook_channel.py`)
- **Mode**: Webhook only
- **Features**:
  - Message handling
  - Audio attachments
  - Signature verification
- **API**: Facebook Graph API

#### Web Adapter (`channels/web_channel.py`)
- **Modes**: REST API and WebSocket
- **Features**:
  - Real-time chat
  - Voice synthesis URLs
  - Connection management
- **Frontend**: React-based SPA

### 4. Configuration (`config/`)

#### Settings (`config/settings.py`)
- **Purpose**: Centralized configuration
- **Technology**: Pydantic Settings
- **Sources**:
  - Environment variables
  - .env file
  - Default values
- **Sections**:
  - Ollama configuration
  - Whisper configuration
  - TTS configuration
  - Channel configurations
  - Database settings
  - Language settings
  - Security settings

### 5. Utilities (`utils/`)

#### Audio Processor (`utils/audio.py`)
- **Purpose**: Audio file manipulation
- **Features**:
  - Format conversion (WAV, OGG, MP3)
  - Sample rate adjustment
  - Channel normalization
  - Duration calculation
  - Cleanup utilities

## Data Flow

### Text Message Flow

```
1. User sends text → Channel Adapter
2. Adapter normalizes to IncomingMessage
3. Message Processor handles message
4. NLU Engine processes text
   - Detect language
   - Recognize intent
   - Extract entities
5. Conversation Manager updates context
6. Check for slot filling needs
7. If slots complete:
   - Agentic AI processes with LLM
   - Execute tools if needed
   - Generate response
8. TTS synthesizes voice (optional)
9. Send text + voice responses
10. Update conversation history
```

### Voice Message Flow

```
1. User sends voice → Channel Adapter
2. Adapter downloads audio file
3. Audio Processor converts to WAV
4. STT Service transcribes
   - Try whisper.cpp
   - Fallback to faster-whisper
5. Process as text message (steps 3-10 above)
6. Additional: Send transcription to user
7. Cleanup temporary audio files
```

### Tool Execution Flow

```
1. LLM generates tool call JSON
2. Agentic AI extracts tool name and args
3. Tool Registry looks up tool
4. Execute tool function
5. Capture tool result
6. Send result back to LLM
7. LLM generates final response
8. Return to user
```

## Storage Architecture

### Conversation Storage
- **Format**: JSON files
- **Location**: `conversations.json`
- **Structure**:
  ```json
  {
    "conversation_id": {
      "user_id": "string",
      "channel": "string",
      "state": "active",
      "messages": [...],
      "slots": {...},
      "metadata": {...}
    }
  }
  ```

### Memory Storage
- **Format**: JSON files
- **Location**: `memory_store.json`
- **Structure**:
  ```json
  {
    "key": {
      "value": "any",
      "timestamp": "ISO-8601"
    }
  }
  ```

### Temporary Files
- **Location**: `tmp_files/`
- **Organized by channel**: `tmp_files/telegram/`, `tmp_files/web/`, etc.
- **Cleanup**: Automatic cleanup of old files

## Scalability Considerations

### Horizontal Scaling
- **Stateless Design**: All state in storage
- **Load Balancing**: Multiple app instances
- **Shared Storage**: Use Redis/PostgreSQL for production

### Performance Optimization
1. **Model Caching**: TTS models cached in memory
2. **Async Processing**: All I/O operations async
3. **Connection Pooling**: Reuse HTTP connections
4. **GPU Acceleration**: Optional for STT/TTS

### Resource Management
- **Memory**: ~2GB per instance
- **CPU**: 2-4 cores recommended
- **Disk**: 10GB for models + temp files
- **Network**: Depends on user load

## Security Architecture

### Authentication & Authorization
- **API Keys**: Optional for REST API
- **Webhook Signatures**: Facebook webhook verification
- **Bot Tokens**: Secure storage in environment

### Data Protection
- **HTTPS**: Required for production
- **Input Validation**: All user inputs sanitized
- **Rate Limiting**: Prevent abuse
- **CORS**: Configured per environment

### Privacy
- **Conversation Storage**: Configurable retention
- **Temporary Files**: Automatic cleanup
- **User Data**: Minimal collection
- **Memory**: User-controlled

## Monitoring & Logging

### Application Logs
- **Level**: Configurable (DEBUG, INFO, WARNING, ERROR)
- **Format**: Structured logging
- **Output**: Console (Docker) or file

### Health Checks
- **Endpoint**: `/health`
- **Checks**:
  - Service status
  - Ollama connectivity
  - File system
  - Dependencies

### Metrics (Future)
- Request count
- Response times
- Error rates
- Channel-specific metrics

## Technology Stack

### Backend
- **Framework**: FastAPI
- **Server**: Uvicorn
- **Python**: 3.10+
- **Async**: asyncio

### AI/ML
- **LLM**: Ollama (llama3, etc.)
- **STT**: Whisper (cpp/faster-whisper)
- **TTS**: Coqui TTS
- **NLU**: Custom pattern-based

### Frontend
- **Library**: React 18
- **Build**: No build step (CDN)
- **API**: REST + WebSocket

### Infrastructure
- **Container**: Docker
- **Orchestration**: Docker Compose
- **Reverse Proxy**: nginx (recommended)
- **SSL**: Let's Encrypt

## Extension Points

### Adding New Channels
1. Create adapter class extending `ChannelAdapter`
2. Implement required methods
3. Add configuration to `settings.py`
4. Register in `app.py`

### Adding New Tools
1. Define tool function
2. Create `Tool` object
3. Register in `ToolRegistry`
4. Update system prompts

### Adding New Languages
1. Add language code to configuration
2. Update intent patterns in `nlu.py`
3. Add TTS model mapping
4. Update UI language selector

### Custom Intents
1. Define intent in `Intent` enum
2. Add patterns to `IntentPatterns`
3. Update conversation flow if needed
4. Add slot requirements

## Best Practices

### Development
- Use virtual environment
- Follow code style (Black, isort)
- Write docstrings
- Add type hints
- Write tests

### Deployment
- Use environment variables
- Enable HTTPS
- Set up monitoring
- Regular backups
- Update dependencies

### Performance
- Cache frequently used data
- Use connection pooling
- Enable GPU when possible
- Clean up temp files
- Monitor resource usage

---

This architecture is designed to be:
- **Modular**: Easy to extend and modify
- **Scalable**: Can handle growing load
- **Maintainable**: Clear separation of concerns
- **Testable**: Loosely coupled components
- **Production-ready**: Security and monitoring built-in
