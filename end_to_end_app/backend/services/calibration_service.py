"""
User Calibration Service
Handles per-user calibration and model fine-tuning
"""

import asyncio
import logging
import time
import json
import os
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
from pathlib import Path
import numpy as np

logger = logging.getLogger(__name__)


@dataclass
class CalibrationSample:
    user_id: str
    label: str
    signal_data: List[List[float]]
    timestamp: float
    session_id: str


@dataclass
class CalibrationProfile:
    user_id: str
    created_at: float
    updated_at: float
    num_samples: int
    labels: List[str]
    signal_statistics: Dict[str, Any]
    model_path: Optional[str] = None
    accuracy: Optional[float] = None


class CalibrationService:
    """Service for user-specific calibration and model adaptation"""
    
    def __init__(self, storage_dir: str = "./calibration_data"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        
        self.active_sessions: Dict[str, Dict[str, Any]] = {}
        self.calibration_samples: Dict[str, List[CalibrationSample]] = {}
        self.profiles: Dict[str, CalibrationProfile] = {}
        
        self._load_existing_profiles()

    def _load_existing_profiles(self):
        """Load existing calibration profiles from disk"""
        profile_dir = self.storage_dir / "profiles"
        profile_dir.mkdir(exist_ok=True)
        
        for profile_file in profile_dir.glob("*.json"):
            try:
                with open(profile_file, 'r') as f:
                    data = json.load(f)
                    profile = CalibrationProfile(**data)
                    self.profiles[profile.user_id] = profile
                logger.info(f"Loaded profile for user {profile.user_id}")
            except Exception as e:
                logger.error(f"Failed to load profile {profile_file}: {e}")

    def _save_profile(self, profile: CalibrationProfile):
        """Save calibration profile to disk"""
        profile_dir = self.storage_dir / "profiles"
        profile_dir.mkdir(exist_ok=True)
        
        profile_file = profile_dir / f"{profile.user_id}.json"
        
        with open(profile_file, 'w') as f:
            json.dump(asdict(profile), f, indent=2)
        
        logger.info(f"Saved profile for user {profile.user_id}")

    async def start_calibration(
        self, user_id: str, labels: List[str]
    ) -> Dict[str, Any]:
        """Start a new calibration session"""
        session_id = f"{user_id}_{int(time.time())}"
        
        self.active_sessions[session_id] = {
            "user_id": user_id,
            "labels": labels,
            "started_at": time.time(),
            "samples_collected": 0,
            "current_label_idx": 0,
        }
        
        self.calibration_samples[session_id] = []
        
        logger.info(f"Started calibration session {session_id} for user {user_id}")
        
        return {
            "session_id": session_id,
            "user_id": user_id,
            "labels": labels,
            "total_labels": len(labels),
        }

    async def collect_sample(
        self, session_id: str, signal_data: np.ndarray, label: str
    ) -> Dict[str, Any]:
        """Collect a calibration sample"""
        if session_id not in self.active_sessions:
            raise ValueError(f"Invalid session ID: {session_id}")

        session = self.active_sessions[session_id]
        
        if label not in session["labels"]:
            raise ValueError(f"Invalid label: {label}")

        sample = CalibrationSample(
            user_id=session["user_id"],
            label=label,
            signal_data=signal_data.tolist(),
            timestamp=time.time(),
            session_id=session_id,
        )
        
        self.calibration_samples[session_id].append(sample)
        session["samples_collected"] += 1
        
        logger.info(
            f"Collected sample {session['samples_collected']} "
            f"for label '{label}' in session {session_id}"
        )
        
        return {
            "session_id": session_id,
            "samples_collected": session["samples_collected"],
            "current_label": label,
        }

    async def finalize_calibration(
        self, session_id: str
    ) -> CalibrationProfile:
        """Finalize calibration and create/update user profile"""
        if session_id not in self.active_sessions:
            raise ValueError(f"Invalid session ID: {session_id}")

        session = self.active_sessions[session_id]
        samples = self.calibration_samples[session_id]
        
        if not samples:
            raise ValueError("No samples collected")

        user_id = session["user_id"]
        
        signal_stats = self._compute_signal_statistics(samples)
        
        if user_id in self.profiles:
            profile = self.profiles[user_id]
            profile.updated_at = time.time()
            profile.num_samples += len(samples)
            profile.labels = list(set(profile.labels + session["labels"]))
            profile.signal_statistics.update(signal_stats)
        else:
            profile = CalibrationProfile(
                user_id=user_id,
                created_at=time.time(),
                updated_at=time.time(),
                num_samples=len(samples),
                labels=session["labels"],
                signal_statistics=signal_stats,
            )
        
        await self._train_user_model(user_id, samples, profile)
        
        self._save_profile(profile)
        self.profiles[user_id] = profile
        
        self._save_samples(session_id, samples)
        
        del self.active_sessions[session_id]
        del self.calibration_samples[session_id]
        
        logger.info(f"Finalized calibration for user {user_id}")
        
        return profile

    def _compute_signal_statistics(
        self, samples: List[CalibrationSample]
    ) -> Dict[str, Any]:
        """Compute statistical features of calibration data"""
        all_signals = []
        for sample in samples:
            all_signals.append(np.array(sample.signal_data))
        
        if not all_signals:
            return {}
        
        combined = np.vstack(all_signals)
        
        return {
            "mean": np.mean(combined, axis=0).tolist(),
            "std": np.std(combined, axis=0).tolist(),
            "min": np.min(combined, axis=0).tolist(),
            "max": np.max(combined, axis=0).tolist(),
            "median": np.median(combined, axis=0).tolist(),
        }

    async def _train_user_model(
        self, user_id: str, samples: List[CalibrationSample], profile: CalibrationProfile
    ):
        """Fine-tune model on user-specific data"""
        logger.info(f"Training model for user {user_id} with {len(samples)} samples")
        
        try:
            import torch
            import torch.nn as nn
            import torch.optim as optim
            
            X = []
            y = []
            label_to_idx = {label: idx for idx, label in enumerate(profile.labels)}
            
            for sample in samples:
                X.append(np.array(sample.signal_data).flatten())
                y.append(label_to_idx[sample.label])
            
            X = np.array(X)
            y = np.array(y)
            
            model = nn.Sequential(
                nn.Linear(X.shape[1], 128),
                nn.ReLU(),
                nn.Dropout(0.2),
                nn.Linear(128, 64),
                nn.ReLU(),
                nn.Linear(64, len(profile.labels))
            )
            
            criterion = nn.CrossEntropyLoss()
            optimizer = optim.Adam(model.parameters(), lr=0.001)
            
            X_tensor = torch.FloatTensor(X)
            y_tensor = torch.LongTensor(y)
            
            model.train()
            for epoch in range(50):
                optimizer.zero_grad()
                outputs = model(X_tensor)
                loss = criterion(outputs, y_tensor)
                loss.backward()
                optimizer.step()
            
            model_dir = self.storage_dir / "models"
            model_dir.mkdir(exist_ok=True)
            model_path = model_dir / f"{user_id}_model.pt"
            
            torch.save({
                'model_state_dict': model.state_dict(),
                'label_to_idx': label_to_idx,
                'input_size': X.shape[1],
            }, model_path)
            
            profile.model_path = str(model_path)
            
            model.eval()
            with torch.no_grad():
                outputs = model(X_tensor)
                _, predicted = torch.max(outputs, 1)
                accuracy = (predicted == y_tensor).float().mean().item()
                profile.accuracy = accuracy
            
            logger.info(f"Model trained with accuracy: {accuracy:.3f}")
            
        except ImportError:
            logger.warning("PyTorch not available, skipping model training")
        except Exception as e:
            logger.error(f"Model training failed: {e}")

    def _save_samples(self, session_id: str, samples: List[CalibrationSample]):
        """Save calibration samples to disk"""
        samples_dir = self.storage_dir / "samples"
        samples_dir.mkdir(exist_ok=True)
        
        samples_file = samples_dir / f"{session_id}.json"
        
        with open(samples_file, 'w') as f:
            json.dump([asdict(s) for s in samples], f)
        
        logger.info(f"Saved {len(samples)} samples to {samples_file}")

    def get_profile(self, user_id: str) -> Optional[CalibrationProfile]:
        """Get calibration profile for a user"""
        return self.profiles.get(user_id)

    def list_profiles(self) -> List[CalibrationProfile]:
        """List all calibration profiles"""
        return list(self.profiles.values())

    def delete_profile(self, user_id: str) -> bool:
        """Delete a user's calibration profile"""
        if user_id not in self.profiles:
            return False
        
        profile = self.profiles[user_id]
        
        profile_file = self.storage_dir / "profiles" / f"{user_id}.json"
        if profile_file.exists():
            profile_file.unlink()
        
        if profile.model_path and os.path.exists(profile.model_path):
            os.remove(profile.model_path)
        
        del self.profiles[user_id]
        
        logger.info(f"Deleted profile for user {user_id}")
        return True

    def get_session_status(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get status of an active calibration session"""
        return self.active_sessions.get(session_id)
