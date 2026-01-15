"""
Calibration API routes
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import numpy as np
import logging

from ..services.calibration_service import CalibrationService, CalibrationProfile
from ..config import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/calibration", tags=["calibration"])

calibration_service = CalibrationService(storage_dir=settings.calibration_data_dir)


class StartCalibrationRequest(BaseModel):
    user_id: str
    labels: List[str]


class StartCalibrationResponse(BaseModel):
    session_id: str
    user_id: str
    labels: List[str]
    total_labels: int


class CollectSampleRequest(BaseModel):
    session_id: str
    signal_data: List[List[float]]
    label: str


class CollectSampleResponse(BaseModel):
    session_id: str
    samples_collected: int
    current_label: str


class CalibrationProfileResponse(BaseModel):
    user_id: str
    created_at: float
    updated_at: float
    num_samples: int
    labels: List[str]
    model_path: Optional[str]
    accuracy: Optional[float]


@router.post("/start", response_model=StartCalibrationResponse)
async def start_calibration(request: StartCalibrationRequest):
    """Start a new calibration session"""
    try:
        if not request.labels:
            raise HTTPException(
                status_code=400, 
                detail="Labels list cannot be empty"
            )
        
        result = await calibration_service.start_calibration(
            request.user_id, request.labels
        )
        
        return StartCalibrationResponse(**result)
    
    except Exception as e:
        logger.error(f"Error starting calibration: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/collect-sample", response_model=CollectSampleResponse)
async def collect_sample(request: CollectSampleRequest):
    """Collect a calibration sample"""
    try:
        signal_array = np.array(request.signal_data)
        
        if signal_array.ndim != 2:
            raise HTTPException(
                status_code=400,
                detail="Signal data must be 2D array (samples x channels)"
            )
        
        result = await calibration_service.collect_sample(
            request.session_id, signal_array, request.label
        )
        
        return CollectSampleResponse(**result)
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error collecting sample: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/finalize", response_model=CalibrationProfileResponse)
async def finalize_calibration(session_id: str):
    """Finalize calibration and create user profile"""
    try:
        profile = await calibration_service.finalize_calibration(session_id)
        
        return CalibrationProfileResponse(
            user_id=profile.user_id,
            created_at=profile.created_at,
            updated_at=profile.updated_at,
            num_samples=profile.num_samples,
            labels=profile.labels,
            model_path=profile.model_path,
            accuracy=profile.accuracy,
        )
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error finalizing calibration: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/profile/{user_id}", response_model=CalibrationProfileResponse)
async def get_calibration_profile(user_id: str):
    """Get calibration profile for a user"""
    profile = calibration_service.get_profile(user_id)
    
    if profile is None:
        raise HTTPException(
            status_code=404, 
            detail=f"No calibration profile found for user {user_id}"
        )
    
    return CalibrationProfileResponse(
        user_id=profile.user_id,
        created_at=profile.created_at,
        updated_at=profile.updated_at,
        num_samples=profile.num_samples,
        labels=profile.labels,
        model_path=profile.model_path,
        accuracy=profile.accuracy,
    )


@router.get("/profiles", response_model=List[CalibrationProfileResponse])
async def list_calibration_profiles():
    """List all calibration profiles"""
    profiles = calibration_service.list_profiles()
    
    return [
        CalibrationProfileResponse(
            user_id=p.user_id,
            created_at=p.created_at,
            updated_at=p.updated_at,
            num_samples=p.num_samples,
            labels=p.labels,
            model_path=p.model_path,
            accuracy=p.accuracy,
        )
        for p in profiles
    ]


@router.delete("/profile/{user_id}")
async def delete_calibration_profile(user_id: str):
    """Delete a user's calibration profile"""
    success = calibration_service.delete_profile(user_id)
    
    if not success:
        raise HTTPException(
            status_code=404, 
            detail=f"No calibration profile found for user {user_id}"
        )
    
    return {
        "success": True, 
        "message": f"Calibration profile for user {user_id} deleted"
    }


@router.get("/session/{session_id}")
async def get_session_status(session_id: str):
    """Get status of a calibration session"""
    status = calibration_service.get_session_status(session_id)
    
    if status is None:
        raise HTTPException(
            status_code=404, 
            detail=f"Session {session_id} not found"
        )
    
    return status
