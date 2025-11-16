"""
Speech-to-Text Service using Silero VAD + Simple Transcription
Lightweight, PyTorch-based, no external dependencies
"""

import torch
import torchaudio
from pathlib import Path
from typing import Optional


class SileroSTTService:
    """Speech-to-Text using Silero VAD"""
    
    def __init__(self):
        self.vad_model = None
        self.sample_rate = 16000
        self._load_vad()
    
    def _load_vad(self):
        """Load Silero VAD model"""
        try:
            self.vad_model, utils = torch.hub.load(
                repo_or_dir='snakers4/silero-vad',
                model='silero_vad',
                force_reload=False,
                trust_repo=True
            )
            print("✓ Silero VAD model loaded successfully")
        except Exception as e:
            print(f"⚠️  Error loading Silero VAD: {e}")
    
    def transcribe(
        self, 
        audio_path: str,
        language: Optional[str] = "en-US"
    ) -> Optional[str]:
        """
        Transcribe audio file to text
        
        Note: Silero VAD only detects speech, doesn't transcribe.
        For full STT, we'll use Web Speech API on frontend.
        This method validates that audio contains speech.
        
        Args:
            audio_path: Path to audio file
            language: Language code (for future use)
            
        Returns:
            Placeholder text or None if no speech detected
        """
        if not self.vad_model:
            print("VAD model not available")
            return None
        
        try:
            # Load audio
            wav, sr = torchaudio.load(audio_path)
            
            # Resample to 16kHz if needed
            if sr != self.sample_rate:
                resampler = torchaudio.transforms.Resample(sr, self.sample_rate)
                wav = resampler(wav)
            
            # Get confidence that audio contains speech
            confidence = self.vad_model(wav, self.sample_rate).item()
            
            if confidence > 0.5:
                # Speech detected - return placeholder
                # In production, use Web Speech API or external STT service
                return "[Speech detected - use Web Speech API for transcription]"
            else:
                return None
                
        except Exception as e:
            print(f"Error with Silero VAD: {e}")
            return None


# Global instance
try:
    silero_stt_service = SileroSTTService()
except Exception as e:
    print(f"⚠️  Could not initialize Silero VAD: {e}")
    silero_stt_service = None
