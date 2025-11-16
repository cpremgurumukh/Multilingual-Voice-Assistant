"""
Text-to-Speech Service using Silero TTS
Pure PyTorch, no external dependencies, works great on Windows
"""

import os
import torch
from pathlib import Path
from typing import Optional

# Check if running on CPU or GPU
device = torch.device('cpu')  # Silero works fine on CPU


class SileroTTSService:
    """Text-to-Speech using Silero"""
    
    def __init__(self):
        self.model = None
        self.sample_rate = 48000
        self.speaker = 'en_0'  # Default English speaker
        
        # Language to speaker mapping
        self.speakers = {
            "en-US": "en_0",
            "en-GB": "en_1", 
            "hi-IN": "hindi_0",
            "es-ES": "es_0",
            "te-IN": "en_0",  # Fallback to English
            "ta-IN": "en_0"   # Fallback to English
        }
        
        self._load_model()
    
    def _load_model(self):
        """Load Silero TTS model"""
        try:
            # Load model from torch hub - use correct format
            model, example_text = torch.hub.load(
                repo_or_dir='snakers4/silero-models',
                model='silero_tts',
                language='en',
                speaker='v3_en',
                trust_repo=True
            )
            self.model = model
            self.model.to(device)
            print("✓ Silero TTS model loaded successfully")
        except Exception as e:
            print(f"⚠️  Error loading Silero TTS: {e}")
            print("   TTS will not be available until model is downloaded")
            self.model = None
    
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
            language: Language code
            output_format: Output format (wav, mp3)
            
        Returns:
            Path to audio file or None
        """
        if not text or not text.strip():
            return None
        
        # Lazy load model if not already loaded
        if self.model is None:
            self._load_model()
            if self.model is None:
                return None
        
        try:
            # Create temp directory
            temp_dir = Path("temp/audio")
            temp_dir.mkdir(parents=True, exist_ok=True)
            
            # Generate output path
            import hashlib
            text_hash = hashlib.md5(text.encode()).hexdigest()[:8]
            output_path = temp_dir / f"tts_{text_hash}.wav"
            
            # Get speaker for language
            speaker = self.speakers.get(language, self.speakers["en-US"])
            
            # Synthesize audio
            audio = self.model.apply_tts(
                text=text[:1000],  # Limit length
                speaker=speaker,
                sample_rate=self.sample_rate
            )
            
            # Save to WAV file
            import scipy.io.wavfile as wavfile
            wavfile.write(str(output_path), self.sample_rate, audio)
            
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
            print(f"Error with Silero TTS: {e}")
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
    silero_tts_service = SileroTTSService()
except Exception as e:
    print(f"⚠️  Could not initialize Silero TTS: {e}")
    silero_tts_service = None
