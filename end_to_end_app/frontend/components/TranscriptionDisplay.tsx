'use client';

/**
 * Transcription Display Component
 */

import React from 'react';

interface TranscriptionEntry {
  text: string;
  confidence: number;
  timestamp: number;
}

interface TranscriptionDisplayProps {
  entries: TranscriptionEntry[];
  maxEntries?: number;
  showConfidence?: boolean;
  showTimestamp?: boolean;
}

export function TranscriptionDisplay({
  entries,
  maxEntries = 50,
  showConfidence = true,
  showTimestamp = false,
}: TranscriptionDisplayProps) {
  const displayEntries = entries.slice(-maxEntries);

  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 0.8) return 'text-green-500';
    if (confidence >= 0.6) return 'text-yellow-500';
    return 'text-red-500';
  };

  const formatTimestamp = (timestamp: number) => {
    const date = new Date(timestamp * 1000);
    return date.toLocaleTimeString();
  };

  return (
    <div className="border rounded-lg p-4 bg-gray-50 dark:bg-gray-900">
      <h3 className="text-lg font-semibold mb-3 text-gray-900 dark:text-gray-100">
        Transcription
      </h3>
      
      <div className="space-y-2 max-h-96 overflow-y-auto">
        {displayEntries.length === 0 ? (
          <p className="text-gray-500 dark:text-gray-400 text-center py-8">
            No transcriptions yet. Start recording to see results.
          </p>
        ) : (
          displayEntries.map((entry, index) => (
            <div
              key={index}
              className="p-3 bg-white dark:bg-gray-800 rounded border border-gray-200 dark:border-gray-700"
            >
              <div className="flex items-start justify-between gap-2">
                <span className="flex-1 text-gray-900 dark:text-gray-100">
                  {entry.text}
                </span>
                
                {showConfidence && (
                  <span
                    className={`text-sm font-medium ${getConfidenceColor(
                      entry.confidence
                    )}`}
                  >
                    {(entry.confidence * 100).toFixed(0)}%
                  </span>
                )}
              </div>
              
              {showTimestamp && (
                <span className="text-xs text-gray-500 dark:text-gray-400 mt-1 block">
                  {formatTimestamp(entry.timestamp)}
                </span>
              )}
            </div>
          ))
        )}
      </div>
      
      {displayEntries.length > 0 && (
        <div className="mt-3 pt-3 border-t border-gray-200 dark:border-gray-700">
          <div className="flex justify-between text-sm text-gray-600 dark:text-gray-400">
            <span>Total: {displayEntries.length} predictions</span>
            <span>
              Avg confidence:{' '}
              {(
                displayEntries.reduce((sum, e) => sum + e.confidence, 0) /
                displayEntries.length
              ).toFixed(2)}
            </span>
          </div>
        </div>
      )}
    </div>
  );
}
