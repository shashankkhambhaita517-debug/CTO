"""
Text-to-Speech Service with multiple provider support
Supports: Google Cloud TTS, Azure Speech, gTTS, and Coqui TTS
"""

import os
import io
import asyncio
import logging
from typing import Optional, Dict, Any, List
from enum import Enum
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class TTSProvider(str, Enum):
    GOOGLE = "google"
    AZURE = "azure"
    GTTS = "gtts"
    COQUI = "coqui"


class TTSConfig:
    def __init__(
        self,
        provider: TTSProvider = TTSProvider.GTTS,
        voice_name: Optional[str] = None,
        language: str = "en-US",
        speaking_rate: float = 1.0,
        pitch: float = 0.0,
        volume_gain_db: float = 0.0,
    ):
        self.provider = provider
        self.voice_name = voice_name
        self.language = language
        self.speaking_rate = speaking_rate
        self.pitch = pitch
        self.volume_gain_db = volume_gain_db


class TTSProviderInterface(ABC):
    @abstractmethod
    async def synthesize(self, text: str, config: TTSConfig) -> bytes:
        pass

    @abstractmethod
    def is_available(self) -> bool:
        pass


class GoogleTTSProvider(TTSProviderInterface):
    def __init__(self):
        self.client = None
        try:
            from google.cloud import texttospeech
            self.texttospeech = texttospeech
            self._init_client()
        except ImportError:
            logger.warning("Google Cloud TTS library not installed")
        except Exception as e:
            logger.warning(f"Google Cloud TTS initialization failed: {e}")

    def _init_client(self):
        if os.getenv("GOOGLE_APPLICATION_CREDENTIALS"):
            self.client = self.texttospeech.TextToSpeechClient()

    def is_available(self) -> bool:
        return self.client is not None

    async def synthesize(self, text: str, config: TTSConfig) -> bytes:
        if not self.is_available():
            raise RuntimeError("Google TTS provider not available")

        synthesis_input = self.texttospeech.SynthesisInput(text=text)
        
        voice = self.texttospeech.VoiceSelectionParams(
            language_code=config.language,
            name=config.voice_name or None,
        )
        
        audio_config = self.texttospeech.AudioConfig(
            audio_encoding=self.texttospeech.AudioEncoding.MP3,
            speaking_rate=config.speaking_rate,
            pitch=config.pitch,
            volume_gain_db=config.volume_gain_db,
        )

        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            lambda: self.client.synthesize_speech(
                input=synthesis_input, voice=voice, audio_config=audio_config
            )
        )

        return response.audio_content


class AzureTTSProvider(TTSProviderInterface):
    def __init__(self):
        self.speech_config = None
        try:
            import azure.cognitiveservices.speech as speechsdk
            self.speechsdk = speechsdk
            self._init_config()
        except ImportError:
            logger.warning("Azure Speech SDK not installed")
        except Exception as e:
            logger.warning(f"Azure Speech SDK initialization failed: {e}")

    def _init_config(self):
        api_key = os.getenv("AZURE_SPEECH_KEY")
        region = os.getenv("AZURE_SPEECH_REGION")
        if api_key and region:
            self.speech_config = self.speechsdk.SpeechConfig(
                subscription=api_key, region=region
            )

    def is_available(self) -> bool:
        return self.speech_config is not None

    async def synthesize(self, text: str, config: TTSConfig) -> bytes:
        if not self.is_available():
            raise RuntimeError("Azure TTS provider not available")

        self.speech_config.speech_synthesis_voice_name = (
            config.voice_name or "en-US-AriaNeural"
        )
        self.speech_config.set_speech_synthesis_output_format(
            self.speechsdk.SpeechSynthesisOutputFormat.Audio16Khz32KBitRateMonoMp3
        )

        synthesizer = self.speechsdk.SpeechSynthesizer(
            speech_config=self.speech_config, audio_config=None
        )

        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None, lambda: synthesizer.speak_text(text)
        )

        if result.reason == self.speechsdk.ResultReason.SynthesizingAudioCompleted:
            return result.audio_data
        else:
            raise RuntimeError(f"Azure TTS failed: {result.reason}")


class GTTSProvider(TTSProviderInterface):
    def __init__(self):
        self.available = False
        try:
            from gtts import gTTS
            self.gTTS = gTTS
            self.available = True
        except ImportError:
            logger.warning("gTTS library not installed")

    def is_available(self) -> bool:
        return self.available

    async def synthesize(self, text: str, config: TTSConfig) -> bytes:
        if not self.is_available():
            raise RuntimeError("gTTS provider not available")

        lang = config.language.split("-")[0]
        
        tts = self.gTTS(text=text, lang=lang, slow=config.speaking_rate < 0.9)
        
        fp = io.BytesIO()
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, lambda: tts.write_to_fp(fp))
        
        fp.seek(0)
        return fp.read()


class CoquiTTSProvider(TTSProviderInterface):
    def __init__(self):
        self.tts = None
        try:
            from TTS.api import TTS
            self.TTS = TTS
            self._init_tts()
        except ImportError:
            logger.warning("Coqui TTS library not installed")
        except Exception as e:
            logger.warning(f"Coqui TTS initialization failed: {e}")

    def _init_tts(self):
        try:
            model_name = os.getenv("COQUI_MODEL_NAME", "tts_models/en/ljspeech/tacotron2-DDC")
            self.tts = self.TTS(model_name=model_name)
        except Exception as e:
            logger.warning(f"Failed to load Coqui TTS model: {e}")

    def is_available(self) -> bool:
        return self.tts is not None

    async def synthesize(self, text: str, config: TTSConfig) -> bytes:
        if not self.is_available():
            raise RuntimeError("Coqui TTS provider not available")

        fp = io.BytesIO()
        temp_file = "/tmp/coqui_tts_output.wav"
        
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None, lambda: self.tts.tts_to_file(text=text, file_path=temp_file)
        )
        
        with open(temp_file, "rb") as f:
            audio_data = f.read()
        
        os.remove(temp_file)
        return audio_data


class TTSService:
    def __init__(self):
        self.providers: Dict[TTSProvider, TTSProviderInterface] = {
            TTSProvider.GOOGLE: GoogleTTSProvider(),
            TTSProvider.AZURE: AzureTTSProvider(),
            TTSProvider.GTTS: GTTSProvider(),
            TTSProvider.COQUI: CoquiTTSProvider(),
        }
        self.fallback_order = [
            TTSProvider.GTTS,
            TTSProvider.GOOGLE,
            TTSProvider.AZURE,
            TTSProvider.COQUI,
        ]

    def get_available_providers(self) -> List[TTSProvider]:
        return [
            provider
            for provider, impl in self.providers.items()
            if impl.is_available()
        ]

    async def synthesize_speech(
        self, text: str, config: Optional[TTSConfig] = None
    ) -> bytes:
        if not text or not text.strip():
            raise ValueError("Text cannot be empty")

        if config is None:
            config = TTSConfig()

        provider_impl = self.providers.get(config.provider)
        
        if provider_impl and provider_impl.is_available():
            try:
                logger.info(f"Synthesizing with {config.provider.value}")
                return await provider_impl.synthesize(text, config)
            except Exception as e:
                logger.error(f"Primary provider {config.provider.value} failed: {e}")

        for fallback_provider in self.fallback_order:
            if fallback_provider == config.provider:
                continue
            
            provider_impl = self.providers.get(fallback_provider)
            if provider_impl and provider_impl.is_available():
                try:
                    logger.info(f"Trying fallback provider {fallback_provider.value}")
                    fallback_config = TTSConfig(
                        provider=fallback_provider,
                        language=config.language,
                        speaking_rate=config.speaking_rate,
                    )
                    return await provider_impl.synthesize(text, fallback_config)
                except Exception as e:
                    logger.error(f"Fallback provider {fallback_provider.value} failed: {e}")
                    continue

        raise RuntimeError("All TTS providers failed")

    async def synthesize_to_file(
        self, text: str, output_path: str, config: Optional[TTSConfig] = None
    ) -> str:
        audio_data = await self.synthesize_speech(text, config)
        
        with open(output_path, "wb") as f:
            f.write(audio_data)
        
        return output_path
