'use client';

/**
 * Control Panel Component
 */

import React from 'react';

interface ControlPanelProps {
  isRecording: boolean;
  isConnected: boolean;
  onStartRecording: () => void;
  onStopRecording: () => void;
  onPauseRecording: () => void;
  onResumeRecording: () => void;
  onInitialize: () => void;
  onOpenSettings: () => void;
  onOpenCalibration: () => void;
  isPaused?: boolean;
}

export function ControlPanel({
  isRecording,
  isConnected,
  onStartRecording,
  onStopRecording,
  onPauseRecording,
  onResumeRecording,
  onInitialize,
  onOpenSettings,
  onOpenCalibration,
  isPaused = false,
}: ControlPanelProps) {
  return (
    <div className="border rounded-lg p-6 bg-white dark:bg-gray-800">
      <h3 className="text-lg font-semibold mb-4 text-gray-900 dark:text-gray-100">
        Control Panel
      </h3>
      
      <div className="space-y-4">
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2">
            <div
              className={`w-3 h-3 rounded-full ${
                isConnected ? 'bg-green-500' : 'bg-red-500'
              }`}
            />
            <span className="text-sm text-gray-600 dark:text-gray-400">
              {isConnected ? 'Connected' : 'Disconnected'}
            </span>
          </div>
          
          {!isConnected && (
            <button
              onClick={onInitialize}
              className="px-3 py-1 text-sm bg-blue-500 text-white rounded hover:bg-blue-600 transition-colors"
            >
              Initialize Hardware
            </button>
          )}
        </div>

        <div className="flex flex-wrap gap-2">
          {!isRecording ? (
            <button
              onClick={onStartRecording}
              disabled={!isConnected}
              className="px-6 py-3 bg-green-500 text-white rounded-lg hover:bg-green-600 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors font-medium"
            >
              Start Recording
            </button>
          ) : (
            <>
              <button
                onClick={onStopRecording}
                className="px-6 py-3 bg-red-500 text-white rounded-lg hover:bg-red-600 transition-colors font-medium"
              >
                Stop Recording
              </button>
              
              {!isPaused ? (
                <button
                  onClick={onPauseRecording}
                  className="px-6 py-3 bg-yellow-500 text-white rounded-lg hover:bg-yellow-600 transition-colors font-medium"
                >
                  Pause
                </button>
              ) : (
                <button
                  onClick={onResumeRecording}
                  className="px-6 py-3 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors font-medium"
                >
                  Resume
                </button>
              )}
            </>
          )}
        </div>

        <div className="pt-4 border-t border-gray-200 dark:border-gray-700">
          <div className="flex flex-wrap gap-2">
            <button
              onClick={onOpenSettings}
              className="px-4 py-2 bg-gray-200 dark:bg-gray-700 text-gray-800 dark:text-gray-200 rounded hover:bg-gray-300 dark:hover:bg-gray-600 transition-colors"
            >
              Settings
            </button>
            
            <button
              onClick={onOpenCalibration}
              className="px-4 py-2 bg-gray-200 dark:bg-gray-700 text-gray-800 dark:text-gray-200 rounded hover:bg-gray-300 dark:hover:bg-gray-600 transition-colors"
            >
              Calibration
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
