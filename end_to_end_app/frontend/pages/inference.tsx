'use client';

/**
 * Main Inference Page
 * Real-time sEMG signal processing and text-to-speech
 */

import React, { useState, useEffect, useCallback } from 'react';
import { SignalVisualizer } from '../components/SignalVisualizer';
import { TranscriptionDisplay } from '../components/TranscriptionDisplay';
import { ControlPanel } from '../components/ControlPanel';
import { CalibrationWizard } from '../components/CalibrationWizard';
import { useWebSocket } from '../hooks/useWebSocket';
import { useInference } from '../hooks/useInference';
import { apiClient } from '../services/apiClient';

interface TranscriptionEntry {
  text: string;
  confidence: number;
  timestamp: number;
}

export default function InferencePage() {
  const [userId] = useState('default_user');
  const [isRecording, setIsRecording] = useState(false);
  const [isPaused, setIsPaused] = useState(false);
  const [isHardwareConnected, setIsHardwareConnected] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [signalData, setSignalData] = useState<number[][]>([]);
  const [transcriptions, setTranscriptions] = useState<TranscriptionEntry[]>([]);
  const [showCalibration, setShowCalibration] = useState(false);
  const [performanceStats, setPerformanceStats] = useState<Record<string, number> | null>(null);
  const [signalIntervalRef, setSignalIntervalRef] = useState<NodeJS.Timeout | null>(null);

  const { isConnected: wsConnected, connect: wsConnect, disconnect: wsDisconnect } =
    useWebSocket({
      onMessage: (data) => {
        if (data.type === 'inference_result') {
          setTranscriptions((prev) => [
            ...prev,
            {
              text: data.text,
              confidence: data.confidence,
              timestamp: data.timestamp,
            },
          ]);
        }
      },
    });

  const { fetchPerformanceStats } = useInference({
    userId,
    autoSpeak: true,
  });

  const checkRecordingStatus = useCallback(async () => {
    try {
      const status = await apiClient.getRecordingStatus();
      setIsRecording(status.status === 'recording');
      setIsPaused(status.status === 'paused');
    } catch (error) {
      console.error('Failed to check recording status:', error);
    }
  }, []);

  const updatePerformanceStats = useCallback(async () => {
    try {
      const stats = await fetchPerformanceStats();
      setPerformanceStats(stats || null);
    } catch (error) {
      console.error('Failed to fetch performance stats:', error);
    }
  }, [fetchPerformanceStats]);

  useEffect(() => {
    // Initial hardware status check on mount
    const initialCheck = async () => {
      try {
        const status = await apiClient.getRecordingStatus();
        setIsHardwareConnected(status.is_connected);
      } catch (error) {
        console.error('Failed to check hardware status:', error);
      }
    };
    void initialCheck();

    const interval = setInterval(() => {
      if (isRecording) {
        void checkRecordingStatus();
        void updatePerformanceStats();
      }
    }, 1000);

    return () => clearInterval(interval);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [isRecording]);

  const startSignalSimulation = useCallback(() => {
    const interval = setInterval(() => {
      const newData = Array(50)
        .fill(0)
        .map(() =>
          Array(8)
            .fill(0)
            .map(() => Math.sin(Date.now() / 1000) * 0.5 + Math.random() * 0.2 - 0.1)
        );
      
      setSignalData((prev) => [...prev.slice(-150), ...newData]);
    }, 100);
    
    setSignalIntervalRef(interval);
  }, []);

  const stopSignalSimulation = useCallback(() => {
    if (signalIntervalRef) {
      clearInterval(signalIntervalRef);
      setSignalIntervalRef(null);
    }
  }, [signalIntervalRef]);

  const handleStartRecording = async () => {
    try {
      const newSessionId = `session_${new Date().getTime()}`;
      await apiClient.startRecording(newSessionId);
      setSessionId(newSessionId);
      setIsRecording(true);
      wsConnect();
      startSignalSimulation();
    } catch (error) {
      console.error('Failed to start recording:', error);
      alert('Failed to start recording');
    }
  };

  const handleStopRecording = async () => {
    try {
      await apiClient.stopRecording();
      setIsRecording(false);
      setSessionId(null);
      wsDisconnect();
      stopSignalSimulation();
    } catch (error) {
      console.error('Failed to stop recording:', error);
    }
  };

  const handlePauseRecording = async () => {
    try {
      await apiClient.pauseRecording();
      setIsPaused(true);
      stopSignalSimulation();
    } catch (error) {
      console.error('Failed to pause recording:', error);
    }
  };

  const handleResumeRecording = async () => {
    try {
      await apiClient.resumeRecording();
      setIsPaused(false);
      startSignalSimulation();
    } catch (error) {
      console.error('Failed to resume recording:', error);
    }
  };

  const handleInitializeHardware = async () => {
    try {
      await apiClient.initializeHardware();
      setIsHardwareConnected(true);
    } catch (error) {
      console.error('Failed to initialize hardware:', error);
      alert('Failed to initialize hardware');
    }
  };

  const handleOpenCalibration = () => {
    setShowCalibration(true);
  };

  const handleCalibrationComplete = () => {
    setShowCalibration(false);
    alert('Calibration completed successfully!');
  };

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 p-6">
      <div className="max-w-7xl mx-auto space-y-6">
        <header className="text-center">
          <h1 className="text-4xl font-bold text-gray-900 dark:text-gray-100 mb-2">
            sEMG Real-Time Inference
          </h1>
          <p className="text-gray-600 dark:text-gray-400">
            Surface Electromyography Signal Processing and Text-to-Speech
          </p>
        </header>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 space-y-6">
            <div>
              <h2 className="text-xl font-semibold mb-3 text-gray-900 dark:text-gray-100">
                Live Signal
              </h2>
              <SignalVisualizer data={signalData} width={800} height={400} channels={8} />
            </div>

            <TranscriptionDisplay
              entries={transcriptions}
              showConfidence={true}
              showTimestamp={true}
            />
          </div>

          <div className="space-y-6">
            <ControlPanel
              isRecording={isRecording}
              isConnected={isHardwareConnected}
              isPaused={isPaused}
              onStartRecording={handleStartRecording}
              onStopRecording={handleStopRecording}
              onPauseRecording={handlePauseRecording}
              onResumeRecording={handleResumeRecording}
              onInitialize={handleInitializeHardware}
              onOpenSettings={() => alert('Settings coming soon')}
              onOpenCalibration={handleOpenCalibration}
            />

            {performanceStats && (
              <div className="border rounded-lg p-4 bg-white dark:bg-gray-800">
                <h3 className="text-lg font-semibold mb-3 text-gray-900 dark:text-gray-100">
                  Performance Metrics
                </h3>
                <div className="space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span className="text-gray-600 dark:text-gray-400">Mean Latency:</span>
                    <span className="font-medium text-gray-900 dark:text-gray-100">
                      {performanceStats.mean_latency_ms?.toFixed(1) || 0} ms
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600 dark:text-gray-400">P95 Latency:</span>
                    <span className="font-medium text-gray-900 dark:text-gray-100">
                      {performanceStats.p95_latency_ms?.toFixed(1) || 0} ms
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600 dark:text-gray-400">WebSocket:</span>
                    <span
                      className={`font-medium ${
                        wsConnected ? 'text-green-500' : 'text-red-500'
                      }`}
                    >
                      {wsConnected ? 'Connected' : 'Disconnected'}
                    </span>
                  </div>
                </div>
              </div>
            )}

            <div className="border rounded-lg p-4 bg-white dark:bg-gray-800">
              <h3 className="text-lg font-semibold mb-3 text-gray-900 dark:text-gray-100">
                Session Info
              </h3>
              <div className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <span className="text-gray-600 dark:text-gray-400">User ID:</span>
                  <span className="font-medium text-gray-900 dark:text-gray-100">{userId}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600 dark:text-gray-400">Session ID:</span>
                  <span className="font-mono text-xs text-gray-900 dark:text-gray-100">
                    {sessionId || 'N/A'}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600 dark:text-gray-400">Transcriptions:</span>
                  <span className="font-medium text-gray-900 dark:text-gray-100">
                    {transcriptions.length}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {showCalibration && (
        <CalibrationWizard
          userId={userId}
          onComplete={handleCalibrationComplete}
          onCancel={() => setShowCalibration(false)}
        />
      )}
    </div>
  );
}
