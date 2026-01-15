# Quick Start Guide

Get the sEMG Real-Time Inference Pipeline up and running in 5 minutes!

## Prerequisites

- Python 3.11+
- Node.js 20+
- pip and npm

## Option 1: Docker (Recommended)

### 1. Start the Application

```bash
cd end_to_end_app
docker-compose up -d
```

### 2. Access the Application

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### 3. Stop the Application

```bash
docker-compose down
```

## Option 2: Manual Setup

### Step 1: Backend Setup

```bash
# Navigate to backend directory
cd end_to_end_app/backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment configuration
cp ../.env.example .env

# Start the backend server
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at http://localhost:8000

### Step 2: Frontend Setup

Open a new terminal:

```bash
# Navigate to frontend directory
cd end_to_end_app/frontend

# Install dependencies
npm install

# Configure API URL
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local

# Start development server
npm run dev
```

Frontend will be available at http://localhost:3000

## First Steps

### 1. Initialize Hardware

1. Open http://localhost:3000 in your browser
2. Click "Initialize Hardware" button
3. The system will start in simulation mode (no physical hardware needed)

### 2. Start Recording

1. Click "Start Recording"
2. You'll see live signal visualization
3. Real-time inference results will appear in the transcription panel

### 3. Try Calibration (Optional)

1. Click "Calibration" button
2. Follow the wizard to:
   - Define labels (words to recognize)
   - Collect multiple samples per label
   - Train your personalized model
3. After completion, the new model will be automatically loaded

## Testing the API

### Using the Interactive Docs

Visit http://localhost:8000/docs to access the interactive Swagger UI.

### Using curl

```bash
# Check health
curl http://localhost:8000/health

# Get recording status
curl http://localhost:8000/api/recording/status

# Test TTS
curl -X POST http://localhost:8000/api/tts/speak \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello world", "language": "en-US"}' \
  --output test_audio.mp3
```

### Using Python

```python
import requests
import numpy as np

# Create simulated signal
signal = np.random.randn(200, 8).tolist()

# Process signal
response = requests.post(
    "http://localhost:8000/api/inference/process",
    json={
        "signal_data": signal,
        "user_id": "test_user",
        "speak_output": False
    }
)

result = response.json()
print(f"Predicted text: {result['text']}")
print(f"Confidence: {result['confidence']}")
```

## Configuration

### TTS Provider Setup

By default, the system uses gTTS (free, no setup required).

To use Google Cloud TTS:
```bash
# Set credentials path
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/credentials.json"

# Update .env
DEFAULT_TTS_PROVIDER=google
```

To use Azure Speech:
```bash
# Update .env
AZURE_SPEECH_KEY=your_key_here
AZURE_SPEECH_REGION=eastus
DEFAULT_TTS_PROVIDER=azure
```

### Hardware Configuration

To connect real sEMG hardware:

1. Connect your device
2. Find the device port: `ls /dev/tty*`
3. Update `.env`:
```bash
DEFAULT_DEVICE_PORT=/dev/ttyUSB0
NUM_CHANNELS=8
SAMPLE_RATE=1000
```

## Common Issues

### Port Already in Use

Change the port in `.env`:
```bash
# Backend
PORT=8001

# Frontend
# Change port in package.json dev script
"dev": "next dev -p 3001"
```

### Cannot Connect to Backend

1. Verify backend is running: `curl http://localhost:8000/health`
2. Check CORS settings in backend `.env`
3. Update `NEXT_PUBLIC_API_URL` in frontend `.env.local`

### TTS Not Working

1. Check available providers: `curl http://localhost:8000/api/tts/providers`
2. Try different provider in settings
3. Check logs for credential errors

## Next Steps

1. **Explore the API**: Visit http://localhost:8000/docs
2. **Customize Settings**: Edit `.env` files
3. **Train Models**: Use the calibration wizard
4. **View Logs**: Check `end_to_end_app/logs/` directory
5. **Read Full Documentation**: See `README.md` and `API_DOCUMENTATION.md`

## Getting Help

- Check `README.md` for detailed documentation
- Review `API_DOCUMENTATION.md` for API reference
- Run tests: `cd backend && pytest tests/`
- Check logs in `logs/` directory

## Shutting Down

### Docker
```bash
docker-compose down
```

### Manual
- Press `Ctrl+C` in both terminal windows (frontend and backend)
- Deactivate Python venv: `deactivate`

---

**Ready to go!** You now have a complete sEMG inference pipeline running locally. 🚀
