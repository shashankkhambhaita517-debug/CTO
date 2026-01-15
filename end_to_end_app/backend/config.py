"""
Backend configuration
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Application
    app_name: str = "sEMG Pipeline API"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    reload: bool = False
    
    # CORS
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:8000"]
    
    # Database
    database_url: str = "sqlite:///./semg_app.db"
    
    # Storage
    calibration_data_dir: str = "./data/calibration"
    model_storage_dir: str = "./data/models"
    logs_dir: str = "./logs"
    
    # Model
    default_model_path: Optional[str] = None
    model_type: str = "lstm"
    
    # Signal Processing
    sample_rate: int = 1000
    window_size: int = 200
    num_channels: int = 8
    confidence_threshold: float = 0.5
    
    # TTS
    default_tts_provider: str = "gtts"
    google_application_credentials: Optional[str] = None
    azure_speech_key: Optional[str] = None
    azure_speech_region: Optional[str] = None
    coqui_model_name: str = "tts_models/en/ljspeech/tacotron2-DDC"
    
    # Recording
    default_device_port: Optional[str] = None
    recording_buffer_size: int = 100
    
    # Performance
    max_concurrent_sessions: int = 10
    worker_threads: int = 4
    
    # Logging
    log_level: str = "INFO"
    enable_performance_monitoring: bool = True
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
