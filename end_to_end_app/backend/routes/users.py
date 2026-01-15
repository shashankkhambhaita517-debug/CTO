"""
User management API routes
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/users", tags=["users"])

users_db: Dict[str, Dict[str, Any]] = {}
preferences_db: Dict[str, Dict[str, Any]] = {}


class UserCreate(BaseModel):
    user_id: str
    username: str
    email: Optional[str] = None


class UserResponse(BaseModel):
    user_id: str
    username: str
    email: Optional[str]
    created_at: datetime
    is_active: bool


class UserPreferencesUpdate(BaseModel):
    tts_provider: Optional[str] = None
    voice_name: Optional[str] = None
    language: Optional[str] = None
    speaking_rate: Optional[float] = None
    pitch: Optional[float] = None
    volume_gain_db: Optional[float] = None
    confidence_threshold: Optional[float] = None
    auto_speak: Optional[bool] = None


class UserPreferencesResponse(BaseModel):
    user_id: str
    tts_provider: str
    voice_name: Optional[str]
    language: str
    speaking_rate: float
    pitch: float
    volume_gain_db: float
    confidence_threshold: float
    auto_speak: bool


@router.post("/", response_model=UserResponse)
async def create_user(user: UserCreate):
    """Create a new user"""
    if user.user_id in users_db:
        raise HTTPException(status_code=400, detail="User already exists")
    
    user_data = {
        "user_id": user.user_id,
        "username": user.username,
        "email": user.email,
        "created_at": datetime.now(),
        "is_active": True,
    }
    
    users_db[user.user_id] = user_data
    
    preferences_db[user.user_id] = {
        "user_id": user.user_id,
        "tts_provider": "gtts",
        "voice_name": None,
        "language": "en-US",
        "speaking_rate": 1.0,
        "pitch": 0.0,
        "volume_gain_db": 0.0,
        "confidence_threshold": 0.5,
        "auto_speak": True,
    }
    
    logger.info(f"Created user: {user.user_id}")
    return UserResponse(**user_data)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: str):
    """Get user by ID"""
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    return UserResponse(**users_db[user_id])


@router.get("/", response_model=List[UserResponse])
async def list_users():
    """List all users"""
    return [UserResponse(**user) for user in users_db.values()]


@router.delete("/{user_id}")
async def delete_user(user_id: str):
    """Delete a user"""
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    del users_db[user_id]
    if user_id in preferences_db:
        del preferences_db[user_id]
    
    logger.info(f"Deleted user: {user_id}")
    return {"success": True, "message": f"User {user_id} deleted"}


@router.get("/{user_id}/preferences", response_model=UserPreferencesResponse)
async def get_user_preferences(user_id: str):
    """Get user preferences"""
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    if user_id not in preferences_db:
        raise HTTPException(status_code=404, detail="Preferences not found")
    
    return UserPreferencesResponse(**preferences_db[user_id])


@router.put("/{user_id}/preferences", response_model=UserPreferencesResponse)
async def update_user_preferences(user_id: str, preferences: UserPreferencesUpdate):
    """Update user preferences"""
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    if user_id not in preferences_db:
        preferences_db[user_id] = {
            "user_id": user_id,
            "tts_provider": "gtts",
            "voice_name": None,
            "language": "en-US",
            "speaking_rate": 1.0,
            "pitch": 0.0,
            "volume_gain_db": 0.0,
            "confidence_threshold": 0.5,
            "auto_speak": True,
        }
    
    current_prefs = preferences_db[user_id]
    
    update_data = preferences.model_dump(exclude_unset=True)
    current_prefs.update(update_data)
    
    logger.info(f"Updated preferences for user: {user_id}")
    return UserPreferencesResponse(**current_prefs)
