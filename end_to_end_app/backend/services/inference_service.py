"""
Real-time sEMG Inference Service
Handles signal processing, feature extraction, and ML inference
"""

import asyncio
import logging
import time
import numpy as np
from typing import Optional, Dict, Any, List, Tuple
from dataclasses import dataclass
from collections import deque
from enum import Enum

logger = logging.getLogger(__name__)


class ModelType(str, Enum):
    LSTM = "lstm"
    TRANSFORMER = "transformer"
    CNN = "cnn"
    HYBRID = "hybrid"


@dataclass
class InferenceResult:
    text: str
    confidence: float
    latency_ms: float
    features: Optional[Dict[str, Any]] = None
    timestamp: float = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = time.time()


@dataclass
class SignalBuffer:
    data: np.ndarray
    sample_rate: int
    channels: int
    timestamp: float


class SignalProcessor:
    """Handles signal preprocessing and feature extraction"""
    
    def __init__(self, sample_rate: int = 1000, window_size: int = 200):
        self.sample_rate = sample_rate
        self.window_size = window_size
        self.buffer = deque(maxlen=window_size * 2)

    def preprocess_signal(self, raw_signal: np.ndarray) -> np.ndarray:
        """Apply bandpass filter and normalization"""
        try:
            from scipy.signal import butter, filtfilt
            
            nyquist = self.sample_rate / 2
            low_cutoff = 20 / nyquist
            high_cutoff = 450 / nyquist
            
            b, a = butter(4, [low_cutoff, high_cutoff], btype='band')
            filtered = filtfilt(b, a, raw_signal, axis=0)
            
            normalized = (filtered - np.mean(filtered)) / (np.std(filtered) + 1e-8)
            
            return normalized
        except ImportError:
            logger.warning("scipy not available, skipping filtering")
            return raw_signal
        except Exception as e:
            logger.error(f"Signal preprocessing failed: {e}")
            return raw_signal

    def extract_features(self, signal: np.ndarray) -> Dict[str, np.ndarray]:
        """Extract time-domain and frequency-domain features"""
        features = {}
        
        features['rms'] = np.sqrt(np.mean(signal ** 2, axis=0))
        
        features['mav'] = np.mean(np.abs(signal), axis=0)
        
        features['wl'] = np.sum(np.abs(np.diff(signal, axis=0)), axis=0)
        
        features['zc'] = np.sum((signal[:-1] * signal[1:]) < 0, axis=0)
        
        features['var'] = np.var(signal, axis=0)
        
        try:
            fft_vals = np.fft.rfft(signal, axis=0)
            features['mean_freq'] = np.mean(np.abs(fft_vals), axis=0)
            features['median_freq'] = np.median(np.abs(fft_vals), axis=0)
        except Exception as e:
            logger.warning(f"FFT feature extraction failed: {e}")
        
        return features

    def add_to_buffer(self, data: np.ndarray):
        """Add new data to the rolling buffer"""
        self.buffer.extend(data)

    def get_windowed_data(self) -> Optional[np.ndarray]:
        """Get a window of data for processing"""
        if len(self.buffer) < self.window_size:
            return None
        
        window_data = list(self.buffer)[-self.window_size:]
        return np.array(window_data)


class ModelInference:
    """Handles ML model loading and inference"""
    
    def __init__(self, model_path: Optional[str] = None, model_type: ModelType = ModelType.LSTM):
        self.model_path = model_path
        self.model_type = model_type
        self.model = None
        self.vocab = None
        self.device = None
        
        if model_path:
            self.load_model(model_path)

    def load_model(self, model_path: str):
        """Load the trained model"""
        try:
            import torch
            
            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
            
            checkpoint = torch.load(model_path, map_location=self.device)
            
            if 'vocab' in checkpoint:
                self.vocab = checkpoint['vocab']
            
            self.model = checkpoint.get('model')
            
            if self.model:
                self.model.to(self.device)
                self.model.eval()
            
            logger.info(f"Model loaded successfully from {model_path} on {self.device}")
        except ImportError:
            logger.error("PyTorch not installed")
        except Exception as e:
            logger.error(f"Failed to load model: {e}")

    async def predict(self, features: Dict[str, np.ndarray]) -> Tuple[str, float]:
        """Run inference on extracted features"""
        if self.model is None:
            return "model_not_loaded", 0.0

        try:
            import torch
            
            feature_vector = np.concatenate([
                np.atleast_1d(v).flatten() 
                for v in features.values()
            ])
            
            input_tensor = torch.FloatTensor(feature_vector).unsqueeze(0).to(self.device)
            
            loop = asyncio.get_event_loop()
            with torch.no_grad():
                output = await loop.run_in_executor(
                    None, lambda: self.model(input_tensor)
                )
            
            if hasattr(output, 'logits'):
                logits = output.logits
            else:
                logits = output
            
            probs = torch.softmax(logits, dim=-1)
            confidence, predicted_idx = torch.max(probs, dim=-1)
            
            if self.vocab:
                predicted_text = self.vocab.get(predicted_idx.item(), "unknown")
            else:
                predicted_text = f"token_{predicted_idx.item()}"
            
            return predicted_text, confidence.item()
        except Exception as e:
            logger.error(f"Inference failed: {e}")
            return "error", 0.0

    def is_loaded(self) -> bool:
        return self.model is not None


class InferenceService:
    """Main service coordinating signal processing and inference"""
    
    def __init__(
        self,
        model_path: Optional[str] = None,
        sample_rate: int = 1000,
        window_size: int = 200,
        confidence_threshold: float = 0.5,
    ):
        self.signal_processor = SignalProcessor(sample_rate, window_size)
        self.model_inference = ModelInference(model_path)
        self.confidence_threshold = confidence_threshold
        self.is_running = False
        self.latency_stats = deque(maxlen=100)

    async def process_signal_batch(
        self, raw_signal: np.ndarray
    ) -> Optional[InferenceResult]:
        """Process a batch of raw sEMG signal"""
        start_time = time.time()
        
        self.signal_processor.add_to_buffer(raw_signal)
        
        windowed_data = self.signal_processor.get_windowed_data()
        if windowed_data is None:
            return None
        
        processed_signal = self.signal_processor.preprocess_signal(windowed_data)
        
        features = self.signal_processor.extract_features(processed_signal)
        
        predicted_text, confidence = await self.model_inference.predict(features)
        
        latency_ms = (time.time() - start_time) * 1000
        self.latency_stats.append(latency_ms)
        
        if confidence < self.confidence_threshold:
            logger.debug(f"Low confidence: {confidence:.3f} < {self.confidence_threshold}")
            return None
        
        result = InferenceResult(
            text=predicted_text,
            confidence=confidence,
            latency_ms=latency_ms,
            features={k: v.tolist() if isinstance(v, np.ndarray) else v 
                     for k, v in features.items()}
        )
        
        return result

    async def process_continuous_stream(
        self, signal_generator
    ):
        """Process continuous stream of signals"""
        self.is_running = True
        
        async for signal_chunk in signal_generator:
            if not self.is_running:
                break
            
            result = await self.process_signal_batch(signal_chunk)
            
            if result:
                yield result

    def stop(self):
        """Stop continuous processing"""
        self.is_running = False

    def get_performance_stats(self) -> Dict[str, float]:
        """Get performance metrics"""
        if not self.latency_stats:
            return {
                "mean_latency_ms": 0,
                "median_latency_ms": 0,
                "p95_latency_ms": 0,
                "p99_latency_ms": 0,
            }
        
        latencies = list(self.latency_stats)
        return {
            "mean_latency_ms": np.mean(latencies),
            "median_latency_ms": np.median(latencies),
            "p95_latency_ms": np.percentile(latencies, 95),
            "p99_latency_ms": np.percentile(latencies, 99),
        }

    def load_model(self, model_path: str):
        """Load or reload model"""
        self.model_inference.load_model(model_path)

    def is_model_loaded(self) -> bool:
        return self.model_inference.is_loaded()
