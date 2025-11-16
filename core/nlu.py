"""
Natural Language Understanding Engine
Handles intent recognition, entity extraction, and language detection.
"""

import re
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from enum import Enum


class Intent(str, Enum):
    """Supported intents"""
    GREETING = "greeting"
    FAREWELL = "farewell"
    GET_TIME = "get_time"
    GET_DATE = "get_date"
    GET_WEATHER = "get_weather"
    REMEMBER = "remember"
    RECALL = "recall"
    BOOK_APPOINTMENT = "book_appointment"
    CANCEL_APPOINTMENT = "cancel_appointment"
    GET_INFO = "get_info"
    TRANSLATE = "translate"
    CALCULATE = "calculate"
    SEARCH = "search"
    PLAY_MUSIC = "play_music"
    SET_REMINDER = "set_reminder"
    TELL_JOKE = "tell_joke"
    HELP = "help"
    UNKNOWN = "unknown"


@dataclass
class Entity:
    """Extracted entity from user input"""
    type: str
    value: Any
    start: int
    end: int
    confidence: float = 1.0


@dataclass
class NLUResult:
    """Result of NLU processing"""
    text: str
    language: str
    intent: Intent
    entities: List[Entity] = field(default_factory=list)
    confidence: float = 0.0
    slots: Dict[str, Any] = field(default_factory=dict)


class IntentPatterns:
    """Intent recognition patterns for multiple languages"""
    
    PATTERNS = {
        Intent.GREETING: {
            "en": [
                r"\b(hi|hello|hey|greetings|good\s+(morning|afternoon|evening))\b",
                r"^(what's up|how are you|how do you do)",
            ],
            "hi": [
                r"\b(नमस्ते|नमस्कार|हैलो|हाय|प्रणाम)\b",
                r"(कैसे हो|कैसी हो)",
            ],
            "te": [
                r"\b(నమస్కారం|హలో|హాయ్)\b",
                r"(ఎలా ఉన్నారు|ఎలా ఉన్నావు)",
            ],
            "ta": [
                r"\b(வணக்கம்|ஹலோ|ஹாய்)\b",
                r"(எப்படி இருக்கீங்க|எப்படி இருக்கிறாய்)",
            ],
            "es": [
                r"\b(hola|buenos días|buenas tardes|buenas noches)\b",
                r"(qué tal|cómo estás)",
            ],
        },
        Intent.FAREWELL: {
            "en": [
                r"\b(bye|goodbye|see you|farewell|take care)\b",
                r"(good night|catch you later)",
            ],
            "hi": [
                r"\b(अलविदा|नमस्ते|बाय|टाटा)\b",
                r"(फिर मिलेंगे|चलता हूँ)",
            ],
            "te": [
                r"\b(వెళ్తున్నాను|బై|టాటా)\b",
            ],
            "ta": [
                r"\b(போயிட்டு வர்றேன்|பை|சரி)\b",
            ],
            "es": [
                r"\b(adiós|hasta luego|nos vemos|chao)\b",
            ],
        },
        Intent.GET_TIME: {
            "en": [
                r"\b(what|tell|give).{0,10}(time|clock)\b",
                r"\b(current|now).{0,5}time\b",
                r"what time is it",
            ],
            "hi": [
                r"\b(समय|टाइम|क्या|बजे)\b",
                r"(कितने बजे हैं|टाइम क्या है)",
            ],
            "te": [
                r"\b(సమయం|టైమ్|ఏమిటి)\b",
                r"(ఎంత అయింది|టైమ్ ఏమిటి)",
            ],
            "ta": [
                r"\b(நேரம்|டைம்|என்ன)\b",
                r"(என்ன நேரம்|டைம் என்ன)",
            ],
            "es": [
                r"\b(qué hora|hora actual|tiempo)\b",
            ],
        },
        Intent.REMEMBER: {
            "en": [
                r"\b(remember|save|store|memorize|note)\b",
                r"\bmy\s+\w+\s+is\s+\w+",  # "my name is X" - more specific
            ],
            "hi": [
                r"\b(याद रखो|याद रखना|सेव करो|स्टोर)\b",
                # More specific: requires a value (not "क्या") before "है"
                r"(मेरा|मेरी)\s+\w+\s+(?!क्या)[^\s]+\s+है",
            ],
            "te": [
                r"\b(గుర్తుంచుకో|సేవ్|స్టోర్)\b",
            ],
            "ta": [
                r"\b(நினைவில்|சேவ்|ஸ்டோர்)\b",
            ],
            "es": [
                r"\b(recuerda|guarda|memoriza)\b",
            ],
        },
        Intent.RECALL: {
            "en": [
                r"\b(what|tell me|show me)\s+(is|are|was|were)\s+(my|the)\b",  # "what is my name"
                r"\b(what|whats|what's)\s+(my|the)\b",  # "what's my name"
                r"\b(do you remember|recall|retrieve)\b",
                r"(what was|tell me my)",
            ],
            "hi": [
                # More specific: requires "क्या" (what) in the question
                r"(मेरा|मेरी).+?क्या\s+है",  # "मेरा नाम क्या है" or "मेरा डेट ऑफ बर्थ क्या है"
                r"\b(क्या है|बताओ|याद|रिकॉल)\b",
                r"(क्या था)",  # "what was"
            ],
            "te": [
                r"\b(ఏమిటి|చెప్పు|గుర్తు)\b",
            ],
            "ta": [
                r"\b(என்ன|சொல்லு|நினைவு)\b",
            ],
            "es": [
                r"\b(cuál es|dime|recuerdas)\b",
            ],
        },
        Intent.HELP: {
            "en": [
                r"\b(help|assist|support|what can you do)\b",
            ],
            "hi": [
                r"\b(मदद|हेल्प|सहायता)\b",
            ],
            "te": [
                r"\b(సహాయం|హెల్ప్)\b",
            ],
            "ta": [
                r"\b(உதவி|ஹெல்ப்)\b",
            ],
            "es": [
                r"\b(ayuda|asistencia)\b",
            ],
        },
    }


class EntityExtractor:
    """Extract entities from text"""
    
    @staticmethod
    def extract_key_value_pairs(text: str) -> List[Entity]:
        """Extract key-value pairs like 'my name is Prem' or 'favorite color is blue'"""
        entities = []
        
        # Pattern: <attribute> is/are <value>
        # More specific patterns first, then generic
        patterns = [
            # English patterns
            # "my name is X" or "my favorite color is X"
            (r"(?:my|the)\s+([a-zA-Z]+(?:\s+[a-zA-Z]+)?)\s+(?:is|are|was|were)\s+([^\.,!?\n]+)", "en"),
            # "name is X" (without my/the)
            (r"\b(name|age|color|city|country|email|phone)\b\s+(?:is|are|was|were)\s+([^\.,!?\n]+)", "en"),
            
            # Hindi patterns
            # "मेरा नाम प्रेम है" - my name (is) Prem
            (r"(?:मेरा|मेरी|मेरे)\s+(नाम|उम्र|रंग|शहर|देश|पता)\s+(.+?)\s+है", "hi"),
            # "नाम प्रेम है" - name (is) Prem (without मेरा)
            (r"(नाम|उम्र|रंग|शहर|देश|पता)\s+(.+?)\s+है", "hi"),
            
            # Telugu patterns
            # "నా పేరు X" - my name X
            (r"(?:నా|నాకు)\s+(పేరు|వయస్సు|రంగు|నగరం)\s+(.+?)(?:\s|$)", "te"),
            
            # Tamil patterns
            # "என் பெயர் X" - my name X
            (r"(?:என்|எனது)\s+(பெயர்|வயது|நிறம்|நகரம்)\s+(.+?)(?:\s|$)", "ta"),
        ]
        
        for pattern, lang in patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                key_raw = match.group(1).strip()
                value = match.group(2).strip()
                
                # Skip if value is empty or too short
                if len(value) < 1:
                    continue
                
                # Normalize Hindi/Telugu/Tamil keys to English for storage
                key_mapping = {
                    # Hindi
                    "नाम": "name",
                    "उम्र": "age",
                    "रंग": "color",
                    "शहर": "city",
                    "देश": "country",
                    "पता": "address",
                    # Telugu
                    "పేరు": "name",
                    "వయస్సు": "age",
                    "రంగు": "color",
                    "నగరం": "city",
                    # Tamil
                    "பெயர்": "name",
                    "வயது": "age",
                    "நிறம்": "color",
                    "நகரம்": "city",
                }
                
                # Map known keys or normalize
                if key_raw in key_mapping:
                    key = key_mapping[key_raw]
                else:
                    # Normalize: lowercase and replace spaces with underscores
                    # "favourite colour" -> "favourite_colour"
                    key = key_raw.lower().strip().replace(" ", "_")
                
                entities.append(Entity(
                    type="key_value",
                    value={"key": key, "value": value},
                    start=match.start(),
                    end=match.end(),
                    confidence=0.95
                ))
                break  # Take the first match only to avoid duplicates
        
        return entities
    
    @staticmethod
    def extract_dates(text: str) -> List[Entity]:
        """Extract date entities"""
        entities = []
        
        # Common date patterns
        date_patterns = [
            (r"\b(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})\b", "date"),
            (r"\b(today|tomorrow|yesterday)\b", "relative_date"),
            (r"\b(monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b", "day_of_week"),
            (r"\b(next|last)\s+(week|month|year)\b", "relative_period"),
        ]
        
        for pattern, entity_type in date_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                entities.append(Entity(
                    type=entity_type,
                    value=match.group(0),
                    start=match.start(),
                    end=match.end(),
                    confidence=0.95
                ))
        
        return entities
    
    @staticmethod
    def extract_numbers(text: str) -> List[Entity]:
        """Extract numeric entities"""
        entities = []
        
        # Number patterns
        matches = re.finditer(r"\b\d+(?:\.\d+)?\b", text)
        for match in matches:
            entities.append(Entity(
                type="number",
                value=float(match.group(0)) if '.' in match.group(0) else int(match.group(0)),
                start=match.start(),
                end=match.end(),
                confidence=1.0
            ))
        
        return entities
    
    @staticmethod
    def extract_recall_key(text: str) -> List[Entity]:
        """Extract the key being recalled in questions like 'what is my name'"""
        entities = []
        
        # Patterns for recall questions
        patterns = [
            # English patterns - capture multi-word keys (e.g., "date of birth")
            (r"what(?:'s|\s+is)\s+my\s+([\w\s]+?)(?:\?|$)", "en"),  # "what's my name" or "what is my date of birth"
            (r"what(?:'s|\s+is)\s+the\s+([\w\s]+?)(?:\?|$)", "en"),  # "what's the time"
            (r"tell me my\s+([\w\s]+?)(?:\?|$)", "en"),  # "tell me my name"
            (r"show me my\s+([\w\s]+?)(?:\?|$)", "en"),  # "show me my name"
            (r"when is my\s+([\w\s]+?)(?:\?|$)", "en"),  # "when is my birthday"
            
            # Hindi patterns
            (r"मेरा\s+([\w\s]+?)\s+क्या\s+है", "hi"),  # "मेरा नाम क्या है" or "मेरा डेट ऑफ बर्थ क्या है"
            (r"(नाम|उम्र|रंग|शहर|देश|पता)\s+क्या\s+है", "hi"),  # "नाम क्या है"
            (r"मेरे?\s+([\w\s]+?)(?:\s+क्या|\?|$)", "hi"),  # "मेरे नाम" / "मेरा नाम"
            
            # Telugu patterns
            (r"నా\s+(పేరు|వయస్సు|రంగు|నగరం)\s+ఏమిటి", "te"),  # "నా పేరు ఏమిటి"
            
            # Tamil patterns
            (r"என்\s+(பெயர்|வயது|நிறம்|நகரம்)\s+என்ன", "ta"),  # "என் பெயர் என்ன"
        ]
        
        for pattern, lang in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                key_raw = match.group(1).strip()
                
                # Normalize Hindi/Telugu/Tamil keys to English
                key_mapping = {
                    # Hindi
                    "नाम": "name",
                    "उम्र": "age",
                    "रंग": "color",
                    "शहर": "city",
                    "देश": "country",
                    "पता": "address",
                    # Mixed Hindi-English (transliterated)
                    "डेट ऑफ बर्थ": "date_of_birth",
                    "डेट": "date",
                    "फेवरेट कलर": "favorite_color",
                    "फेवरेट": "favorite",
                    # Telugu
                    "పేరు": "name",
                    "వయస్సు": "age",
                    "రంగు": "color",
                    "నగరం": "city",
                    # Tamil
                    "பெயர்": "name",
                    "வயது": "age",
                    "நிறம்": "color",
                    "நகரம்": "city",
                }
                
                # Map known keys or normalize multi-word keys
                if key_raw in key_mapping:
                    key = key_mapping[key_raw]
                else:
                    # Convert to lowercase and replace spaces with underscores
                    # "date of birth" -> "date_of_birth"
                    key = key_raw.lower().strip().replace(" ", "_")
                
                entities.append(Entity(
                    type="recall_key",
                    value=key,
                    start=match.start(1),
                    end=match.end(1),
                    confidence=0.95
                ))
                break  # Only take first match
        
        return entities
    
    @staticmethod
    def extract_all(text: str) -> List[Entity]:
        """Extract all entity types"""
        entities = []
        entities.extend(EntityExtractor.extract_recall_key(text))  # Check recall first
        entities.extend(EntityExtractor.extract_key_value_pairs(text))
        entities.extend(EntityExtractor.extract_dates(text))
        entities.extend(EntityExtractor.extract_numbers(text))
        return entities


class NLUEngine:
    """Natural Language Understanding Engine"""
    
    def __init__(self):
        self.intent_patterns = IntentPatterns.PATTERNS
        self.entity_extractor = EntityExtractor()
    
    def detect_language(self, text: str) -> str:
        """Detect language from text using character ranges - returns full locale code"""
        # Devanagari (Hindi)
        if any('\u0900' <= c <= '\u097F' for c in text):
            return "hi-IN"
        # Telugu
        if any('\u0C00' <= c <= '\u0C7F' for c in text):
            return "te-IN"
        # Tamil
        if any('\u0B80' <= c <= '\u0BFF' for c in text):
            return "ta-IN"
        # Spanish detection (basic - check for Spanish characters)
        if any(c in 'áéíóúñü¿¡' for c in text.lower()):
            return "es-ES"
        # Default to English
        return "en-US"
    
    def recognize_intent(self, text: str, language: str) -> Tuple[Intent, float]:
        """Recognize intent from text"""
        text_lower = text.lower()
        lang_prefix = language.split("-")[0] if "-" in language else language
        
        best_intent = Intent.UNKNOWN
        best_confidence = 0.0
        
        for intent, lang_patterns in self.intent_patterns.items():
            patterns = lang_patterns.get(lang_prefix, [])
            for pattern in patterns:
                if re.search(pattern, text_lower, re.IGNORECASE):
                    confidence = 0.9  # Base confidence for pattern match
                    if confidence > best_confidence:
                        best_confidence = confidence
                        best_intent = intent
        
        return best_intent, best_confidence
    
    def extract_entities(self, text: str) -> List[Entity]:
        """Extract entities from text"""
        return self.entity_extractor.extract_all(text)
    
    def process(self, text: str, language: Optional[str] = None) -> NLUResult:
        """Process text and return NLU result"""
        # Detect language if not provided
        if not language:
            detected_lang = self.detect_language(text)
            language = f"{detected_lang}-IN" if detected_lang != "en" else "en-US"
        
        # Recognize intent
        intent, confidence = self.recognize_intent(text, language)
        
        # Extract entities
        entities = self.extract_entities(text)
        
        # Build slots from entities
        slots = {}
        for entity in entities:
            if entity.type == "key_value":
                slots[entity.value["key"]] = entity.value["value"]
            elif entity.type == "recall_key":
                slots["key"] = entity.value  # For recall intent
            else:
                if entity.type not in slots:
                    slots[entity.type] = []
                slots[entity.type].append(entity.value)
        
        return NLUResult(
            text=text,
            language=language,
            intent=intent,
            entities=entities,
            confidence=confidence,
            slots=slots
        )


# Global NLU engine instance
nlu_engine = NLUEngine()
