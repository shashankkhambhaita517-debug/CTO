'use client';

/**
 * Calibration Wizard Component
 */

import React, { useState } from 'react';
import { apiClient } from '../services/apiClient';

interface CalibrationWizardProps {
  userId: string;
  onComplete: () => void;
  onCancel: () => void;
}

export function CalibrationWizard({
  userId,
  onComplete,
  onCancel,
}: CalibrationWizardProps) {
  const [step, setStep] = useState<'setup' | 'collecting' | 'finalizing' | 'complete'>('setup');
  const [labels, setLabels] = useState<string[]>(['hello', 'yes', 'no', 'thank you']);
  const [newLabel, setNewLabel] = useState('');
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [currentLabelIndex, setCurrentLabelIndex] = useState(0);
  const [samplesCollected, setSamplesCollected] = useState(0);
  const [samplesPerLabel] = useState(5);
  const [isCollecting, setIsCollecting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const addLabel = () => {
    if (newLabel.trim() && !labels.includes(newLabel.trim())) {
      setLabels([...labels, newLabel.trim()]);
      setNewLabel('');
    }
  };

  const removeLabel = (label: string) => {
    setLabels(labels.filter(l => l !== label));
  };

  const startCalibration = async () => {
    try {
      setError(null);
      const result = await apiClient.startCalibration(userId, labels);
      setSessionId(result.session_id);
      setStep('collecting');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to start calibration');
    }
  };

  const collectSample = async () => {
    if (!sessionId) return;

    try {
      setIsCollecting(true);
      setError(null);

      const simulatedSignal = Array(100).fill(0).map(() =>
        Array(8).fill(0).map(() => Math.random() * 2 - 1)
      );

      await apiClient.collectCalibrationSample(
        sessionId,
        simulatedSignal,
        labels[currentLabelIndex]
      );

      setSamplesCollected(prev => prev + 1);

      if ((samplesCollected + 1) % samplesPerLabel === 0) {
        if (currentLabelIndex < labels.length - 1) {
          setCurrentLabelIndex(prev => prev + 1);
        } else {
          await finalizeCalibration();
        }
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to collect sample');
    } finally {
      setIsCollecting(false);
    }
  };

  const finalizeCalibration = async () => {
    if (!sessionId) return;

    try {
      setStep('finalizing');
      setError(null);
      await apiClient.finalizeCalibration(sessionId);
      setStep('complete');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to finalize calibration');
    }
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white dark:bg-gray-800 rounded-lg p-6 max-w-2xl w-full mx-4 max-h-[90vh] overflow-y-auto">
        <h2 className="text-2xl font-bold mb-4 text-gray-900 dark:text-gray-100">
          Calibration Wizard
        </h2>

        {error && (
          <div className="mb-4 p-3 bg-red-100 dark:bg-red-900 text-red-700 dark:text-red-200 rounded">
            {error}
          </div>
        )}

        {step === 'setup' && (
          <div className="space-y-4">
            <p className="text-gray-600 dark:text-gray-400">
              Configure the words or phrases you want to calibrate for:
            </p>

            <div className="space-y-2">
              <div className="flex gap-2">
                <input
                  type="text"
                  value={newLabel}
                  onChange={(e) => setNewLabel(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && addLabel()}
                  placeholder="Add a label..."
                  className="flex-1 px-3 py-2 border rounded dark:bg-gray-700 dark:border-gray-600 dark:text-gray-100"
                />
                <button
                  onClick={addLabel}
                  className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600"
                >
                  Add
                </button>
              </div>

              <div className="flex flex-wrap gap-2">
                {labels.map((label) => (
                  <div
                    key={label}
                    className="px-3 py-1 bg-gray-200 dark:bg-gray-700 rounded flex items-center gap-2"
                  >
                    <span className="text-gray-800 dark:text-gray-200">{label}</span>
                    <button
                      onClick={() => removeLabel(label)}
                      className="text-red-500 hover:text-red-700"
                    >
                      ×
                    </button>
                  </div>
                ))}
              </div>
            </div>

            <p className="text-sm text-gray-500 dark:text-gray-400">
              You will collect {samplesPerLabel} samples for each label.
            </p>

            <div className="flex justify-end gap-2 pt-4">
              <button
                onClick={onCancel}
                className="px-4 py-2 bg-gray-200 dark:bg-gray-700 text-gray-800 dark:text-gray-200 rounded hover:bg-gray-300 dark:hover:bg-gray-600"
              >
                Cancel
              </button>
              <button
                onClick={startCalibration}
                disabled={labels.length === 0}
                className="px-4 py-2 bg-green-500 text-white rounded hover:bg-green-600 disabled:bg-gray-400"
              >
                Start Calibration
              </button>
            </div>
          </div>
        )}

        {step === 'collecting' && (
          <div className="space-y-4">
            <div className="space-y-2">
              <div className="flex justify-between text-sm text-gray-600 dark:text-gray-400">
                <span>
                  Label {currentLabelIndex + 1} of {labels.length}
                </span>
                <span>
                  Sample {(samplesCollected % samplesPerLabel) + 1} of {samplesPerLabel}
                </span>
              </div>
              
              <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2">
                <div
                  className="bg-blue-500 h-2 rounded-full transition-all"
                  style={{
                    width: `${(samplesCollected / (labels.length * samplesPerLabel)) * 100}%`
                  }}
                />
              </div>
            </div>

            <div className="p-6 bg-gray-100 dark:bg-gray-700 rounded text-center">
              <p className="text-2xl font-bold text-gray-900 dark:text-gray-100 mb-2">
                Say: &ldquo;{labels[currentLabelIndex]}&rdquo;
              </p>
              <p className="text-gray-600 dark:text-gray-400 text-sm">
                Perform the gesture and click the button below
              </p>
            </div>

            <button
              onClick={collectSample}
              disabled={isCollecting}
              className="w-full px-6 py-3 bg-blue-500 text-white rounded-lg hover:bg-blue-600 disabled:bg-gray-400 font-medium text-lg"
            >
              {isCollecting ? 'Collecting...' : 'Collect Sample'}
            </button>
          </div>
        )}

        {step === 'finalizing' && (
          <div className="text-center py-8">
            <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-blue-500 mx-auto mb-4" />
            <p className="text-gray-600 dark:text-gray-400">
              Processing calibration data...
            </p>
          </div>
        )}

        {step === 'complete' && (
          <div className="space-y-4">
            <div className="text-center py-8">
              <div className="text-6xl mb-4">✓</div>
              <h3 className="text-xl font-bold text-gray-900 dark:text-gray-100 mb-2">
                Calibration Complete!
              </h3>
              <p className="text-gray-600 dark:text-gray-400">
                Your personalized model has been trained successfully.
              </p>
            </div>

            <button
              onClick={onComplete}
              className="w-full px-6 py-3 bg-green-500 text-white rounded-lg hover:bg-green-600 font-medium"
            >
              Finish
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
