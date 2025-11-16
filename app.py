"""
Multi-Channel Voice Assistant - Main Application
FastAPI backend supporting Web, Telegram, and Facebook Messenger
"""

import os
import asyncio
from pathlib import Path
from typing import Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request, WebSocket, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from config import settings
from channels import telegram_adapter, facebook_adapter, web_adapter


# Lifespan context manager for startup/shutdown
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler"""
    print(f"🚀 Starting {settings.app_name} v{settings.version}")
    print(f"Environment: {settings.environment}")
    print(f"Enabled channels: ", end="")
    
    enabled = []
    if settings.telegram.enabled and telegram_adapter.enabled:
        enabled.append("Telegram")
    if settings.facebook.enabled and facebook_adapter.enabled:
        enabled.append("Facebook")
    if settings.web.enabled:
        enabled.append("Web")
    
    print(", ".join(enabled) if enabled else "None")
    
    # Create temp directories
    Path(settings.temp_dir).mkdir(parents=True, exist_ok=True)
    
    yield
    
    # Cleanup on shutdown
    print("Shutting down...")


# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.version,
    description="Multi-lingual, multi-channel voice-based AI assistant",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.web.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== Models ====================

class ChatRequest(BaseModel):
    """Chat request model"""
    text: str
    language: Optional[str] = "en-US"
    model: Optional[str] = None
    user_id: Optional[str] = None


class ChatResponse(BaseModel):
    """Chat response model"""
    reply: str
    language: str
    intent: Optional[str] = None
    tool_calls: list = []
    voice_url: Optional[str] = None


# ==================== Web Channel Endpoints ====================

@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Chat endpoint for web interface
    Supports text input and returns text + optional voice
    """
    try:
        result = await web_adapter.handle_rest_message(
            text=request.text,
            language=request.language or "en-US",
            user_id=request.user_id
        )
        
        # Build voice URL if voice file was generated
        voice_url = None
        if result.get("voice_path"):
            voice_filename = Path(result["voice_path"]).name
            voice_url = f"/api/voice/{voice_filename}"
            print(f"🎵 Voice URL: {voice_url}")
        else:
            print("⚠️  No voice_path in result")
        
        return ChatResponse(
            reply=result["reply"],
            language=result["language"],
            intent=result.get("intent"),
            tool_calls=result.get("tool_calls", []),
            voice_url=voice_url
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/voice/{filename}")
async def get_voice_file(filename: str):
    """Serve generated voice files"""
    # Check both temp/audio and temp/web directories
    file_path = Path("temp/audio") / filename
    if not file_path.exists():
        file_path = Path(settings.temp_dir) / "web" / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Voice file not found")
    
    return FileResponse(
        file_path,
        media_type="audio/mpeg",
        headers={"Content-Disposition": f"inline; filename={filename}"}
    )


@app.websocket("/ws/chat")
async def websocket_chat(websocket: WebSocket):
    """WebSocket endpoint for real-time chat"""
    await web_adapter.handle_websocket(websocket)


# ==================== Facebook Messenger Endpoints ====================

@app.get("/webhook/facebook")
async def facebook_webhook_verify(request: Request):
    """Facebook webhook verification endpoint"""
    if not facebook_adapter.enabled:
        raise HTTPException(status_code=404, detail="Facebook channel not enabled")
    
    result = await facebook_adapter.handle_webhook_verification(request)
    
    if "challenge" in result:
        return Response(content=result["challenge"], media_type="text/plain")
    
    return result


@app.post("/webhook/facebook")
async def facebook_webhook(request: Request):
    """Facebook webhook event handler"""
    if not facebook_adapter.enabled:
        raise HTTPException(status_code=404, detail="Facebook channel not enabled")
    
    # Verify signature
    signature = request.headers.get("X-Hub-Signature-256", "")
    body = await request.body()
    
    if facebook_adapter.app_secret:
        if not facebook_adapter.verify_signature(body, signature):
            raise HTTPException(status_code=403, detail="Invalid signature")
    
    # Process event
    data = await request.json()
    result = await facebook_adapter.handle_webhook_event(data)
    
    return result


# ==================== Telegram Webhook Endpoints ====================

@app.post("/webhook/telegram/{token}")
async def telegram_webhook(token: str, request: Request):
    """Telegram webhook handler"""
    if not telegram_adapter.enabled:
        raise HTTPException(status_code=404, detail="Telegram channel not enabled")
    
    if token != telegram_adapter.bot_token.split(":")[-1]:
        raise HTTPException(status_code=403, detail="Invalid token")
    
    data = await request.json()
    
    try:
        # Normalize and handle message
        incoming_msg = telegram_adapter.normalize_message(data)
        await telegram_adapter.handle_message(incoming_msg)
    except Exception as e:
        print(f"Error processing Telegram webhook: {e}")
    
    return {"ok": True}


# ==================== Health & Status Endpoints ====================

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": settings.version,
        "environment": settings.environment
    }


@app.get("/api/status")
async def get_status():
    """Get system status"""
    return {
        "app_name": settings.app_name,
        "version": settings.version,
        "environment": settings.environment,
        "channels": {
            "telegram": {
                "enabled": telegram_adapter.enabled,
                "mode": "webhook" if settings.telegram.use_webhook else "polling"
            },
            "facebook": {
                "enabled": facebook_adapter.enabled
            },
            "web": {
                "enabled": web_adapter.enabled
            }
        },
        "supported_languages": settings.language.supported_languages
    }


@app.get("/api/languages")
async def get_languages():
    """Get supported languages"""
    return {
        "languages": settings.language.supported_languages,
        "default": settings.language.default_language
    }


# ==================== Static Files & Frontend ====================

# Mount static files
static_dir = Path("static/web")
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


@app.get("/")
async def root():
    """Serve web interface"""
    index_path = static_dir / "index.html"
    
    if index_path.exists():
        return FileResponse(index_path, media_type="text/html")
    
    # Fallback to old index.html if new one doesn't exist
    old_index = Path("index.html")
    if old_index.exists():
        return FileResponse(old_index, media_type="text/html")
    
    return {
        "message": f"Welcome to {settings.app_name}",
        "version": settings.version,
        "docs": "/docs",
        "api_status": "/api/status"
    }


# ==================== Main Entry Point ====================

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app:app",
        host=settings.web.host,
        port=settings.web.port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )
