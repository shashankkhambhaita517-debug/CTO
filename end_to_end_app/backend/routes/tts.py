"""
Text-to-Speech API routes
"""

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from typing import Optional, List
import logging

from ..services.tts_service import TTSService, TTSConfig, TTSProvider
from ..config import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/tts", tags=["tts"])

tts_service = TTSService()


class SpeakRequest(BaseModel):
    text: str
    provider: Optional[str] = None
    voice_name: Optional[str] = None
    language: Optional[str] = "en-US"
    speaking_rate: Optional[float] = 1.0
    pitch: Optional[float] = 0.0
    volume_gain_db: Optional[float] = 0.0


class SpeakResponse(BaseModel):
    success: bool
    message: str
    audio_length_bytes: int


class ProvidersResponse(BaseModel):
    available_providers: List[str]
    default_provider: str


@router.post("/speak")
async def speak_text(request: SpeakRequest):
    """Synthesize speech and return audio data"""
    try:
        if not request.text or not request.text.strip():
            raise HTTPException(status_code=400, detail="Text cannot be empty")
        
        provider = TTSProvider(request.provider) if request.provider else TTSProvider(settings.default_tts_provider)
        
        config = TTSConfig(
            provider=provider,
            voice_name=request.voice_name,
            language=request.language,
            speaking_rate=request.speaking_rate,
            pitch=request.pitch,
            volume_gain_db=request.volume_gain_db,
        )
        
        audio_data = await tts_service.synthesize_speech(request.text, config)
        
        return Response(
            content=audio_data,
            media_type="audio/mpeg",
            headers={
                "Content-Disposition": "attachment; filename=speech.mp3"
            }
        )
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.error(f"TTS error: {e}")
        raise HTTPException(status_code=500, detail="TTS synthesis failed")


@router.post("/speak-to-file")
async def speak_to_file(request: SpeakRequest, output_path: str):
    """Synthesize speech and save to file"""
    try:
        if not request.text or not request.text.strip():
            raise HTTPException(status_code=400, detail="Text cannot be empty")
        
        provider = TTSProvider(request.provider) if request.provider else TTSProvider(settings.default_tts_provider)
        
        config = TTSConfig(
            provider=provider,
            voice_name=request.voice_name,
            language=request.language,
            speaking_rate=request.speaking_rate,
            pitch=request.pitch,
            volume_gain_db=request.volume_gain_db,
        )
        
        file_path = await tts_service.synthesize_to_file(
            request.text, output_path, config
        )
        
        return {
            "success": True,
            "message": "Audio saved successfully",
            "file_path": file_path,
        }
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.error(f"TTS error: {e}")
        raise HTTPException(status_code=500, detail="TTS synthesis failed")


@router.get("/providers", response_model=ProvidersResponse)
async def get_available_providers():
    """Get list of available TTS providers"""
    available = tts_service.get_available_providers()
    
    return ProvidersResponse(
        available_providers=[p.value for p in available],
        default_provider=settings.default_tts_provider,
    )


@router.get("/test")
async def test_tts():
    """Test TTS functionality with a sample phrase"""
    try:
        test_text = "Hello, this is a test of the text to speech system."
        
        config = TTSConfig(provider=TTSProvider(settings.default_tts_provider))
        
        audio_data = await tts_service.synthesize_speech(test_text, config)
        
        return Response(
            content=audio_data,
            media_type="audio/mpeg",
            headers={
                "Content-Disposition": "attachment; filename=test_speech.mp3"
            }
        )
    
    except Exception as e:
        logger.error(f"TTS test error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
