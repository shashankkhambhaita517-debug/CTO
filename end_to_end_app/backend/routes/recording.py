"""
Recording API routes
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any
import logging

from ..services.recording_service import RecordingService, SensorConfig, RecordingStatus
from ..config import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/recording", tags=["recording"])

recording_service = RecordingService(
    config=SensorConfig(
        num_channels=settings.num_channels,
        sample_rate=settings.sample_rate,
        buffer_size=settings.recording_buffer_size,
        device_port=settings.default_device_port,
    )
)


class StartRecordingRequest(BaseModel):
    session_id: str
    device_port: Optional[str] = None
    num_channels: Optional[int] = None
    sample_rate: Optional[int] = None


class StartRecordingResponse(BaseModel):
    success: bool
    session_id: str
    message: str


class StopRecordingResponse(BaseModel):
    session_id: Optional[str]
    samples_recorded: int
    duration_seconds: float
    sample_rate: int
    channels: int


class RecordingStatusResponse(BaseModel):
    status: str
    session_id: Optional[str]
    samples_recorded: int
    duration_seconds: float
    sample_rate: int
    channels: int
    is_connected: bool


@router.post("/start", response_model=StartRecordingResponse)
async def start_recording(request: StartRecordingRequest):
    """Start a new recording session"""
    try:
        if request.device_port or request.num_channels or request.sample_rate:
            config = SensorConfig(
                num_channels=request.num_channels or settings.num_channels,
                sample_rate=request.sample_rate or settings.sample_rate,
                buffer_size=settings.recording_buffer_size,
                device_port=request.device_port or settings.default_device_port,
            )
            
            global recording_service
            recording_service = RecordingService(config=config)
            await recording_service.initialize()
        
        success = await recording_service.start_recording(request.session_id)
        
        if not success:
            raise HTTPException(
                status_code=400, 
                detail="Failed to start recording"
            )
        
        return StartRecordingResponse(
            success=True,
            session_id=request.session_id,
            message="Recording started successfully"
        )
    
    except Exception as e:
        logger.error(f"Error starting recording: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/stop", response_model=StopRecordingResponse)
async def stop_recording():
    """Stop the current recording session"""
    try:
        session_info = await recording_service.stop_recording()
        
        if not session_info:
            raise HTTPException(
                status_code=400, 
                detail="No active recording session"
            )
        
        return StopRecordingResponse(**session_info)
    
    except Exception as e:
        logger.error(f"Error stopping recording: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/pause")
async def pause_recording():
    """Pause the current recording"""
    try:
        await recording_service.pause_recording()
        return {"success": True, "message": "Recording paused"}
    except Exception as e:
        logger.error(f"Error pausing recording: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/resume")
async def resume_recording():
    """Resume a paused recording"""
    try:
        await recording_service.resume_recording()
        return {"success": True, "message": "Recording resumed"}
    except Exception as e:
        logger.error(f"Error resuming recording: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status", response_model=RecordingStatusResponse)
async def get_recording_status():
    """Get current recording status"""
    try:
        status = recording_service.get_status()
        return RecordingStatusResponse(**status)
    except Exception as e:
        logger.error(f"Error getting status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/initialize")
async def initialize_hardware():
    """Initialize hardware connection"""
    try:
        success = await recording_service.initialize()
        
        if not success:
            raise HTTPException(
                status_code=500, 
                detail="Failed to initialize hardware"
            )
        
        return {
            "success": True, 
            "message": "Hardware initialized",
            "is_connected": recording_service.hardware.is_ready()
        }
    except Exception as e:
        logger.error(f"Error initializing hardware: {e}")
        raise HTTPException(status_code=500, detail=str(e))
