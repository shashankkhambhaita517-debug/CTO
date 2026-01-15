"""
Inference API routes
"""

from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any
import numpy as np
import logging
import json

from ..services.inference_service import InferenceService, InferenceResult
from ..services.tts_service import TTSService, TTSConfig, TTSProvider
from ..config import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/inference", tags=["inference"])

inference_service = InferenceService(
    model_path=settings.default_model_path,
    sample_rate=settings.sample_rate,
    window_size=settings.window_size,
    confidence_threshold=settings.confidence_threshold,
)

tts_service = TTSService()


class ProcessRequest(BaseModel):
    signal_data: list[list[float]]
    user_id: Optional[str] = None
    speak_output: bool = False
    tts_config: Optional[Dict[str, Any]] = None


class ProcessResponse(BaseModel):
    text: str
    confidence: float
    latency_ms: float
    features: Optional[Dict[str, Any]] = None
    audio_available: bool = False


class PerformanceStatsResponse(BaseModel):
    mean_latency_ms: float
    median_latency_ms: float
    p95_latency_ms: float
    p99_latency_ms: float


@router.post("/process", response_model=ProcessResponse)
async def process_signal(request: ProcessRequest):
    """Process a batch of sEMG signal data"""
    try:
        signal_array = np.array(request.signal_data)
        
        if signal_array.ndim != 2:
            raise HTTPException(
                status_code=400, 
                detail="Signal data must be 2D array (samples x channels)"
            )
        
        result = await inference_service.process_signal_batch(signal_array)
        
        if result is None:
            raise HTTPException(
                status_code=400, 
                detail="Insufficient data or low confidence"
            )
        
        audio_available = False
        if request.speak_output and result.text:
            try:
                tts_config = TTSConfig(**request.tts_config) if request.tts_config else TTSConfig()
                await tts_service.synthesize_speech(result.text, tts_config)
                audio_available = True
            except Exception as e:
                logger.error(f"TTS failed: {e}")
        
        return ProcessResponse(
            text=result.text,
            confidence=result.confidence,
            latency_ms=result.latency_ms,
            features=result.features,
            audio_available=audio_available,
        )
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Processing error: {e}")
        raise HTTPException(status_code=500, detail="Internal processing error")


@router.get("/performance", response_model=PerformanceStatsResponse)
async def get_performance_stats():
    """Get inference performance statistics"""
    stats = inference_service.get_performance_stats()
    return PerformanceStatsResponse(**stats)


@router.post("/model/load")
async def load_model(model_path: str):
    """Load or reload inference model"""
    try:
        inference_service.load_model(model_path)
        return {
            "success": True, 
            "message": f"Model loaded from {model_path}",
            "is_loaded": inference_service.is_model_loaded()
        }
    except Exception as e:
        logger.error(f"Model loading error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/model/status")
async def get_model_status():
    """Get current model status"""
    return {
        "is_loaded": inference_service.is_model_loaded(),
        "model_path": settings.default_model_path,
    }


@router.websocket("/stream")
async def websocket_inference(websocket: WebSocket):
    """WebSocket endpoint for real-time inference streaming"""
    await websocket.accept()
    logger.info("WebSocket connection established")
    
    try:
        while True:
            data = await websocket.receive_text()
            
            payload = json.loads(data)
            signal_data = np.array(payload.get("signal_data", []))
            
            if signal_data.size == 0:
                continue
            
            result = await inference_service.process_signal_batch(signal_data)
            
            if result:
                response = {
                    "type": "inference_result",
                    "text": result.text,
                    "confidence": result.confidence,
                    "latency_ms": result.latency_ms,
                    "timestamp": result.timestamp,
                }
                await websocket.send_json(response)
            
    except WebSocketDisconnect:
        logger.info("WebSocket disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        await websocket.close(code=1011, reason=str(e))
