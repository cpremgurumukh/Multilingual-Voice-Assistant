"""
Audio processing utilities
"""

import os
import subprocess
import uuid
from pathlib import Path
from typing import Optional

from config import settings


class AudioProcessor:
    """Audio processing utilities"""
    
    def __init__(self):
        self.temp_dir = Path(settings.temp_dir)
        self.temp_dir.mkdir(parents=True, exist_ok=True)
    
    def convert_to_wav(
        self, 
        input_path: str, 
        output_path: Optional[str] = None,
        sample_rate: int = 16000,
        channels: int = 1
    ) -> str:
        """
        Convert audio file to WAV format
        
        Args:
            input_path: Path to input audio file
            output_path: Path to output WAV file (auto-generated if None)
            sample_rate: Target sample rate (default: 16000 Hz)
            channels: Number of channels (default: 1 for mono)
        
        Returns:
            Path to output WAV file
        """
        if output_path is None:
            output_path = str(self.temp_dir / f"{uuid.uuid4().hex}.wav")
        
        cmd = [
            "ffmpeg", "-y",
            "-i", input_path,
            "-ar", str(sample_rate),
            "-ac", str(channels),
            output_path
        ]
        
        try:
            subprocess.run(cmd, check=True, capture_output=True)
            return output_path
        except subprocess.CalledProcessError as e:
            raise Exception(f"Failed to convert audio: {e.stderr.decode()}")
    
    def convert_to_ogg(
        self, 
        input_path: str, 
        output_path: Optional[str] = None,
        bitrate: str = "64k"
    ) -> str:
        """
        Convert audio file to OGG Opus format
        
        Args:
            input_path: Path to input audio file
            output_path: Path to output OGG file (auto-generated if None)
            bitrate: Audio bitrate (default: 64k)
        
        Returns:
            Path to output OGG file
        """
        if output_path is None:
            output_path = str(self.temp_dir / f"{uuid.uuid4().hex}.ogg")
        
        cmd = [
            "ffmpeg", "-y",
            "-i", input_path,
            "-c:a", "libopus",
            "-b:a", bitrate,
            output_path
        ]
        
        try:
            subprocess.run(cmd, check=True, capture_output=True)
            return output_path
        except subprocess.CalledProcessError as e:
            raise Exception(f"Failed to convert to OGG: {e.stderr.decode()}")
    
    def convert_to_mp3(
        self, 
        input_path: str, 
        output_path: Optional[str] = None,
        bitrate: str = "128k"
    ) -> str:
        """Convert audio file to MP3 format"""
        if output_path is None:
            output_path = str(self.temp_dir / f"{uuid.uuid4().hex}.mp3")
        
        cmd = [
            "ffmpeg", "-y",
            "-i", input_path,
            "-c:a", "libmp3lame",
            "-b:a", bitrate,
            output_path
        ]
        
        try:
            subprocess.run(cmd, check=True, capture_output=True)
            return output_path
        except subprocess.CalledProcessError as e:
            raise Exception(f"Failed to convert to MP3: {e.stderr.decode()}")
    
    def get_audio_duration(self, audio_path: str) -> float:
        """Get audio file duration in seconds"""
        cmd = [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            audio_path
        ]
        
        try:
            result = subprocess.run(cmd, check=True, capture_output=True, text=True)
            return float(result.stdout.strip())
        except Exception:
            return 0.0
    
    def cleanup_file(self, file_path: str):
        """Safely remove a file"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
        except Exception as e:
            print(f"Error cleaning up file {file_path}: {e}")


# Global audio processor instance
audio_processor = AudioProcessor()
