# sEMG Pipeline API Documentation

Complete API reference for the sEMG Real-Time Inference Pipeline.

Base URL: `http://localhost:8000`

## Table of Contents

- [Inference API](#inference-api)
- [Recording API](#recording-api)
- [User Management API](#user-management-api)
- [Calibration API](#calibration-api)
- [Text-to-Speech API](#text-to-speech-api)
- [WebSocket API](#websocket-api)

---

## Inference API

### Process Signal Batch

Process a batch of sEMG signal data and return inference results.

**Endpoint:** `POST /api/inference/process`

**Request Body:**
```json
{
  "signal_data": [[0.1, 0.2, ...], [0.3, 0.4, ...], ...],
  "user_id": "user123",
  "speak_output": true,
  "tts_config": {
    "provider": "gtts",
    "voice_name": null,
    "language": "en-US",
    "speaking_rate": 1.0,
    "pitch": 0.0,
    "volume_gain_db": 0.0
  }
}
```

**Response:**
```json
{
  "text": "hello",
  "confidence": 0.95,
  "latency_ms": 142.5,
  "features": {
    "rms": [0.5, 0.6, ...],
    "mav": [0.4, 0.5, ...]
  },
  "audio_available": true
}
```

### Get Performance Statistics

Get inference performance metrics.

**Endpoint:** `GET /api/inference/performance`

**Response:**
```json
{
  "mean_latency_ms": 145.2,
  "median_latency_ms": 140.1,
  "p95_latency_ms": 180.5,
  "p99_latency_ms": 200.3
}
```

### Load Model

Load or reload an inference model.

**Endpoint:** `POST /api/inference/model/load`

**Query Parameters:**
- `model_path` (string): Path to the model file

**Response:**
```json
{
  "success": true,
  "message": "Model loaded from /path/to/model.pt",
  "is_loaded": true
}
```

### Get Model Status

Get the current model loading status.

**Endpoint:** `GET /api/inference/model/status`

**Response:**
```json
{
  "is_loaded": true,
  "model_path": "/path/to/model.pt"
}
```

---

## Recording API

### Start Recording

Start a new recording session.

**Endpoint:** `POST /api/recording/start`

**Request Body:**
```json
{
  "session_id": "session_12345",
  "device_port": "/dev/ttyUSB0",
  "num_channels": 8,
  "sample_rate": 1000
}
```

**Response:**
```json
{
  "success": true,
  "session_id": "session_12345",
  "message": "Recording started successfully"
}
```

### Stop Recording

Stop the current recording session.

**Endpoint:** `POST /api/recording/stop`

**Response:**
```json
{
  "session_id": "session_12345",
  "samples_recorded": 5000,
  "duration_seconds": 5.0,
  "sample_rate": 1000,
  "channels": 8
}
```

### Pause Recording

Pause the current recording.

**Endpoint:** `POST /api/recording/pause`

**Response:**
```json
{
  "success": true,
  "message": "Recording paused"
}
```

### Resume Recording

Resume a paused recording.

**Endpoint:** `POST /api/recording/resume`

**Response:**
```json
{
  "success": true,
  "message": "Recording resumed"
}
```

### Get Recording Status

Get the current recording status.

**Endpoint:** `GET /api/recording/status`

**Response:**
```json
{
  "status": "recording",
  "session_id": "session_12345",
  "samples_recorded": 2500,
  "duration_seconds": 2.5,
  "sample_rate": 1000,
  "channels": 8,
  "is_connected": true
}
```

### Initialize Hardware

Initialize the hardware connection.

**Endpoint:** `POST /api/recording/initialize`

**Response:**
```json
{
  "success": true,
  "message": "Hardware initialized",
  "is_connected": true
}
```

---

## User Management API

### Create User

Create a new user profile.

**Endpoint:** `POST /api/users/`

**Request Body:**
```json
{
  "user_id": "user123",
  "username": "John Doe",
  "email": "john@example.com"
}
```

**Response:**
```json
{
  "user_id": "user123",
  "username": "John Doe",
  "email": "john@example.com",
  "created_at": "2024-01-15T10:30:00",
  "is_active": true
}
```

### Get User

Get user information by ID.

**Endpoint:** `GET /api/users/{user_id}`

**Response:**
```json
{
  "user_id": "user123",
  "username": "John Doe",
  "email": "john@example.com",
  "created_at": "2024-01-15T10:30:00",
  "is_active": true
}
```

### List Users

Get all users.

**Endpoint:** `GET /api/users/`

**Response:**
```json
[
  {
    "user_id": "user123",
    "username": "John Doe",
    ...
  },
  ...
]
```

### Delete User

Delete a user profile.

**Endpoint:** `DELETE /api/users/{user_id}`

**Response:**
```json
{
  "success": true,
  "message": "User user123 deleted"
}
```

### Get User Preferences

Get user preferences and settings.

**Endpoint:** `GET /api/users/{user_id}/preferences`

**Response:**
```json
{
  "user_id": "user123",
  "tts_provider": "gtts",
  "voice_name": null,
  "language": "en-US",
  "speaking_rate": 1.0,
  "pitch": 0.0,
  "volume_gain_db": 0.0,
  "confidence_threshold": 0.5,
  "auto_speak": true
}
```

### Update User Preferences

Update user preferences.

**Endpoint:** `PUT /api/users/{user_id}/preferences`

**Request Body:**
```json
{
  "tts_provider": "google",
  "speaking_rate": 1.2,
  "confidence_threshold": 0.7
}
```

**Response:**
```json
{
  "user_id": "user123",
  "tts_provider": "google",
  "speaking_rate": 1.2,
  ...
}
```

---

## Calibration API

### Start Calibration

Start a new calibration session.

**Endpoint:** `POST /api/calibration/start`

**Request Body:**
```json
{
  "user_id": "user123",
  "labels": ["hello", "yes", "no", "thank you"]
}
```

**Response:**
```json
{
  "session_id": "calib_session_12345",
  "user_id": "user123",
  "labels": ["hello", "yes", "no", "thank you"],
  "total_labels": 4
}
```

### Collect Calibration Sample

Collect a sample during calibration.

**Endpoint:** `POST /api/calibration/collect-sample`

**Request Body:**
```json
{
  "session_id": "calib_session_12345",
  "signal_data": [[0.1, 0.2, ...], ...],
  "label": "hello"
}
```

**Response:**
```json
{
  "session_id": "calib_session_12345",
  "samples_collected": 15,
  "current_label": "hello"
}
```

### Finalize Calibration

Complete calibration and train the user model.

**Endpoint:** `POST /api/calibration/finalize`

**Query Parameters:**
- `session_id` (string): Calibration session ID

**Response:**
```json
{
  "user_id": "user123",
  "created_at": 1705315800.0,
  "updated_at": 1705315900.0,
  "num_samples": 20,
  "labels": ["hello", "yes", "no", "thank you"],
  "model_path": "/path/to/user_model.pt",
  "accuracy": 0.95
}
```

### Get Calibration Profile

Get a user's calibration profile.

**Endpoint:** `GET /api/calibration/profile/{user_id}`

**Response:**
```json
{
  "user_id": "user123",
  "created_at": 1705315800.0,
  "updated_at": 1705315900.0,
  "num_samples": 20,
  "labels": ["hello", "yes", "no", "thank you"],
  "model_path": "/path/to/user_model.pt",
  "accuracy": 0.95
}
```

### List Calibration Profiles

Get all calibration profiles.

**Endpoint:** `GET /api/calibration/profiles`

**Response:**
```json
[
  {
    "user_id": "user123",
    "created_at": 1705315800.0,
    ...
  },
  ...
]
```

### Delete Calibration Profile

Delete a user's calibration profile.

**Endpoint:** `DELETE /api/calibration/profile/{user_id}`

**Response:**
```json
{
  "success": true,
  "message": "Calibration profile for user user123 deleted"
}
```

### Get Session Status

Get the status of a calibration session.

**Endpoint:** `GET /api/calibration/session/{session_id}`

**Response:**
```json
{
  "user_id": "user123",
  "labels": ["hello", "yes", "no"],
  "started_at": 1705315800.0,
  "samples_collected": 12,
  "current_label_idx": 1
}
```

---

## Text-to-Speech API

### Synthesize Speech

Convert text to speech audio.

**Endpoint:** `POST /api/tts/speak`

**Request Body:**
```json
{
  "text": "Hello, how are you?",
  "provider": "gtts",
  "voice_name": null,
  "language": "en-US",
  "speaking_rate": 1.0,
  "pitch": 0.0,
  "volume_gain_db": 0.0
}
```

**Response:** Audio file (audio/mpeg)

### Synthesize to File

Convert text to speech and save to file.

**Endpoint:** `POST /api/tts/speak-to-file`

**Query Parameters:**
- `output_path` (string): Path where to save the audio file

**Request Body:**
```json
{
  "text": "Hello, world!",
  "provider": "gtts",
  "language": "en-US"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Audio saved successfully",
  "file_path": "/path/to/output.mp3"
}
```

### Get Available Providers

Get list of available TTS providers.

**Endpoint:** `GET /api/tts/providers`

**Response:**
```json
{
  "available_providers": ["gtts", "google", "azure"],
  "default_provider": "gtts"
}
```

### Test TTS

Test TTS functionality with a sample phrase.

**Endpoint:** `GET /api/tts/test`

**Response:** Audio file (audio/mpeg)

---

## WebSocket API

### Real-Time Inference Stream

Stream real-time inference results via WebSocket.

**Endpoint:** `WS /api/inference/stream`

**Client Message:**
```json
{
  "signal_data": [[0.1, 0.2, ...], ...]
}
```

**Server Message:**
```json
{
  "type": "inference_result",
  "text": "hello",
  "confidence": 0.95,
  "latency_ms": 145.2,
  "timestamp": 1705315900.0
}
```

**Example JavaScript Client:**
```javascript
const ws = new WebSocket('ws://localhost:8000/api/inference/stream');

ws.onopen = () => {
  console.log('Connected to inference stream');
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Inference result:', data);
};

// Send signal data
ws.send(JSON.stringify({
  signal_data: [[0.1, 0.2, ...], ...]
}));
```

---

## Error Responses

All endpoints may return error responses in the following format:

```json
{
  "detail": "Error message description"
}
```

### Common Status Codes

- `200`: Success
- `400`: Bad Request (invalid parameters)
- `404`: Not Found (resource doesn't exist)
- `500`: Internal Server Error
- `503`: Service Unavailable (e.g., TTS provider unavailable)

---

## Rate Limiting

Currently, no rate limiting is implemented. For production deployments, consider implementing rate limiting middleware.

---

## Authentication

Currently, no authentication is required. For production deployments, implement API key or JWT authentication.

---

## CORS Configuration

CORS is configured to allow requests from:
- `http://localhost:3000` (frontend development)
- `http://localhost:8000` (API documentation)

Update `CORS_ORIGINS` in `.env` for production deployments.
