"""
Channel Abstraction Layer
Base classes and interfaces for multi-channel support
"""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
from enum import Enum


class MessageType(str, Enum):
    """Types of messages"""
    TEXT = "text"
    VOICE = "voice"
    AUDIO = "audio"
    IMAGE = "image"
    VIDEO = "video"
    FILE = "file"
    LOCATION = "location"


@dataclass
class IncomingMessage:
    """Standardized incoming message"""
    message_id: str
    user_id: str
    channel: str
    type: MessageType
    content: str  # text content or file path
    language: Optional[str] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


@dataclass
class OutgoingMessage:
    """Standardized outgoing message"""
    type: MessageType
    content: str  # text or file path
    reply_to: Optional[str] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class ChannelAdapter(ABC):
    """Base class for channel adapters"""
    
    def __init__(self, channel_name: str):
        self.channel_name = channel_name
        self.enabled = True
    
    @abstractmethod
    async def send_text(
        self, 
        user_id: str, 
        text: str, 
        reply_to: Optional[str] = None,
        **kwargs
    ) -> bool:
        """Send text message to user"""
        pass
    
    @abstractmethod
    async def send_voice(
        self, 
        user_id: str, 
        audio_path: str, 
        reply_to: Optional[str] = None,
        **kwargs
    ) -> bool:
        """Send voice message to user"""
        pass
    
    @abstractmethod
    async def download_file(
        self, 
        file_id: str, 
        destination: str
    ) -> str:
        """Download file from channel"""
        pass
    
    @abstractmethod
    async def handle_message(
        self, 
        message: IncomingMessage
    ) -> List[OutgoingMessage]:
        """
        Handle incoming message and return list of outgoing messages
        This is where the AI processing happens
        """
        pass
    
    def normalize_message(self, raw_message: Dict[str, Any]) -> IncomingMessage:
        """
        Normalize channel-specific message to IncomingMessage
        Override in subclass for channel-specific logic
        """
        raise NotImplementedError
    
    def enable(self):
        """Enable channel"""
        self.enabled = True
    
    def disable(self):
        """Disable channel"""
        self.enabled = False


class BaseMessageProcessor:
    """Base message processor with common AI logic"""
    
    def __init__(self):
        from core import nlu_engine, conversation_manager, agentic_ai
        from services import stt_service, tts_service
        
        self.nlu = nlu_engine
        self.conversation_manager = conversation_manager
        self.agent = agentic_ai
        self.stt = stt_service
        self.tts = tts_service
        
        # Import audio processor only if needed
        try:
            from utils import audio_processor
            self.audio = audio_processor
        except ImportError:
            self.audio = None
    
    def _handle_simple_intent(self, nlu_result, conversation):
        """Handle simple intents with fast rule-based responses (no LLM needed)"""
        from core.nlu import Intent
        from datetime import datetime
        
        intent = nlu_result.intent
        lang = nlu_result.language.split("-")[0] if "-" in nlu_result.language else nlu_result.language
        
        # REMEMBER intent with entities - use tool directly
        if intent == Intent.REMEMBER and nlu_result.entities:
            for entity in nlu_result.entities:
                if entity.type == "key_value":
                    key = entity.value["key"]
                    value = entity.value["value"]
                    self.agent.tool_registry.memory_store.remember(key, value)
                    
                    # Multilingual responses
                    responses = {
                        "en": f"Got it! I've remembered that your {key} is {value}.",
                        "hi": f"समझ गया! मैंने याद रख लिया कि आपका {key} {value} है।",
                        "te": f"అర్థమైంది! మీ {key} {value} అని నేను గుర్తుంచుకున్నాను.",
                        "ta": f"புரிந்தது! உங்கள் {key} {value} என்று நினைவில் வைத்துள்ளேன்."
                    }
                    return responses.get(lang, responses["en"])
        
        # RECALL intent with entities - retrieve directly
        if intent == Intent.RECALL and nlu_result.slots:
            # Check if we have a key to recall
            for key in ["name", "age", "color", "city", "country", "email", "phone", "favorite_color"]:
                if key in nlu_result.text.lower():
                    value = self.agent.tool_registry.memory_store.recall(key)
                    if value:
                        return f"{value}"
                    else:
                        responses = {
                            "en": f"I don't remember your {key}.",
                            "hi": f"मुझे आपका {key} याद नहीं है।",
                            "te": f"మీ {key} నాకు గుర్తు లేదు.",
                            "ta": f"உங்கள் {key} எனக்கு நினைவில் இல்லை."
                        }
                        return responses.get(lang, responses["en"])
        
        # GREETING - instant response
        if intent == Intent.GREETING:
            responses = {
                "en": "Hello! How can I help you today?",
                "hi": "नमस्ते! मैं आज आपकी कैसे मदद कर सकता हूं?",
                "te": "నమస్కారం! నేను ఈరోజు మీకు ఎలా సహాయం చేయగలను?",
                "ta": "வணக்கம்! இன்று நான் உங்களுக்கு எப்படி உதவ முடியும்?"
            }
            return responses.get(lang, responses["en"])
        
        # FAREWELL - instant response
        if intent == Intent.FAREWELL:
            responses = {
                "en": "Goodbye! Have a great day!",
                "hi": "अलविदा! आपका दिन शुभ हो!",
                "te": "వెళ్తున్నాను! మీ రోజు శుభంగా ఉండాలి!",
                "ta": "போயிட்டு வர்றேன்! உங்கள் நாள் நன்றாக இருக்கட்டும்!"
            }
            return responses.get(lang, responses["en"])
        
        # GET_TIME - instant response
        if intent == Intent.GET_TIME:
            now = datetime.now()
            time_str = now.strftime('%I:%M %p')
            responses = {
                "en": f"The current time is {time_str}",
                "hi": f"वर्तमान समय {time_str} है",
                "te": f"ప్రస్తుత సమయం {time_str}",
                "ta": f"தற்போதைய நேரம் {time_str}"
            }
            return responses.get(lang, responses["en"])
        
        # GET_DATE - instant response
        if intent == Intent.GET_DATE:
            now = datetime.now()
            date_str = now.strftime('%A, %B %d, %Y')
            responses = {
                "en": f"Today is {date_str}",
                "hi": f"आज {date_str} है",
                "te": f"ఈ రోజు {date_str}",
                "ta": f"இன்று {date_str}"
            }
            return responses.get(lang, responses["en"])
        
        # HELP - instant response
        if intent == Intent.HELP:
            responses = {
                "en": "I can help you with:\n- Remember and recall information\n- Tell you the time and date\n- Answer questions\n- Have conversations\n\nJust ask me anything!",
                "hi": "मैं आपकी मदद कर सकता हूं:\n- जानकारी याद रखना और याद करना\n- समय और तारीख बताना\n- सवालों के जवाब देना\n- बातचीत करना\n\nबस मुझसे कुछ भी पूछें!",
                "te": "నేను మీకు సహాయం చేయగలను:\n- సమాచారాన్ని గుర్తుంచుకోవడం మరియు గుర్తుచేసుకోవడం\n- సమయం మరియు తేదీని చెప్పడం\n- ప్రశ్నలకు సమాధానాలు ఇవ్వడం\n- సంభాషణలు చేయడం\n\nనాకు ఏదైనా అడగండి!",
                "ta": "நான் உங்களுக்கு உதவ முடியும்:\n- தகவல்களை நினைவில் வைத்து நினைவுபடுத்துதல்\n- நேரம் மற்றும் தேதியைச் சொல்லுதல்\n- கேள்விகளுக்கு பதிலளித்தல்\n- உரையாடல்கள்\n\nஎன்னிடம் எதையும் கேளுங்கள்!"
            }
            return responses.get(lang, responses["en"])
        
        # For complex intents, return None to use LLM
        return None
    
    async def process_text_message(
        self, 
        message: IncomingMessage
    ) -> Dict[str, Any]:
        """Process text message through AI pipeline"""
        # Get or create conversation
        conversation = self.conversation_manager.get_or_create_conversation(
            user_id=message.user_id,
            channel=message.channel
        )
        
        # Add user message to conversation
        self.conversation_manager.add_message(
            conversation=conversation,
            role="user",
            content=message.content,
            language=message.language or "en-US"
        )
        
        # Process with NLU - ALWAYS auto-detect language from text content
        # Don't trust browser-supplied language
        nlu_result = self.nlu.process(
            text=message.content,
            language=None  # Force auto-detection
        )
        
        # Update conversation slots
        self.conversation_manager.update_slots(conversation, nlu_result)
        
        # Fast rule-based responses for simple intents (skip LLM)
        fast_response = self._handle_simple_intent(nlu_result, conversation)
        if fast_response:
            self.conversation_manager.add_message(
                conversation=conversation,
                role="assistant",
                content=fast_response,
                language=nlu_result.language
            )
            return {
                "reply": fast_response,
                "language": nlu_result.language,
                "intent": nlu_result.intent.value,
                "fast": True
            }
        
        # Check for missing slots ONLY if no entities were extracted
        # If entities exist (like key-value pairs), let the agent handle them
        missing_slot = None
        if not nlu_result.entities:
            missing_slot = self.conversation_manager.check_slot_filling(conversation)
        
        if missing_slot:
            # Ask for missing slot
            prompt = self.conversation_manager.get_missing_slot_prompt(
                missing_slot,
                nlu_result.language
            )
            
            self.conversation_manager.add_message(
                conversation=conversation,
                role="assistant",
                content=prompt,
                language=nlu_result.language
            )
            
            return {
                "reply": prompt,
                "language": nlu_result.language,
                "needs_slot": missing_slot
            }
        
        # Process with agentic AI (slower but smarter)
        result = self.agent.process(
            user_input=message.content,
            language=nlu_result.language,
            conversation=conversation
        )
        
        # Add assistant response to conversation
        self.conversation_manager.add_message(
            conversation=conversation,
            role="assistant",
            content=result["reply"],
            language=nlu_result.language,
            metadata={"tool_calls": result.get("tool_calls", [])}
        )
        
        return {
            "reply": result["reply"],
            "language": nlu_result.language,
            "tool_calls": result.get("tool_calls", []),
            "intent": nlu_result.intent.value
        }
    
    async def process_voice_message(
        self, 
        message: IncomingMessage
    ) -> Dict[str, Any]:
        """Process voice message through AI pipeline"""
        
        # Check if STT service is available
        if not self.stt or not self.audio:
            return {
                "reply": "Sorry, voice processing is not available. Please ensure STT service and audio dependencies are installed.",
                "language": message.language or "en-US",
                "error": "stt_unavailable"
            }
        
        # Convert audio to WAV if needed
        wav_path = self.audio.convert_to_wav(message.content)
        
        # Transcribe
        transcription = self.stt.transcribe(
            wav_path,
            language=message.language
        )
        
        # Clean up WAV if it was temporary
        if wav_path != message.content:
            self.audio.cleanup_file(wav_path)
        
        if not transcription:
            return {
                "reply": "Sorry, I couldn't understand the audio.",
                "language": message.language or "en-US",
                "error": "transcription_failed"
            }
        
        # Process as text
        text_message = IncomingMessage(
            message_id=message.message_id,
            user_id=message.user_id,
            channel=message.channel,
            type=MessageType.TEXT,
            content=transcription,
            language=message.language,
            metadata={"transcribed_from_voice": True}
        )
        
        result = await self.process_text_message(text_message)
        result["transcription"] = transcription
        
        return result


# Global message processor
message_processor = BaseMessageProcessor()
