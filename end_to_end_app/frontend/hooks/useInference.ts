/**
 * Hook for managing inference state and operations
 */

import { useState, useCallback } from 'react';
import { apiClient, ProcessSignalRequest, ProcessSignalResponse } from '../services/apiClient';

interface UseInferenceOptions {
  userId?: string;
  autoSpeak?: boolean;
}

export function useInference(options: UseInferenceOptions = {}) {
  const { userId, autoSpeak = false } = options;
  const [isProcessing, setIsProcessing] = useState(false);
  const [lastResult, setLastResult] = useState<ProcessSignalResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [performanceStats, setPerformanceStats] = useState<Record<string, number> | null>(null);

  const processSignal = useCallback(async (signalData: number[][], ttsConfig?: Record<string, unknown>) => {
    setIsProcessing(true);
    setError(null);

    try {
      const request: ProcessSignalRequest = {
        signal_data: signalData,
        user_id: userId,
        speak_output: autoSpeak,
        tts_config: ttsConfig,
      };

      const result = await apiClient.processSignal(request);
      setLastResult(result);
      return result;
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Processing failed';
      setError(errorMessage);
      throw err;
    } finally {
      setIsProcessing(false);
    }
  }, [userId, autoSpeak]);

  const fetchPerformanceStats = useCallback(async () => {
    try {
      const stats = await apiClient.getPerformanceStats();
      setPerformanceStats(stats);
      return stats;
    } catch (err) {
      console.error('Failed to fetch performance stats:', err);
    }
  }, []);

  const loadModel = useCallback(async (modelPath: string) => {
    try {
      const result = await apiClient.loadModel(modelPath);
      return result;
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Model loading failed';
      setError(errorMessage);
      throw err;
    }
  }, []);

  const getModelStatus = useCallback(async () => {
    try {
      return await apiClient.getModelStatus();
    } catch (err) {
      console.error('Failed to get model status:', err);
    }
  }, []);

  return {
    isProcessing,
    lastResult,
    error,
    performanceStats,
    processSignal,
    fetchPerformanceStats,
    loadModel,
    getModelStatus,
  };
}
