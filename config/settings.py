"""
Configuration management for the Multi-Channel Voice Assistant.
Supports environment variables and configuration files.
"""

import os
from typing import Optional, List
from pydantic_settings import BaseSettings
from pydantic import Field


class OllamaConfig(BaseSettings):
    """Ollama LLM configuration"""
    base_url: str = Field(default="http://localhost:11434", env="OLLAMA_BASE")
    default_model: str = Field(default="llama3", env="OLLAMA_MODEL")
    timeout: int = Field(default=60, env="OLLAMA_TIMEOUT")
    temperature: float = Field(default=0.7, env="OLLAMA_TEMPERATURE")


class WhisperConfig(BaseSettings):
    """Whisper STT configuration"""
    cpp_bin: Optional[str] = Field(default=None, env="WHISPER_CPP_BIN")
    cpp_model: Optional[str] = Field(default=None, env="WHISPER_CPP_MODEL")
    fallback_model: str = Field(default="small", env="FALLBACK_WHISPER_SIZE")
    device: str = Field(default="cpu", env="WHISPER_DEVICE")
    compute_type: str = Field(default="int8_float32", env="WHISPER_COMPUTE_TYPE")


class TTSConfig(BaseSettings):
    """Text-to-Speech configuration"""
    provider: str = Field(default="coqui", env="TTS_PROVIDER")  # coqui, browser
    coqui_model: str = Field(default="tts_models/en/vctk/vits", env="TTS_MODEL")
    multilingual_model: Optional[str] = Field(
        default="tts_models/multilingual/multi-dataset/xtts_v2", 
        env="TTS_MULTILINGUAL_MODEL"
    )


class TelegramConfig(BaseSettings):
    """Telegram bot configuration"""
    bot_token: str = Field(default="8551717919:AAHZRB0YjmUvNIeV3PTYKK-vDV5QqFcVsEA", env="TELEGRAM_BOT_TOKEN")
    enabled: bool = Field(default=True, env="TELEGRAM_ENABLED")
    webhook_url: Optional[str] = Field(default=None, env="TELEGRAM_WEBHOOK_URL")
    use_webhook: bool = Field(default=False, env="TELEGRAM_USE_WEBHOOK")


class FacebookConfig(BaseSettings):
    """Facebook Messenger configuration"""
    page_access_token: str = Field(default="", env="FB_PAGE_ACCESS_TOKEN")
    verify_token: str = Field(default="my_voice_bot_verify_token", env="FB_VERIFY_TOKEN")
    app_secret: str = Field(default="", env="FB_APP_SECRET")
    enabled: bool = Field(default=False, env="FB_ENABLED")


class WebConfig(BaseSettings):
    """Web channel configuration"""
    enabled: bool = Field(default=True, env="WEB_ENABLED")
    host: str = Field(default="0.0.0.0", env="WEB_HOST")
    port: int = Field(default=8000, env="WEB_PORT")
    cors_origins: List[str] = Field(default=["*"], env="WEB_CORS_ORIGINS")


class DatabaseConfig(BaseSettings):
    """Database configuration for conversation storage"""
    type: str = Field(default="json", env="DB_TYPE")  # json, sqlite, postgres
    memory_file: str = Field(default="memory_store.json", env="MEMORY_FILE")
    conversation_file: str = Field(default="conversations.json", env="CONVERSATION_FILE")
    sqlite_path: Optional[str] = Field(default="assistant.db", env="SQLITE_PATH")


class LanguageConfig(BaseSettings):
    """Supported languages configuration"""
    supported_languages: List[str] = Field(
        default=["en-US", "hi-IN", "te-IN", "ta-IN", "es-ES"],
        env="SUPPORTED_LANGUAGES"
    )
    default_language: str = Field(default="en-US", env="DEFAULT_LANGUAGE")


class SecurityConfig(BaseSettings):
    """Security and API keys"""
    secret_key: str = Field(default="your-secret-key-change-in-production", env="SECRET_KEY")
    api_key_enabled: bool = Field(default=False, env="API_KEY_ENABLED")
    allowed_ips: List[str] = Field(default=["*"], env="ALLOWED_IPS")


class Settings(BaseSettings):
    """Main application settings"""
    app_name: str = "Multi-Channel Voice Assistant"
    version: str = "2.0.0"
    environment: str = Field(default="development", env="ENVIRONMENT")
    debug: bool = Field(default=True, env="DEBUG")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    
    # Sub-configurations
    ollama: OllamaConfig = Field(default_factory=OllamaConfig)
    whisper: WhisperConfig = Field(default_factory=WhisperConfig)
    tts: TTSConfig = Field(default_factory=TTSConfig)
    telegram: TelegramConfig = Field(default_factory=TelegramConfig)
    facebook: FacebookConfig = Field(default_factory=FacebookConfig)
    web: WebConfig = Field(default_factory=WebConfig)
    database: DatabaseConfig = Field(default_factory=DatabaseConfig)
    language: LanguageConfig = Field(default_factory=LanguageConfig)
    security: SecurityConfig = Field(default_factory=SecurityConfig)
    
    # Temporary directories
    temp_dir: str = Field(default="./tmp_files", env="TEMP_DIR")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()
