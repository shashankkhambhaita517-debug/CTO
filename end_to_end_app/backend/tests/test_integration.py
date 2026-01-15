"""
Integration tests for the sEMG Pipeline
"""

import pytest
import numpy as np
from fastapi.testclient import TestClient
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app

client = TestClient(app)


def test_root_endpoint():
    """Test the root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "name" in data
    assert "status" in data
    assert data["status"] == "running"


def test_health_check():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_recording_status():
    """Test getting recording status"""
    response = client.get("/api/recording/status")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "is_connected" in data


def test_start_stop_recording():
    """Test starting and stopping recording"""
    # Start recording
    response = client.post(
        "/api/recording/start",
        json={"session_id": "test_session_123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    
    # Stop recording
    response = client.post("/api/recording/stop")
    assert response.status_code == 200


def test_tts_providers():
    """Test getting available TTS providers"""
    response = client.get("/api/tts/providers")
    assert response.status_code == 200
    data = response.json()
    assert "available_providers" in data
    assert "default_provider" in data


def test_tts_speak():
    """Test TTS synthesis"""
    response = client.post(
        "/api/tts/speak",
        json={
            "text": "Hello world",
            "language": "en-US"
        }
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "audio/mpeg"


def test_user_creation():
    """Test creating a user"""
    response = client.post(
        "/api/users/",
        json={
            "user_id": "test_user_001",
            "username": "Test User",
            "email": "test@example.com"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["user_id"] == "test_user_001"


def test_user_preferences():
    """Test getting and updating user preferences"""
    # Create user first
    client.post(
        "/api/users/",
        json={
            "user_id": "test_user_002",
            "username": "Test User 2"
        }
    )
    
    # Get preferences
    response = client.get("/api/users/test_user_002/preferences")
    assert response.status_code == 200
    
    # Update preferences
    response = client.put(
        "/api/users/test_user_002/preferences",
        json={
            "tts_provider": "google",
            "speaking_rate": 1.2
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["tts_provider"] == "google"
    assert data["speaking_rate"] == 1.2


def test_calibration_workflow():
    """Test the calibration workflow"""
    user_id = "test_user_calibration"
    labels = ["hello", "yes", "no"]
    
    # Start calibration
    response = client.post(
        "/api/calibration/start",
        json={"user_id": user_id, "labels": labels}
    )
    assert response.status_code == 200
    data = response.json()
    session_id = data["session_id"]
    assert data["total_labels"] == 3
    
    # Collect samples
    for label in labels:
        for _ in range(3):
            signal_data = np.random.randn(100, 8).tolist()
            response = client.post(
                "/api/calibration/collect-sample",
                json={
                    "session_id": session_id,
                    "signal_data": signal_data,
                    "label": label
                }
            )
            assert response.status_code == 200
    
    # Finalize calibration
    response = client.post(
        "/api/calibration/finalize",
        params={"session_id": session_id}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["user_id"] == user_id
    assert data["num_samples"] > 0


def test_inference_process():
    """Test signal processing and inference"""
    # Create sample signal data
    signal_data = np.random.randn(200, 8).tolist()
    
    response = client.post(
        "/api/inference/process",
        json={
            "signal_data": signal_data,
            "user_id": "test_user",
            "speak_output": False
        }
    )
    
    # May fail if model not loaded, but should return proper error
    assert response.status_code in [200, 400]


def test_model_status():
    """Test getting model status"""
    response = client.get("/api/inference/model/status")
    assert response.status_code == 200
    data = response.json()
    assert "is_loaded" in data


def test_performance_stats():
    """Test getting performance statistics"""
    response = client.get("/api/inference/performance")
    assert response.status_code == 200
    data = response.json()
    assert "mean_latency_ms" in data
    assert "p95_latency_ms" in data


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
