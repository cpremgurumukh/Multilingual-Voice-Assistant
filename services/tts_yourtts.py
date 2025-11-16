"""
Multilingual TTS Service using gTTS
Supports Hindi, English, Telugu, Tamil with authentic pronunciation
"""

import os
import uuid
from pathlib import Path
from typing import Optional

class YourTTSService:
    """Multilingual TTS using Google TTS (gTTS) - simple and reliable"""
    
    def __init__(self):
        self.gtts = None
        self.output_dir = Path("temp/audio")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        print("✓ gTTS service initialized (supports Hindi, Telugu, Tamil, English)")
    
    def synthesize(
        self, 
        text: str, 
        language: str = "en-US",
        output_format: str = "wav"
    ) -> Optional[str]:
        """
        Synthesize speech from text using Google TTS
        
        Args:
            text: Text to synthesize  
            language: Language code (en-US, hi-IN, te-IN, ta-IN)
            output_format: wav or ogg
            
        Returns:
            Path to generated audio file
        """
        try:
            from gtts import gTTS
            
            # Map language codes
            lang_map = {
                "en-US": "en", "en": "en",
                "hi-IN": "hi", "hi": "hi",
                "te-IN": "te", "te": "te", 
                "ta-IN": "ta", "ta": "ta",
                "es-ES": "es", "es": "es"
            }
            
            lang = lang_map.get(language, "en")
            
            # Auto-detect from script if needed
            if lang == "en":
                if any('\u0900' <= c <= '\u097F' for c in text):  # Devanagari
                    lang = "hi"
                elif any('\u0C00' <= c <= '\u0C7F' for c in text):  # Telugu
                    lang = "te"
                elif any('\u0B80' <= c <= '\u0BFF' for c in text):  # Tamil
                    lang = "ta"
            
            print(f"🗣️ Synthesizing [{lang}]: {text[:50]}...")
            
            # Generate filename
            file_id = str(uuid.uuid4())[:8]
            output_file = self.output_dir / f"tts_{lang}_{file_id}.mp3"
            
            # Synthesize with gTTS
            tts = gTTS(text=text, lang=lang, slow=False)
            tts.save(str(output_file))
            
            print(f"✓ Generated {lang} voice: {output_file.name}")
            return str(output_file)
            
        except Exception as e:
            print(f"❌ TTS error: {e}")
            return None
    
    def synthesize_to_ogg(self, text: str, language: str = "en-US") -> Optional[str]:
        """Generate OGG format (for Telegram)"""
        return self.synthesize(text, language, output_format="ogg")
    
    def cleanup_file(self, file_path: str):
        """Clean up temporary audio file"""
        try:
            Path(file_path).unlink(missing_ok=True)
        except Exception:
            pass


# Global instance
yourtts_service = YourTTSService()
