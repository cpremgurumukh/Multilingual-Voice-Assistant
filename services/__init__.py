"""Services module for the voice assistant."""

# Use Silero VAD for voice activity detection
try:
    from services.stt_silero import silero_stt_service
    stt_service = silero_stt_service
except ImportError as e:
    print(f"⚠️  Silero STT service unavailable: {e}")
    stt_service = None

# Use YourTTS for multilingual text-to-speech (supports authentic Hindi, Telugu, Tamil)
try:
    from services.tts_yourtts import yourtts_service
    tts_service = yourtts_service
except ImportError as e:
    print(f"⚠️  YourTTS service unavailable: {e}")
    tts_service = None

# Legacy imports for compatibility
STTService = None
TTSService = None

__all__ = ["stt_service", "STTService", "tts_service", "TTSService"]
