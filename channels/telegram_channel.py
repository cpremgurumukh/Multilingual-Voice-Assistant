"""
Telegram Channel Adapter
Enhanced Telegram bot with new architecture
"""

import os
import time
import uuid
import asyncio
import requests
from pathlib import Path
from typing import Optional, List, Dict, Any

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


class TelegramAdapter(ChannelAdapter):
    """Telegram channel adapter"""
    
    def __init__(self):
        super().__init__("telegram")
        self.bot_token = settings.telegram.bot_token
        self.api_base = f"https://api.telegram.org/bot{self.bot_token}"
        self.file_api = f"https://api.telegram.org/file/bot{self.bot_token}"
        self.temp_dir = Path(settings.temp_dir) / "telegram"
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        self.enabled = settings.telegram.enabled and bool(self.bot_token)
        
        if self.enabled:
            print(f"✓ Telegram adapter initialized (token: ...{self.bot_token[-10:]})")
        else:
            print(f"⚠️  Telegram adapter disabled (enabled={settings.telegram.enabled}, has_token={bool(self.bot_token)})")
    
    async def send_text(
        self, 
        user_id: str, 
        text: str, 
        reply_to: Optional[str] = None,
        **kwargs
    ) -> bool:
        """Send text message"""
        data = {
            "chat_id": user_id,
            "text": text
        }
        
        if reply_to:
            data["reply_to_message_id"] = reply_to
        
        try:
            response = requests.post(
                f"{self.api_base}/sendMessage",
                data=data,
                timeout=30
            )
            response.raise_for_status()
            return True
        except Exception as e:
            print(f"Error sending text to Telegram: {e}")
            return False
    
    async def send_voice(
        self, 
        user_id: str, 
        audio_path: str, 
        reply_to: Optional[str] = None,
        **kwargs
    ) -> bool:
        """Send voice message"""
        data = {"chat_id": user_id}
        
        if reply_to:
            data["reply_to_message_id"] = reply_to
        
        try:
            with open(audio_path, "rb") as audio_file:
                files = {"voice": audio_file}
                response = requests.post(
                    f"{self.api_base}/sendVoice",
                    data=data,
                    files=files,
                    timeout=60
                )
                response.raise_for_status()
            return True
        except Exception as e:
            print(f"Error sending voice to Telegram: {e}")
            return False
    
    async def download_file(
        self, 
        file_id: str, 
        destination: str
    ) -> str:
        """Download file from Telegram"""
        # Get file path
        response = requests.get(
            f"{self.api_base}/getFile",
            params={"file_id": file_id},
            timeout=30
        )
        response.raise_for_status()
        
        file_path = response.json()["result"]["file_path"]
        file_url = f"{self.file_api}/{file_path}"
        
        # Download file
        response = requests.get(file_url, stream=True, timeout=60)
        response.raise_for_status()
        
        with open(destination, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        
        return destination
    
    def normalize_message(self, raw_message: Dict[str, Any]) -> IncomingMessage:
        """Normalize Telegram message"""
        msg = raw_message.get("message") or raw_message.get("edited_message")
        if not msg:
            raise ValueError("Invalid message format")
        
        chat_id = str(msg["chat"]["id"])
        message_id = str(msg["message_id"])
        
        # Detect message type and extract content
        if "text" in msg:
            return IncomingMessage(
                message_id=message_id,
                user_id=chat_id,
                channel="telegram",
                type=MessageType.TEXT,
                content=msg["text"],
                metadata={"raw": msg}
            )
        
        elif "voice" in msg or "audio" in msg:
            media = msg.get("voice") or msg.get("audio")
            file_id = media["file_id"]
            
            # Download to temp location
            temp_path = str(self.temp_dir / f"{uuid.uuid4().hex}.ogg")
            
            return IncomingMessage(
                message_id=message_id,
                user_id=chat_id,
                channel="telegram",
                type=MessageType.VOICE,
                content=temp_path,  # Will be downloaded by handler
                metadata={
                    "file_id": file_id,
                    "raw": msg,
                    "caption": msg.get("caption", "")
                }
            )
        
        else:
            return IncomingMessage(
                message_id=message_id,
                user_id=chat_id,
                channel="telegram",
                type=MessageType.TEXT,
                content="[Unsupported message type]",
                metadata={"raw": msg}
            )
    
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
                    result["reply"],
                    reply_to=message.message_id
                )
                
                # Generate and send voice reply if TTS available
                if tts_service:
                    try:
                        voice_path = tts_service.synthesize_to_ogg(
                            result["reply"],
                            result["language"]
                        )
                        await self.send_voice(
                            message.user_id,
                            voice_path,
                            reply_to=message.message_id
                        )
                        audio_processor.cleanup_file(voice_path)
                    except Exception as e:
                        print(f"Error generating voice: {e}")
                
                outgoing_messages.append(
                    OutgoingMessage(
                        type=MessageType.TEXT,
                        content=result["reply"],
                        reply_to=message.message_id
                    )
                )
            
            elif message.type == MessageType.VOICE:
                # Download voice file
                file_id = message.metadata.get("file_id")
                if file_id:
                    await self.download_file(file_id, message.content)
                
                # Detect language from caption if present
                caption = message.metadata.get("caption", "")
                if caption:
                    # Simple language detection from caption
                    if any('\u0900' <= c <= '\u097F' for c in caption):
                        message.language = "hi-IN"
                    elif any('\u0C00' <= c <= '\u0C7F' for c in caption):
                        message.language = "te-IN"
                    elif any('\u0B80' <= c <= '\u0BFF' for c in caption):
                        message.language = "ta-IN"
                
                # Process voice message
                result = await message_processor.process_voice_message(message)
                
                # Send transcription and reply
                transcription = result.get("transcription", "")
                if transcription:
                    await self.send_text(
                        message.user_id,
                        f"🎤 {transcription}",
                        reply_to=message.message_id
                    )
                
                await self.send_text(
                    message.user_id,
                    result["reply"],
                    reply_to=message.message_id
                )
                
                # Send voice reply if TTS available
                if tts_service:
                    try:
                        voice_path = tts_service.synthesize_to_ogg(
                            result["reply"],
                            result["language"]
                        )
                        await self.send_voice(
                            message.user_id,
                            voice_path,
                            reply_to=message.message_id
                        )
                        audio_processor.cleanup_file(voice_path)
                    except Exception as e:
                        print(f"Error generating voice: {e}")
                
                # Cleanup temp files
                audio_processor.cleanup_file(message.content)
                
                outgoing_messages.append(
                    OutgoingMessage(
                        type=MessageType.TEXT,
                        content=result["reply"],
                        reply_to=message.message_id
                    )
                )
        
        except Exception as e:
            error_msg = f"Sorry, I encountered an error: {str(e)}"
            await self.send_text(
                message.user_id,
                error_msg,
                reply_to=message.message_id
            )
            print(f"Error handling message: {e}")
        
        return outgoing_messages
    
    def get_updates(self, offset: Optional[int] = None, timeout: int = 30) -> Dict:
        """Get updates from Telegram"""
        params = {"timeout": timeout}
        if offset:
            params["offset"] = offset
        
        response = requests.get(
            f"{self.api_base}/getUpdates",
            params=params,
            timeout=timeout + 10
        )
        response.raise_for_status()
        return response.json()
    
    async def run_polling(self):
        """Run bot in polling mode"""
        print(f"Starting Telegram bot in polling mode...")
        last_update_id = None
        
        while self.enabled:
            try:
                updates = self.get_updates(offset=last_update_id, timeout=30)
                
                for update in updates.get("result", []):
                    last_update_id = update["update_id"] + 1
                    
                    try:
                        # Normalize message
                        incoming_msg = self.normalize_message(update)
                        
                        # Handle message
                        await self.handle_message(incoming_msg)
                    
                    except Exception as e:
                        print(f"Error processing update: {e}")
            
            except KeyboardInterrupt:
                print("Stopping Telegram bot...")
                break
            
            except Exception as e:
                print(f"Polling error: {e}")
                await asyncio.sleep(5)


# Global Telegram adapter instance
telegram_adapter = TelegramAdapter()


def run_telegram_bot():
    """Run Telegram bot (sync wrapper)"""
    if not telegram_adapter.enabled:
        print("Telegram bot is disabled. Set TELEGRAM_BOT_TOKEN to enable.")
        return
    
    asyncio.run(telegram_adapter.run_polling())
