/**
 * API Client for sEMG Pipeline Backend
 */

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

interface ProcessSignalRequest {
  signal_data: number[][];
  user_id?: string;
  speak_output?: boolean;
  tts_config?: TTSConfig;
}

interface ProcessSignalResponse {
  text: string;
  confidence: number;
  latency_ms: number;
  features?: Record<string, unknown>;
  audio_available: boolean;
}

interface TTSConfig {
  provider?: string;
  voice_name?: string;
  language?: string;
  speaking_rate?: number;
  pitch?: number;
  volume_gain_db?: number;
}

interface RecordingStatus {
  status: string;
  session_id: string | null;
  samples_recorded: number;
  duration_seconds: number;
  sample_rate: number;
  channels: number;
  is_connected: boolean;
}

interface CalibrationProfile {
  user_id: string;
  created_at: number;
  updated_at: number;
  num_samples: number;
  labels: string[];
  model_path: string | null;
  accuracy: number | null;
}

interface UserPreferences {
  user_id: string;
  tts_provider: string;
  voice_name: string | null;
  language: string;
  speaking_rate: number;
  pitch: number;
  volume_gain_db: number;
  confidence_threshold: number;
  auto_speak: boolean;
}

class APIClient {
  private baseURL: string;

  constructor(baseURL: string = API_BASE_URL) {
    this.baseURL = baseURL;
  }

  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const url = `${this.baseURL}${endpoint}`;
    const headers = {
      'Content-Type': 'application/json',
      ...options.headers,
    };

    try {
      const response = await fetch(url, { ...options, headers });

      if (!response.ok) {
        const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
        throw new Error(error.detail || `HTTP ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('API request failed:', error);
      throw error;
    }
  }

  // Inference endpoints
  async processSignal(data: ProcessSignalRequest): Promise<ProcessSignalResponse> {
    return this.request<ProcessSignalResponse>('/api/inference/process', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async getPerformanceStats(): Promise<Record<string, number>> {
    return this.request<Record<string, number>>('/api/inference/performance');
  }

  async loadModel(modelPath: string): Promise<{ success: boolean; message: string; is_loaded: boolean }> {
    return this.request('/api/inference/model/load', {
      method: 'POST',
      body: JSON.stringify({ model_path: modelPath }),
    });
  }

  async getModelStatus(): Promise<{ is_loaded: boolean; model_path: string | null }> {
    return this.request('/api/inference/model/status');
  }

  // Recording endpoints
  async startRecording(sessionId: string, config?: {
    device_port?: string;
    num_channels?: number;
    sample_rate?: number;
  }): Promise<{ success: boolean; session_id: string; message: string }> {
    return this.request('/api/recording/start', {
      method: 'POST',
      body: JSON.stringify({ session_id: sessionId, ...config }),
    });
  }

  async stopRecording(): Promise<{ session_id: string; samples_recorded: number; duration_seconds: number; sample_rate: number; channels: number }> {
    return this.request('/api/recording/stop', { method: 'POST' });
  }

  async pauseRecording(): Promise<{ success: boolean; message: string }> {
    return this.request('/api/recording/pause', { method: 'POST' });
  }

  async resumeRecording(): Promise<{ success: boolean; message: string }> {
    return this.request('/api/recording/resume', { method: 'POST' });
  }

  async getRecordingStatus(): Promise<RecordingStatus> {
    return this.request<RecordingStatus>('/api/recording/status');
  }

  async initializeHardware(): Promise<{ success: boolean; message: string; is_connected: boolean }> {
    return this.request('/api/recording/initialize', { method: 'POST' });
  }

  // User endpoints
  async createUser(userData: {
    user_id: string;
    username: string;
    email?: string;
  }): Promise<{ user_id: string; username: string; email: string | null; created_at: string; is_active: boolean }> {
    return this.request('/api/users/', {
      method: 'POST',
      body: JSON.stringify(userData),
    });
  }

  async getUser(userId: string): Promise<{ user_id: string; username: string; email: string | null; created_at: string; is_active: boolean }> {
    return this.request(`/api/users/${userId}`);
  }

  async listUsers(): Promise<Array<{ user_id: string; username: string; email: string | null; created_at: string; is_active: boolean }>> {
    return this.request('/api/users/');
  }

  async deleteUser(userId: string): Promise<{ success: boolean; message: string }> {
    return this.request(`/api/users/${userId}`, { method: 'DELETE' });
  }

  async getUserPreferences(userId: string): Promise<UserPreferences> {
    return this.request<UserPreferences>(`/api/users/${userId}/preferences`);
  }

  async updateUserPreferences(
    userId: string,
    preferences: Partial<UserPreferences>
  ): Promise<UserPreferences> {
    return this.request<UserPreferences>(`/api/users/${userId}/preferences`, {
      method: 'PUT',
      body: JSON.stringify(preferences),
    });
  }

  // Calibration endpoints
  async startCalibration(userId: string, labels: string[]): Promise<{ session_id: string; user_id: string; labels: string[]; total_labels: number }> {
    return this.request('/api/calibration/start', {
      method: 'POST',
      body: JSON.stringify({ user_id: userId, labels }),
    });
  }

  async collectCalibrationSample(
    sessionId: string,
    signalData: number[][],
    label: string
  ): Promise<{ session_id: string; samples_collected: number; current_label: string }> {
    return this.request('/api/calibration/collect-sample', {
      method: 'POST',
      body: JSON.stringify({
        session_id: sessionId,
        signal_data: signalData,
        label,
      }),
    });
  }

  async finalizeCalibration(sessionId: string): Promise<CalibrationProfile> {
    return this.request<CalibrationProfile>('/api/calibration/finalize', {
      method: 'POST',
      body: JSON.stringify({ session_id: sessionId }),
    });
  }

  async getCalibrationProfile(userId: string): Promise<CalibrationProfile> {
    return this.request<CalibrationProfile>(`/api/calibration/profile/${userId}`);
  }

  async listCalibrationProfiles(): Promise<CalibrationProfile[]> {
    return this.request<CalibrationProfile[]>('/api/calibration/profiles');
  }

  async deleteCalibrationProfile(userId: string): Promise<{ success: boolean; message: string }> {
    return this.request(`/api/calibration/profile/${userId}`, {
      method: 'DELETE',
    });
  }

  // TTS endpoints
  async speakText(request: {
    text: string;
    provider?: string;
    voice_name?: string;
    language?: string;
    speaking_rate?: number;
    pitch?: number;
    volume_gain_db?: number;
  }): Promise<Blob> {
    const url = `${this.baseURL}/api/tts/speak`;
    const response = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      throw new Error(`TTS failed: ${response.statusText}`);
    }

    return await response.blob();
  }

  async getAvailableTTSProviders(): Promise<{
    available_providers: string[];
    default_provider: string;
  }> {
    return this.request('/api/tts/providers');
  }

  async testTTS(): Promise<Blob> {
    const url = `${this.baseURL}/api/tts/test`;
    const response = await fetch(url);

    if (!response.ok) {
      throw new Error(`TTS test failed: ${response.statusText}`);
    }

    return await response.blob();
  }

  // WebSocket connection
  createWebSocket(onMessage: (data: { type: string; text: string; confidence: number; latency_ms: number; timestamp: number }) => void, onError?: (error: Event) => void): WebSocket {
    const wsURL = this.baseURL.replace('http', 'ws') + '/api/inference/stream';
    const ws = new WebSocket(wsURL);

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data as string) as { type: string; text: string; confidence: number; latency_ms: number; timestamp: number };
        onMessage(data);
      } catch (error) {
        console.error('WebSocket message parse error:', error);
      }
    };

    ws.onerror = (error) => {
      console.error('WebSocket error:', error);
      if (onError) onError(error);
    };

    return ws;
  }
}

export const apiClient = new APIClient();

export type {
  ProcessSignalRequest,
  ProcessSignalResponse,
  TTSConfig,
  RecordingStatus,
  CalibrationProfile,
  UserPreferences,
};
