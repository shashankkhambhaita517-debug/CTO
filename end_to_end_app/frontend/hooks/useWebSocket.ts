/**
 * WebSocket hook for real-time inference streaming
 */

import { useEffect, useRef, useState, useCallback } from 'react';
import { apiClient } from '../services/apiClient';

interface InferenceResult {
  type: string;
  text: string;
  confidence: number;
  latency_ms: number;
  timestamp: number;
}

interface UseWebSocketOptions {
  onMessage?: (data: InferenceResult) => void;
  onError?: (error: Event) => void;
  autoConnect?: boolean;
}

export function useWebSocket(options: UseWebSocketOptions = {}) {
  const { onMessage, onError, autoConnect = false } = options;
  const [isConnected, setIsConnected] = useState(false);
  const [lastMessage, setLastMessage] = useState<InferenceResult | null>(null);
  const wsRef = useRef<WebSocket | null>(null);

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      console.log('WebSocket already connected');
      return;
    }

    const ws = apiClient.createWebSocket(
      (data: InferenceResult) => {
        setLastMessage(data);
        onMessage?.(data);
      },
      (error) => {
        console.error('WebSocket error:', error);
        setIsConnected(false);
        onError?.(error);
      }
    );

    ws.onopen = () => {
      console.log('WebSocket connected');
      setIsConnected(true);
    };

    ws.onclose = () => {
      console.log('WebSocket disconnected');
      setIsConnected(false);
    };

    wsRef.current = ws;
  }, [onMessage, onError]);

  const disconnect = useCallback(() => {
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
      setIsConnected(false);
    }
  }, []);

  const sendSignalData = useCallback((signalData: number[][]) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ signal_data: signalData }));
    } else {
      console.warn('WebSocket not connected');
    }
  }, []);

  useEffect(() => {
    if (autoConnect) {
      connect();
    }

    return () => {
      disconnect();
    };
  }, [autoConnect, connect, disconnect]);

  return {
    isConnected,
    lastMessage,
    connect,
    disconnect,
    sendSignalData,
  };
}
