"""
Database models for user profiles and configurations
"""

from typing import Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field


class UserProfile(BaseModel):
    user_id: str
    username: str
    email: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    is_active: bool = True


class UserPreferences(BaseModel):
    user_id: str
    tts_provider: str = "gtts"
    voice_name: Optional[str] = None
    language: str = "en-US"
    speaking_rate: float = 1.0
    pitch: float = 0.0
    volume_gain_db: float = 0.0
    confidence_threshold: float = 0.5
    auto_speak: bool = True


class SensorConfiguration(BaseModel):
    user_id: str
    num_channels: int = 8
    sample_rate: int = 1000
    buffer_size: int = 100
    device_port: Optional[str] = None
    gain: float = 1.0
    channel_mapping: Optional[Dict[int, str]] = None


class InferenceSession(BaseModel):
    session_id: str
    user_id: str
    started_at: datetime
    ended_at: Optional[datetime] = None
    samples_processed: int = 0
    words_predicted: int = 0
    average_confidence: float = 0.0
    average_latency_ms: float = 0.0
    model_path: Optional[str] = None


class CalibrationSession(BaseModel):
    session_id: str
    user_id: str
    started_at: datetime
    completed_at: Optional[datetime] = None
    labels: list[str]
    samples_collected: int = 0
    status: str = "active"


class InferenceLog(BaseModel):
    log_id: str
    session_id: str
    user_id: str
    timestamp: datetime = Field(default_factory=datetime.now)
    predicted_text: str
    confidence: float
    latency_ms: float
    features: Optional[Dict[str, Any]] = None


class SystemConfig(BaseModel):
    config_id: str = "default"
    default_model_path: Optional[str] = None
    max_concurrent_sessions: int = 10
    enable_logging: bool = True
    log_level: str = "INFO"
    enable_performance_monitoring: bool = True
