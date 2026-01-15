# sEMG Real-Time Inference Pipeline

This repository contains a complete end-to-end system for surface electromyography (sEMG) signal processing, machine learning inference, and text-to-speech output.

## 🎯 Quick Links

- **[Complete Integration Guide](./SEMG_INTEGRATION.md)** - Overview and deployment guide
- **[Quick Start (5 min)](./end_to_end_app/QUICKSTART.md)** - Get running immediately
- **[Full Documentation](./end_to_end_app/README.md)** - Comprehensive guide
- **[API Reference](./end_to_end_app/API_DOCUMENTATION.md)** - Complete API docs
- **[Technical Summary](./end_to_end_app/PROJECT_SUMMARY.md)** - Architecture details

## 🚀 Quick Start

### Using Docker (Recommended)

```bash
cd end_to_end_app
docker-compose up -d
```

Then open:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Manual Setup

**Backend:**
```bash
cd end_to_end_app/backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --reload
```

**Frontend:**
```bash
cd end_to_end_app/frontend
npm install
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local
npm run dev
```

## 📦 What's Included

### Backend (Python/FastAPI)
- ✅ Real-time signal processing and ML inference
- ✅ Multi-provider TTS integration (Google, Azure, gTTS, Coqui)
- ✅ User calibration and model training
- ✅ Hardware interface with simulation mode
- ✅ RESTful API + WebSocket streaming
- ✅ Performance monitoring and benchmarking

### Frontend (Next.js/React)
- ✅ Real-time 8-channel signal visualization
- ✅ Live transcription display with confidence scores
- ✅ Recording control panel
- ✅ Interactive calibration wizard
- ✅ Performance metrics dashboard

### Infrastructure
- ✅ Docker Compose for easy deployment
- ✅ Environment-based configuration
- ✅ Integration tests and benchmarks
- ✅ Comprehensive documentation

## 🎓 Features

1. **Text-to-Speech**: Multiple provider support with automatic fallback
2. **Real-Time Inference**: <200ms latency target, GPU acceleration
3. **User Calibration**: Personalized model training workflow
4. **Web Interface**: Real-time visualization and controls
5. **Hardware Support**: Serial communication + simulation mode
6. **Performance Monitoring**: Latency tracking and throughput metrics

## 📚 Documentation Structure

```
./
├── SEMG_INTEGRATION.md           # Integration overview (START HERE)
└── end_to_end_app/
    ├── README.md                  # Detailed setup and usage
    ├── QUICKSTART.md              # 5-minute getting started
    ├── API_DOCUMENTATION.md       # Complete API reference
    ├── PROJECT_SUMMARY.md         # Technical architecture
    ├── backend/                   # Python FastAPI backend
    └── frontend/                  # Next.js/React frontend
```

## 🧪 Testing

```bash
# Run integration tests
cd end_to_end_app/backend
pytest tests/ -v

# Run performance benchmarks
python scripts/benchmark_latency.py
```

## 🔧 Configuration

Create `.env` file in `end_to_end_app/backend/`:

```bash
# TTS Provider (default: gtts - no setup required)
DEFAULT_TTS_PROVIDER=gtts

# For Google Cloud TTS
GOOGLE_APPLICATION_CREDENTIALS=/path/to/credentials.json

# For Azure Speech
AZURE_SPEECH_KEY=your_key
AZURE_SPEECH_REGION=eastus

# Hardware (leave empty for simulation mode)
DEFAULT_DEVICE_PORT=/dev/ttyUSB0
```

## 📊 Architecture

```
sEMG Hardware/Simulation
        ↓
Recording Service (recording_service.py)
        ↓
Inference Service (inference_service.py)
   ├─ Signal Preprocessing
   ├─ Feature Extraction
   └─ ML Model Inference
        ↓
Text Output → TTS Service (tts_service.py) → Audio Output
        ↓
Web Interface (React/Next.js)
```

## 🎯 API Endpoints

- `POST /api/inference/process` - Process signal batch
- `WS /api/inference/stream` - Real-time WebSocket
- `POST /api/recording/start` - Start recording session
- `POST /api/calibration/start` - Begin user calibration
- `POST /api/tts/speak` - Text-to-speech synthesis

See [API_DOCUMENTATION.md](./end_to_end_app/API_DOCUMENTATION.md) for complete reference.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests: `pytest tests/`
5. Submit a pull request

## 📄 License

MIT License

## 🆘 Support

- Check [SEMG_INTEGRATION.md](./SEMG_INTEGRATION.md) for troubleshooting
- Review [QUICKSTART.md](./end_to_end_app/QUICKSTART.md) for common issues
- Run integration tests to verify setup

---

**Ready to start?** See [QUICKSTART.md](./end_to_end_app/QUICKSTART.md) for 5-minute setup!
