"""
Multilingual Text-to-Speech using Piper TTS
Supports: English, Hindi, Tamil, Telugu
100% offline, no external dependencies
"""

import os
from pathlib import Path
from typing import Optional

try:
    from piper import PiperVoice
    PIPER_AVAILABLE = True
except ImportError:
    PIPER_AVAILABLE = False
    print("⚠️  Piper TTS not installed. Run: pip install piper-tts")

try:
    from langdetect import detect
    LANGDETECT_AVAILABLE = True
except ImportError:
    LANGDETECT_AVAILABLE = False
    print("⚠️  langdetect not installed. Run: pip install langdetect")


class PiperTTSService:
    """Multilingual TTS using Piper"""
    
    def __init__(self):
        self.models_dir = Path("models/piper")
        self.voices = {}
        
        # Model paths for each language
        self.piper_models = {
            "en": self.models_dir / "en_US-amy-low.onnx",
            "hi": self.models_dir / "hi_IN-sharma-low.onnx",
            "ta": self.models_dir / "ta_IN-vasanthi-low.onnx",
            "te": self.models_dir / "te_IN-ramya-low.onnx",
        }
        
        # Language code mapping (full code to short code)
        self.lang_map = {
            "en-US": "en",
            "en-GB": "en",
            "hi-IN": "hi",
            "ta-IN": "ta",
            "te-IN": "te",
            "es-ES": "en",  # Fallback to English for unsupported languages
        }
        
        self.available = PIPER_AVAILABLE
        if not PIPER_AVAILABLE:
            print("⚠️  Piper TTS not available")
            return
        
        # Check which models are available
        self._check_models()
    
    def _check_models(self):
        """Check which voice models are downloaded"""
        available_models = []
        missing_models = []
        
        for lang, model_path in self.piper_models.items():
            if model_path.exists():
                available_models.append(lang)
            else:
                missing_models.append(lang)
        
        if available_models:
            print(f"✓ Piper TTS ready for languages: {', '.join(available_models)}")
        
        if missing_models:
            print(f"⚠️  Missing Piper models for: {', '.join(missing_models)}")
            print(f"   Download from: https://huggingface.co/rhasspy/piper-voices")
            print(f"   Place in: {self.models_dir}/")
    
    def _load_voice(self, language: str):
        """Load Piper voice for language (lazy loading)"""
        if language not in self.voices:
            model_path = self.piper_models.get(language)
            
            if not model_path or not model_path.exists():
                print(f"⚠️  Model not found for {language}: {model_path}")
                return None
            
            try:
                print(f"🔊 Loading Piper TTS model for: {language}")
                self.voices[language] = PiperVoice.load(str(model_path))
                print(f"✓ Loaded {language} voice")
            except Exception as e:
                print(f"Error loading Piper model for {language}: {e}")
                return None
        
        return self.voices.get(language)
    
    def _detect_language(self, text: str) -> str:
        """Auto-detect language from text"""
        if not LANGDETECT_AVAILABLE:
            return "en"
        
        try:
            detected = detect(text)
            
            # Map detected language to supported language
            if detected.startswith("en"):
                return "en"
            elif detected.startswith("hi"):
                return "hi"
            elif detected.startswith("ta"):
                return "ta"
            elif detected.startswith("te"):
                return "te"
            else:
                return "en"  # Fallback to English
        except:
            return "en"
    
    def synthesize(
        self,
        text: str,
        language: str = "en-US",
        output_format: str = "wav"
    ) -> Optional[str]:
        """
        Synthesize text to speech
        
        Args:
            text: Text to synthesize
            language: Language code (en-US, hi-IN, ta-IN, te-IN)
            output_format: Output format (wav, mp3)
            
        Returns:
            Path to audio file or None
        """
        if not self.available or not text or not text.strip():
            return None
        
        # Convert full language code to short code
        lang_code = self.lang_map.get(language, "en")
        
        # Auto-detect language if not sure
        if lang_code == "en" and LANGDETECT_AVAILABLE:
            detected = self._detect_language(text)
            if detected != "en":
                lang_code = detected
                print(f"🗣 Auto-detected language: {lang_code}")
        
        # Load voice for this language
        voice = self._load_voice(lang_code)
        if not voice:
            # Fallback to English
            print(f"⚠️  Falling back to English voice")
            lang_code = "en"
            voice = self._load_voice("en")
            
            if not voice:
                print("❌ No TTS voice available")
                return None
        
        try:
            # Create temp directory
            temp_dir = Path("temp/audio")
            temp_dir.mkdir(parents=True, exist_ok=True)
            
            # Generate output path
            import hashlib
            text_hash = hashlib.md5(text.encode()).hexdigest()[:8]
            output_path = temp_dir / f"tts_{lang_code}_{text_hash}.wav"
            
            # Synthesize audio
            with open(str(output_path), "wb") as f:
                voice.synthesize(text, f)
            
            print(f"✓ Generated {lang_code} speech: {output_path.name}")
            
            # Convert to MP3 if requested and ffmpeg available
            if output_format == "mp3":
                mp3_path = output_path.with_suffix(".mp3")
                try:
                    import subprocess
                    subprocess.run(
                        [
                            "ffmpeg", "-i", str(output_path),
                            "-codec:a", "libmp3lame",
                            "-b:a", "128k",
                            str(mp3_path),
                            "-y", "-loglevel", "error"
                        ],
                        capture_output=True,
                        timeout=10
                    )
                    if mp3_path.exists():
                        os.remove(output_path)
                        return str(mp3_path)
                except:
                    pass  # Fall back to WAV
            
            return str(output_path)
            
        except Exception as e:
            print(f"Error with Piper TTS: {e}")
            return None
    
    def synthesize_to_ogg(
        self,
        text: str,
        language: str = "en-US"
    ) -> Optional[str]:
        """Synthesize to OGG format (for Telegram)"""
        wav_path = self.synthesize(text, language, "wav")
        if not wav_path:
            return None
        
        ogg_path = Path(wav_path).with_suffix(".ogg")
        
        try:
            import subprocess
            subprocess.run(
                [
                    "ffmpeg", "-i", wav_path,
                    "-c:a", "libopus",
                    "-b:a", "64k",
                    str(ogg_path),
                    "-y", "-loglevel", "error"
                ],
                capture_output=True,
                timeout=10
            )
            
            if ogg_path.exists():
                os.remove(wav_path)
                return str(ogg_path)
        except:
            pass
        
        return wav_path


# Global instance
try:
    piper_tts_service = PiperTTSService() if PIPER_AVAILABLE else None
except Exception as e:
    print(f"⚠️  Could not initialize Piper TTS: {e}")
    piper_tts_service = None
