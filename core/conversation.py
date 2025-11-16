"""
Conversation Management System
Handles conversation state, context, multi-turn dialogues, and slot filling.
"""

import json
import uuid
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum
from pathlib import Path

from core.nlu import Intent, NLUResult


class ConversationState(str, Enum):
    """Conversation state"""
    ACTIVE = "active"
    WAITING_INPUT = "waiting_input"
    SLOT_FILLING = "slot_filling"
    COMPLETED = "completed"
    ABANDONED = "abandoned"


@dataclass
class Message:
    """Conversation message"""
    role: str  # user, assistant, system
    content: str
    timestamp: str
    language: str = "en-US"
    intent: Optional[str] = None
    entities: List[Dict] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ConversationContext:
    """Conversation context and state"""
    conversation_id: str
    user_id: str
    channel: str  # telegram, web, facebook
    state: ConversationState = ConversationState.ACTIVE
    current_intent: Optional[Intent] = None
    slots: Dict[str, Any] = field(default_factory=dict)
    required_slots: List[str] = field(default_factory=list)
    messages: List[Message] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        data = asdict(self)
        # Convert enums to strings
        data['state'] = self.state.value if isinstance(self.state, ConversationState) else self.state
        data['current_intent'] = self.current_intent.value if isinstance(self.current_intent, Intent) else self.current_intent
        return data
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'ConversationContext':
        """Create from dictionary"""
        # Convert string enums back
        if 'state' in data and isinstance(data['state'], str):
            data['state'] = ConversationState(data['state'])
        if 'current_intent' in data and isinstance(data['current_intent'], str):
            try:
                data['current_intent'] = Intent(data['current_intent'])
            except ValueError:
                data['current_intent'] = Intent.UNKNOWN
        
        # Convert messages list of dicts to Message objects
        if 'messages' in data:
            data['messages'] = [Message(**msg) if isinstance(msg, dict) else msg for msg in data['messages']]
        
        return cls(**data)


class ConversationManager:
    """Manages conversations and context"""
    
    # Intent to required slots mapping
    INTENT_SLOTS = {
        Intent.REMEMBER: ["key", "value"],
        Intent.RECALL: ["key"],
        Intent.BOOK_APPOINTMENT: ["date", "time", "service"],
        Intent.SET_REMINDER: ["reminder_text", "time"],
        Intent.TRANSLATE: ["text", "target_language"],
    }
    
    def __init__(self, storage_path: str = "conversations.json"):
        self.storage_path = Path(storage_path)
        self.conversations: Dict[str, ConversationContext] = {}
        self._load_conversations()
    
    def _load_conversations(self):
        """Load conversations from storage"""
        if self.storage_path.exists():
            try:
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.conversations = {
                        conv_id: ConversationContext.from_dict(conv_data)
                        for conv_id, conv_data in data.items()
                    }
            except Exception as e:
                print(f"Error loading conversations: {e}")
    
    def _save_conversations(self):
        """Save conversations to storage"""
        try:
            data = {
                conv_id: conv.to_dict()
                for conv_id, conv in self.conversations.items()
            }
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Error saving conversations: {e}")
    
    def get_or_create_conversation(
        self, 
        user_id: str, 
        channel: str
    ) -> ConversationContext:
        """Get existing conversation or create new one"""
        # Find active conversation for user in this channel
        for conv_id, conv in self.conversations.items():
            if (conv.user_id == user_id and 
                conv.channel == channel and 
                conv.state == ConversationState.ACTIVE):
                return conv
        
        # Create new conversation
        conversation_id = str(uuid.uuid4())
        conversation = ConversationContext(
            conversation_id=conversation_id,
            user_id=user_id,
            channel=channel
        )
        self.conversations[conversation_id] = conversation
        return conversation
    
    def add_message(
        self, 
        conversation: ConversationContext, 
        role: str, 
        content: str,
        language: str = "en-US",
        intent: Optional[str] = None,
        entities: Optional[List[Dict]] = None,
        metadata: Optional[Dict] = None
    ):
        """Add message to conversation"""
        message = Message(
            role=role,
            content=content,
            timestamp=datetime.utcnow().isoformat(),
            language=language,
            intent=intent,
            entities=entities or [],
            metadata=metadata or {}
        )
        conversation.messages.append(message)
        conversation.updated_at = datetime.utcnow().isoformat()
        self._save_conversations()
    
    def update_slots(
        self, 
        conversation: ConversationContext, 
        nlu_result: NLUResult
    ):
        """Update conversation slots from NLU result"""
        # Update slots from NLU
        for key, value in nlu_result.slots.items():
            conversation.slots[key] = value
        
        # Update intent
        if nlu_result.intent != Intent.UNKNOWN:
            conversation.current_intent = nlu_result.intent
            
            # Set required slots for this intent
            required = self.INTENT_SLOTS.get(nlu_result.intent, [])
            conversation.required_slots = required
        
        conversation.updated_at = datetime.utcnow().isoformat()
        self._save_conversations()
    
    def check_slot_filling(self, conversation: ConversationContext) -> Optional[str]:
        """Check if all required slots are filled. Returns missing slot name if any."""
        if not conversation.required_slots:
            return None
        
        for slot in conversation.required_slots:
            if slot not in conversation.slots or not conversation.slots[slot]:
                return slot
        
        return None
    
    def get_missing_slot_prompt(
        self, 
        slot_name: str, 
        language: str = "en-US"
    ) -> str:
        """Get prompt for missing slot in user's language"""
        prompts = {
            "en-US": {
                "key": "What would you like me to remember?",
                "value": "What value should I save for that?",
                "date": "What date would you like?",
                "time": "What time works for you?",
                "service": "Which service are you booking?",
                "reminder_text": "What should I remind you about?",
                "target_language": "Which language should I translate to?",
                "text": "What text should I translate?",
            },
            "hi-IN": {
                "key": "मुझे क्या याद रखना चाहिए?",
                "value": "इसके लिए मुझे क्या मान सेव करना चाहिए?",
                "date": "आप किस तारीख को चाहते हैं?",
                "time": "आपके लिए कौन सा समय ठीक है?",
            },
        }
        
        lang_prompts = prompts.get(language, prompts["en-US"])
        return lang_prompts.get(slot_name, f"Please provide {slot_name}")
    
    def get_conversation_history(
        self, 
        conversation: ConversationContext, 
        max_messages: int = 10
    ) -> List[Message]:
        """Get recent conversation history"""
        return conversation.messages[-max_messages:]
    
    def end_conversation(self, conversation: ConversationContext):
        """End conversation"""
        conversation.state = ConversationState.COMPLETED
        conversation.updated_at = datetime.utcnow().isoformat()
        self._save_conversations()
    
    def clear_old_conversations(self, days: int = 30):
        """Clear conversations older than specified days"""
        from datetime import timedelta
        cutoff = datetime.utcnow() - timedelta(days=days)
        
        to_remove = []
        for conv_id, conv in self.conversations.items():
            updated = datetime.fromisoformat(conv.updated_at)
            if updated < cutoff:
                to_remove.append(conv_id)
        
        for conv_id in to_remove:
            del self.conversations[conv_id]
        
        self._save_conversations()


# Global conversation manager instance
conversation_manager = ConversationManager()
