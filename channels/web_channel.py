"""
Web Channel Adapter
Web-based interface with REST API and WebSocket support
"""

import uuid
import asyncio
from pathlib import Path
from typing import Optional, List, Dict, Any
from fastapi import WebSocket, WebSocketDisconnect

from channels.base import (
    ChannelAdapter, 
    IncomingMessage, 
    OutgoingMessage, 
    MessageType,
    message_processor
)
from services import tts_service
from utils import audio_processor
from config import settings


class WebSocketConnection:
    """Represents a WebSocket connection"""
    
    def __init__(self, websocket: WebSocket, user_id: str):
        self.websocket = websocket
        self.user_id = user_id
        self.connected = True
    
    async def send_json(self, data: Dict[str, Any]):
        """Send JSON data"""
        try:
            await self.websocket.send_json(data)
        except Exception as e:
            print(f"Error sending to WebSocket: {e}")
            self.connected = False
    
    async def receive_json(self) -> Dict[str, Any]:
        """Receive JSON data"""
        return await self.websocket.receive_json()
    
    async def close(self):
        """Close connection"""
        if self.connected:
            try:
                await self.websocket.close()
            except Exception:
                pass
            self.connected = False


class WebChannelAdapter(ChannelAdapter):
    """Web channel adapter"""
    
    def __init__(self):
        super().__init__("web")
        self.temp_dir = Path(settings.temp_dir) / "web"
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        self.enabled = settings.web.enabled
        self.active_connections: Dict[str, WebSocketConnection] = {}
    
    async def send_text(
        self, 
        user_id: str, 
        text: str, 
        reply_to: Optional[str] = None,
        **kwargs
    ) -> bool:
        """Send text message via WebSocket"""
        connection = self.active_connections.get(user_id)
        if connection and connection.connected:
            await connection.send_json({
                "type": "text",
                "content": text,
                "reply_to": reply_to
            })
            return True
        return False
    
    async def send_voice(
        self, 
        user_id: str, 
        audio_path: str, 
        reply_to: Optional[str] = None,
        **kwargs
    ) -> bool:
        """Send voice message via WebSocket"""
        connection = self.active_connections.get(user_id)
        if connection and connection.connected:
            # For web, we'll send the audio path and let the client fetch it
            # Or we could base64 encode the audio
            await connection.send_json({
                "type": "voice",
                "audio_path": audio_path,
                "reply_to": reply_to
            })
            return True
        return False
    
    async def download_file(
        self, 
        file_id: str, 
        destination: str
    ) -> str:
        """Not applicable for web channel"""
        return destination
    
    async def handle_message(
        self, 
        message: IncomingMessage
    ) -> List[OutgoingMessage]:
        """Handle incoming message"""
        outgoing_messages = []
        
        try:
            if message.type == MessageType.TEXT:
                # Process text message
                result = await message_processor.process_text_message(message)
                
                # Send text reply
                await self.send_text(
                    message.user_id,
                    result["reply"]
                )
                
                outgoing_messages.append(
                    OutgoingMessage(
                        type=MessageType.TEXT,
                        content=result["reply"],
                        metadata={
                            "language": result["language"],
                            "intent": result.get("intent"),
                            "tool_calls": result.get("tool_calls", [])
                        }
                    )
                )
            
            elif message.type == MessageType.VOICE:
                # Process voice message
                result = await message_processor.process_voice_message(message)
                
                # Send transcription
                transcription = result.get("transcription", "")
                if transcription:
                    await self.send_text(
                        message.user_id,
                        f"🎤 {transcription}"
                    )
                
                # Send text reply
                await self.send_text(
                    message.user_id,
                    result["reply"]
                )
                
                # Cleanup temp files
                audio_processor.cleanup_file(message.content)
                
                outgoing_messages.append(
                    OutgoingMessage(
                        type=MessageType.TEXT,
                        content=result["reply"],
                        metadata={
                            "transcription": transcription,
                            "language": result["language"]
                        }
                    )
                )
        
        except Exception as e:
            error_msg = f"Sorry, I encountered an error: {str(e)}"
            await self.send_text(message.user_id, error_msg)
            print(f"Error handling web message: {e}")
        
        return outgoing_messages
    
    async def handle_websocket(self, websocket: WebSocket):
        """Handle WebSocket connection"""
        await websocket.accept()
        
        # Generate user ID
        user_id = str(uuid.uuid4())
        connection = WebSocketConnection(websocket, user_id)
        self.active_connections[user_id] = connection
        
        # Send welcome message
        await connection.send_json({
            "type": "system",
            "content": "Connected to AI Assistant",
            "user_id": user_id
        })
        
        try:
            while connection.connected:
                # Receive message
                data = await connection.receive_json()
                
                message_type = data.get("type", "text")
                content = data.get("content", "")
                language = data.get("language", "en-US")
                
                if message_type == "text":
                    # Create incoming message
                    incoming_msg = IncomingMessage(
                        message_id=str(uuid.uuid4()),
                        user_id=user_id,
                        channel="web",
                        type=MessageType.TEXT,
                        content=content,
                        language=language
                    )
                    
                    # Handle message
                    await self.handle_message(incoming_msg)
                
                elif message_type == "ping":
                    # Respond to ping
                    await connection.send_json({"type": "pong"})
        
        except WebSocketDisconnect:
            print(f"WebSocket disconnected: {user_id}")
        except Exception as e:
            print(f"WebSocket error: {e}")
        finally:
            # Cleanup
            if user_id in self.active_connections:
                del self.active_connections[user_id]
            await connection.close()
    
    async def handle_rest_message(
        self, 
        text: str, 
        language: str = "en-US",
        user_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Handle REST API message (non-WebSocket)"""
        if not user_id:
            user_id = str(uuid.uuid4())
        
        # Create incoming message
        incoming_msg = IncomingMessage(
            message_id=str(uuid.uuid4()),
            user_id=user_id,
            channel="web",
            type=MessageType.TEXT,
            content=text,
            language=language
        )
        
        # Process message
        result = await message_processor.process_text_message(incoming_msg)
        
        # Generate voice file if TTS is available
        voice_path = None
        if tts_service:
            try:
                voice_path = tts_service.synthesize(
                    result["reply"],
                    result["language"]
                )
            except Exception as e:
                print(f"Error generating voice: {e}")
        
        return {
            "reply": result["reply"],
            "language": result["language"],
            "intent": result.get("intent"),
            "tool_calls": result.get("tool_calls", []),
            "voice_path": voice_path
        }


# Global web adapter instance
web_adapter = WebChannelAdapter()
