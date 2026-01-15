"""
sEMG Recording Service
Handles data acquisition from hardware sensors
"""

import asyncio
import logging
import time
import numpy as np
from typing import Optional, Dict, Any, AsyncGenerator
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class RecordingStatus(str, Enum):
    IDLE = "idle"
    RECORDING = "recording"
    PAUSED = "paused"
    ERROR = "error"


@dataclass
class SensorConfig:
    num_channels: int = 8
    sample_rate: int = 1000
    buffer_size: int = 100
    device_port: Optional[str] = None
    gain: float = 1.0


class HardwareInterface:
    """Interface for sEMG hardware communication"""
    
    def __init__(self, config: SensorConfig):
        self.config = config
        self.is_connected = False
        self.device = None

    async def connect(self) -> bool:
        """Connect to hardware device"""
        try:
            if self.config.device_port:
                await self._connect_serial()
            else:
                logger.info("No device port specified, using simulated data")
            self.is_connected = True
            return True
        except Exception as e:
            logger.error(f"Failed to connect to device: {e}")
            return False

    async def _connect_serial(self):
        """Connect via serial port"""
        try:
            import serial
            import serial.tools.list_ports
            
            ports = serial.tools.list_ports.comports()
            logger.info(f"Available ports: {[p.device for p in ports]}")
            
            self.device = serial.Serial(
                self.config.device_port,
                baudrate=115200,
                timeout=1.0
            )
            logger.info(f"Connected to {self.config.device_port}")
        except ImportError:
            logger.warning("pyserial not installed, cannot connect to hardware")
        except Exception as e:
            logger.error(f"Serial connection failed: {e}")
            raise

    async def read_samples(self, num_samples: int) -> np.ndarray:
        """Read samples from hardware"""
        if self.device:
            return await self._read_from_serial(num_samples)
        else:
            return await self._generate_simulated_data(num_samples)

    async def _read_from_serial(self, num_samples: int) -> np.ndarray:
        """Read data from serial device"""
        try:
            loop = asyncio.get_event_loop()
            
            def read_sync():
                data = []
                for _ in range(num_samples):
                    line = self.device.readline().decode('utf-8').strip()
                    values = [float(v) for v in line.split(',')]
                    data.append(values[:self.config.num_channels])
                return np.array(data)
            
            data = await loop.run_in_executor(None, read_sync)
            return data * self.config.gain
        except Exception as e:
            logger.error(f"Serial read failed: {e}")
            return await self._generate_simulated_data(num_samples)

    async def _generate_simulated_data(self, num_samples: int) -> np.ndarray:
        """Generate simulated sEMG data for testing"""
        t = np.linspace(0, num_samples / self.config.sample_rate, num_samples)
        
        signal = np.zeros((num_samples, self.config.num_channels))
        
        for ch in range(self.config.num_channels):
            freq = 50 + ch * 10
            signal[:, ch] = (
                np.sin(2 * np.pi * freq * t) * 0.5 +
                np.random.randn(num_samples) * 0.1
            )
        
        await asyncio.sleep(num_samples / self.config.sample_rate)
        
        return signal

    async def disconnect(self):
        """Disconnect from hardware"""
        if self.device:
            try:
                self.device.close()
            except Exception as e:
                logger.error(f"Error closing device: {e}")
        self.is_connected = False

    def is_ready(self) -> bool:
        return self.is_connected


class RecordingService:
    """Service for managing sEMG recording sessions"""
    
    def __init__(self, config: Optional[SensorConfig] = None):
        self.config = config or SensorConfig()
        self.hardware = HardwareInterface(self.config)
        self.status = RecordingStatus.IDLE
        self.session_id: Optional[str] = None
        self.samples_recorded = 0
        self.start_time: Optional[float] = None
        self._recording_task: Optional[asyncio.Task] = None

    async def initialize(self) -> bool:
        """Initialize hardware connection"""
        success = await self.hardware.connect()
        if success:
            logger.info("Recording service initialized")
        return success

    async def start_recording(self, session_id: str) -> bool:
        """Start a recording session"""
        if self.status == RecordingStatus.RECORDING:
            logger.warning("Already recording")
            return False

        if not self.hardware.is_ready():
            await self.initialize()

        self.session_id = session_id
        self.samples_recorded = 0
        self.start_time = time.time()
        self.status = RecordingStatus.RECORDING
        
        logger.info(f"Started recording session: {session_id}")
        return True

    async def stop_recording(self) -> Dict[str, Any]:
        """Stop the recording session"""
        if self.status != RecordingStatus.RECORDING:
            logger.warning("Not currently recording")
            return {}

        duration = time.time() - self.start_time if self.start_time else 0
        
        session_info = {
            "session_id": self.session_id,
            "samples_recorded": self.samples_recorded,
            "duration_seconds": duration,
            "sample_rate": self.config.sample_rate,
            "channels": self.config.num_channels,
        }

        self.status = RecordingStatus.IDLE
        self.session_id = None
        self.start_time = None
        
        logger.info(f"Stopped recording: {session_info}")
        return session_info

    async def pause_recording(self):
        """Pause the current recording"""
        if self.status == RecordingStatus.RECORDING:
            self.status = RecordingStatus.PAUSED
            logger.info("Recording paused")

    async def resume_recording(self):
        """Resume a paused recording"""
        if self.status == RecordingStatus.PAUSED:
            self.status = RecordingStatus.RECORDING
            logger.info("Recording resumed")

    async def stream_data(self) -> AsyncGenerator[np.ndarray, None]:
        """Stream continuous data from sensors"""
        if self.status != RecordingStatus.RECORDING:
            raise RuntimeError("Recording not started")

        while self.status == RecordingStatus.RECORDING:
            try:
                samples = await self.hardware.read_samples(self.config.buffer_size)
                
                self.samples_recorded += len(samples)
                
                yield samples
                
            except Exception as e:
                logger.error(f"Error reading samples: {e}")
                self.status = RecordingStatus.ERROR
                break

    def get_status(self) -> Dict[str, Any]:
        """Get current recording status"""
        duration = 0
        if self.start_time and self.status == RecordingStatus.RECORDING:
            duration = time.time() - self.start_time

        return {
            "status": self.status.value,
            "session_id": self.session_id,
            "samples_recorded": self.samples_recorded,
            "duration_seconds": duration,
            "sample_rate": self.config.sample_rate,
            "channels": self.config.num_channels,
            "is_connected": self.hardware.is_ready(),
        }

    async def cleanup(self):
        """Clean up resources"""
        if self.status == RecordingStatus.RECORDING:
            await self.stop_recording()
        await self.hardware.disconnect()
        logger.info("Recording service cleaned up")
