"""
Facebook Messenger Channel Adapter
Facebook Messenger webhook integration with voice support
"""

import os
import uuid
import requests
import hashlib
import hmac
from pathlib import Path
from typing import Optional, List, Dict, Any
from fastapi import Request, HTTPException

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


class FacebookMessengerAdapter(ChannelAdapter):
    """Facebook Messenger channel adapter"""
    
    def __init__(self):
        super().__init__("facebook")
        self.page_access_token = settings.facebook.page_access_token
        self.verify_token = settings.facebook.verify_token
        self.app_secret = settings.facebook.app_secret
        self.api_base = "https://graph.facebook.com/v18.0/me"
        self.temp_dir = Path(settings.temp_dir) / "facebook"
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        self.enabled = settings.facebook.enabled and bool(self.page_access_token)
    
    def verify_signature(self, payload: bytes, signature: str) -> bool:
        """Verify Facebook webhook signature"""
        if not self.app_secret:
            return True  # Skip verification if no secret configured
        
        expected_signature = hmac.new(
            self.app_secret.encode(),
            payload,
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(
            signature.replace("sha256=", ""),
            expected_signature
        )
    
    async def send_text(
        self, 
        user_id: str, 
        text: str, 
        reply_to: Optional[str] = None,
        **kwargs
    ) -> bool:
        """Send text message"""
        url = f"{self.api_base}/messages"
        params = {"access_token": self.page_access_token}
        
        data = {
            "recipient": {"id": user_id},
            "message": {"text": text}
        }
        
        try:
            response = requests.post(url, params=params, json=data, timeout=30)
            response.raise_for_status()
            return True
        except Exception as e:
            print(f"Error sending text to Facebook: {e}")
            return False
    
    async def send_voice(
        self, 
        user_id: str, 
        audio_path: str, 
        reply_to: Optional[str] = None,
        **kwargs
    ) -> bool:
        """Send audio message (as attachment)"""
        url = f"{self.api_base}/messages"
        params = {"access_token": self.page_access_token}
        
        # Convert to MP3 for better Facebook compatibility
        mp3_path = audio_processor.convert_to_mp3(audio_path)
        
        try:
            with open(mp3_path, "rb") as audio_file:
                files = {
                    "filedata": (
                        f"audio_{uuid.uuid4().hex}.mp3",
                        audio_file,
                        "audio/mpeg"
                    )
                }
                
                data = {
                    "recipient": {"id": user_id},
                    "message": {
                        "attachment": {
                            "type": "audio",
                            "payload": {
                                "is_reusable": False
                            }
                        }
                    }
                }
                
                response = requests.post(
                    url,
                    params=params,
                    data={"message": str(data)},
                    files=files,
                    timeout=60
                )
                response.raise_for_status()
            
            # Cleanup temp MP3
            if mp3_path != audio_path:
                audio_processor.cleanup_file(mp3_path)
            
            return True
        except Exception as e:
            print(f"Error sending voice to Facebook: {e}")
            return False
    
    async def download_file(
        self, 
        file_url: str, 
        destination: str
    ) -> str:
        """Download file from URL"""
        try:
            response = requests.get(file_url, stream=True, timeout=60)
            response.raise_for_status()
            
            with open(destination, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            
            return destination
        except Exception as e:
            print(f"Error downloading file: {e}")
            raise
    
    def normalize_message(self, raw_message: Dict[str, Any]) -> IncomingMessage:
        """Normalize Facebook Messenger message"""
        sender_id = raw_message.get("sender", {}).get("id")
        message_data = raw_message.get("message", {})
        message_id = raw_message.get("timestamp", str(uuid.uuid4()))
        
        # Text message
        if "text" in message_data:
            return IncomingMessage(
                message_id=str(message_id),
                user_id=str(sender_id),
                channel="facebook",
                type=MessageType.TEXT,
                content=message_data["text"],
                metadata={"raw": raw_message}
            )
        
        # Audio attachment
        elif "attachments" in message_data:
            attachments = message_data["attachments"]
            for attachment in attachments:
                if attachment.get("type") == "audio":
                    audio_url = attachment.get("payload", {}).get("url")
                    if audio_url:
                        temp_path = str(self.temp_dir / f"{uuid.uuid4().hex}.mp3")
                        
                        return IncomingMessage(
                            message_id=str(message_id),
                            user_id=str(sender_id),
                            channel="facebook",
                            type=MessageType.VOICE,
                            content=temp_path,
                            metadata={
                                "audio_url": audio_url,
                                "raw": raw_message
                            }
                        )
        
        # Unsupported message
        return IncomingMessage(
            message_id=str(message_id),
            user_id=str(sender_id),
            channel="facebook",
            type=MessageType.TEXT,
            content="[Unsupported message type]",
            metadata={"raw": raw_message}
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
                    result["reply"]
                )
                
                # Optionally send voice reply if TTS available
                if settings.facebook.enabled and tts_service:
                    try:
                        voice_path = tts_service.synthesize(
                            result["reply"],
                            result["language"]
                        )
                        await self.send_voice(
                            message.user_id,
                            voice_path
                        )
                        audio_processor.cleanup_file(voice_path)
                    except Exception as e:
                        print(f"Error generating voice for Facebook: {e}")
                
                outgoing_messages.append(
                    OutgoingMessage(
                        type=MessageType.TEXT,
                        content=result["reply"]
                    )
                )
            
            elif message.type == MessageType.VOICE:
                # Download audio file
                audio_url = message.metadata.get("audio_url")
                if audio_url:
                    await self.download_file(audio_url, message.content)
                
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
                
                # Send voice reply if TTS available
                if tts_service:
                    try:
                        voice_path = tts_service.synthesize(
                            result["reply"],
                            result["language"]
                        )
                        await self.send_voice(
                            message.user_id,
                            voice_path
                        )
                        audio_processor.cleanup_file(voice_path)
                    except Exception as e:
                        print(f"Error generating voice: {e}")
                
                # Cleanup temp files
                audio_processor.cleanup_file(message.content)
                
                outgoing_messages.append(
                    OutgoingMessage(
                        type=MessageType.TEXT,
                        content=result["reply"]
                    )
                )
        
        except Exception as e:
            error_msg = f"Sorry, I encountered an error: {str(e)}"
            await self.send_text(message.user_id, error_msg)
            print(f"Error handling Facebook message: {e}")
        
        return outgoing_messages
    
    async def handle_webhook_verification(self, request: Request) -> Dict[str, Any]:
        """Handle webhook verification from Facebook"""
        mode = request.query_params.get("hub.mode")
        token = request.query_params.get("hub.verify_token")
        challenge = request.query_params.get("hub.challenge")
        
        if mode == "subscribe" and token == self.verify_token:
            print("Facebook webhook verified successfully!")
            return {"status": "ok", "challenge": challenge}
        else:
            raise HTTPException(status_code=403, detail="Verification failed")
    
    async def handle_webhook_event(self, data: Dict[str, Any]) -> Dict[str, str]:
        """Handle webhook event from Facebook"""
        if data.get("object") != "page":
            return {"status": "ok"}
        
        for entry in data.get("entry", []):
            for messaging_event in entry.get("messaging", []):
                # Check if it's a message event
                if "message" in messaging_event:
                    try:
                        # Normalize and handle message
                        incoming_msg = self.normalize_message(messaging_event)
                        await self.handle_message(incoming_msg)
                    except Exception as e:
                        print(f"Error processing Facebook event: {e}")
        
        return {"status": "received"}


# Global Facebook adapter instance
facebook_adapter = FacebookMessengerAdapter()
