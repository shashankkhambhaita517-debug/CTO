# sEMG Real-Time Inference Pipeline

Complete end-to-end system for surface electromyography (sEMG) signal processing, machine learning inference, and text-to-speech output.

## Features

- **Real-Time Signal Processing**: Low-latency sEMG signal acquisition and preprocessing
- **ML Inference**: Support for LSTM, Transformer, CNN, and hybrid models
- **Text-to-Speech**: Multiple TTS provider support (Google Cloud, Azure, gTTS, Coqui)
- **User Calibration**: Per-user model fine-tuning and calibration profiles
- **Web Interface**: Real-time visualization and control panel
- **WebSocket Streaming**: Live inference results with minimal latency
- **RESTful API**: Comprehensive API for all operations
- **Docker Support**: Easy deployment with Docker Compose

## Architecture

```
end_to_end_app/
├── backend/                    # FastAPI backend
│   ├── app.py                 # Main application
│   ├── config.py              # Configuration management
│   ├── routes/                # API endpoints
│   │   ├── inference.py       # Inference operations
│   │   ├── recording.py       # Recording control
│   │   ├── users.py           # User management
│   │   ├── calibration.py     # Calibration workflow
│   │   └── tts.py             # Text-to-speech
│   ├── services/              # Business logic
│   │   ├── tts_service.py     # TTS integration
│   │   ├── inference_service.py  # ML inference
│   │   ├── recording_service.py  # Data acquisition
│   │   └── calibration_service.py # User calibration
│   ├── models/                # Data models
│   └── requirements.txt       # Python dependencies
├── frontend/                  # Next.js/React frontend
│   ├── components/            # UI components
│   │   ├── SignalVisualizer.tsx
│   │   ├── TranscriptionDisplay.tsx
│   │   ├── ControlPanel.tsx
│   │   └── CalibrationWizard.tsx
│   ├── hooks/                 # React hooks
│   │   ├── useWebSocket.ts
│   │   └── useInference.ts
│   ├── services/              # API client
│   │   └── apiClient.ts
│   └── pages/                 # Application pages
│       └── inference.tsx
└── docker-compose.yml         # Container orchestration
```

## Installation

### Prerequisites

- Python 3.11+
- Node.js 20+
- Docker & Docker Compose (optional)

### Backend Setup

1. Navigate to the backend directory:
```bash
cd end_to_end_app/backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment:
```bash
cp ../.env.example .env
# Edit .env with your configuration
```

5. Run the server:
```bash
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd end_to_end_app/frontend
```

2. Install dependencies:
```bash
npm install
```

3. Configure environment:
```bash
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local
```

4. Run the development server:
```bash
npm run dev
```

### Docker Deployment

1. From the `end_to_end_app` directory:
```bash
docker-compose up -d
```

2. Access the application:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

## API Documentation

### Inference Endpoints

#### `POST /api/inference/process`
Process a batch of sEMG signal data.

**Request:**
```json
{
  "signal_data": [[0.1, 0.2, ...], ...],
  "user_id": "user123",
  "speak_output": true,
  "tts_config": {
    "provider": "gtts",
    "language": "en-US"
  }
}
```

**Response:**
```json
{
  "text": "hello",
  "confidence": 0.95,
  "latency_ms": 142.5,
  "features": {...},
  "audio_available": true
}
```

#### `WS /api/inference/stream`
WebSocket endpoint for real-time streaming inference.

#### `GET /api/inference/performance`
Get inference performance statistics.

### Recording Endpoints

#### `POST /api/recording/start`
Start a new recording session.

#### `POST /api/recording/stop`
Stop the current recording session.

#### `GET /api/recording/status`
Get current recording status.

### User Endpoints

#### `POST /api/users/`
Create a new user.

#### `GET /api/users/{user_id}/preferences`
Get user preferences.

#### `PUT /api/users/{user_id}/preferences`
Update user preferences.

### Calibration Endpoints

#### `POST /api/calibration/start`
Start a calibration session.

#### `POST /api/calibration/collect-sample`
Collect a calibration sample.

#### `POST /api/calibration/finalize`
Finalize calibration and train user model.

#### `GET /api/calibration/profile/{user_id}`
Get user's calibration profile.

### TTS Endpoints

#### `POST /api/tts/speak`
Synthesize speech from text.

#### `GET /api/tts/providers`
Get available TTS providers.

## Configuration

### TTS Provider Configuration

#### Google Cloud TTS
```bash
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/credentials.json"
DEFAULT_TTS_PROVIDER=google
```

#### Azure Speech Services
```bash
AZURE_SPEECH_KEY=your_key
AZURE_SPEECH_REGION=your_region
DEFAULT_TTS_PROVIDER=azure
```

#### gTTS (Free, no setup required)
```bash
DEFAULT_TTS_PROVIDER=gtts
```

#### Coqui TTS (Self-hosted)
```bash
COQUI_MODEL_NAME=tts_models/en/ljspeech/tacotron2-DDC
DEFAULT_TTS_PROVIDER=coqui
```

### Hardware Configuration

For real hardware sensors:
```bash
DEFAULT_DEVICE_PORT=/dev/ttyUSB0
NUM_CHANNELS=8
SAMPLE_RATE=1000
```

For simulation (no hardware):
```bash
# Leave DEFAULT_DEVICE_PORT empty or comment out
```

## Usage

### Basic Workflow

1. **Initialize Hardware**
   - Click "Initialize Hardware" in the control panel
   - For simulation mode, this will use synthetic data

2. **Start Recording**
   - Click "Start Recording"
   - Real-time signal visualization will begin

3. **View Predictions**
   - Transcriptions appear in real-time
   - Confidence scores shown for each prediction
   - Audio output (if TTS enabled)

4. **User Calibration** (Optional)
   - Click "Calibration" to start wizard
   - Follow prompts to collect samples
   - System trains personalized model

### Calibration Workflow

1. Click "Calibration" button
2. Configure labels (words/phrases to recognize)
3. Collect multiple samples per label
4. System trains user-specific model
5. Model automatically loaded for inference

## Performance Tuning

### Latency Optimization

- Adjust `WINDOW_SIZE` for faster processing (smaller = faster, less context)
- Use `CONFIDENCE_THRESHOLD` to filter low-quality predictions
- Enable GPU acceleration for PyTorch models

### Model Selection

- **LSTM**: Good for sequential patterns, moderate speed
- **Transformer**: Best accuracy, higher latency
- **CNN**: Fast inference, good for spatial features
- **Hybrid**: Balanced accuracy and speed

## Troubleshooting

### Backend Issues

**Port already in use:**
```bash
# Change port in .env
PORT=8001
```

**TTS provider not available:**
- Check credentials configuration
- Verify API keys are valid
- Try fallback provider (gTTS)

### Frontend Issues

**API connection failed:**
- Verify backend is running
- Check NEXT_PUBLIC_API_URL in .env.local
- Check CORS settings in backend config

**WebSocket connection failed:**
- Ensure backend WebSocket support is enabled
- Check firewall settings

### Hardware Issues

**Cannot connect to device:**
- Verify device port: `ls /dev/tty*`
- Check permissions: `sudo chmod 666 /dev/ttyUSB0`
- Try simulation mode for testing

## Testing

### Integration Tests

```bash
cd backend
pytest tests/
```

### Load Testing

```bash
# Using Apache Bench
ab -n 1000 -c 10 http://localhost:8000/api/inference/process

# Using locust
locust -f tests/load_test.py
```

### Performance Benchmarking

```bash
python scripts/benchmark_latency.py
```

## Development

### Adding a New TTS Provider

1. Create provider class in `services/tts_service.py`:
```python
class MyTTSProvider(TTSProviderInterface):
    def is_available(self) -> bool:
        # Check if provider is available
        pass
    
    async def synthesize(self, text: str, config: TTSConfig) -> bytes:
        # Implement synthesis
        pass
```

2. Register in `TTSService.__init__`:
```python
self.providers[TTSProvider.MY_PROVIDER] = MyTTSProvider()
```

### Adding a New Model Type

1. Update `ModelType` enum in `inference_service.py`
2. Implement model loading logic in `ModelInference.load_model()`
3. Update prediction logic if needed

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

MIT License - see LICENSE file for details

## Support

For issues and questions:
- GitHub Issues: [repository/issues]
- Documentation: [docs.example.com]
- Email: support@example.com

## Acknowledgments

- FastAPI for the excellent web framework
- PyTorch for ML capabilities
- Next.js for the frontend framework
- All TTS provider libraries
