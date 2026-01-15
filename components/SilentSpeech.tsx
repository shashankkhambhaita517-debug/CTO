'use client';

import React, { useState, useEffect, useRef } from 'react';
import { SEMGProcessor, Language, PredictionResult } from '../lib/semg/processor';
import { SpeechService } from '../lib/speech-service';

export default function SilentSpeech() {
  const [isListening, setIsListening] = useState(false);
  const [language, setLanguage] = useState<Language>('en');
  const [lastPrediction, setLastPrediction] = useState<PredictionResult | null>(null);
  const [signals, setSignals] = useState<number[]>(new Array(8).fill(0));
  
  const processorRef = useRef<SEMGProcessor | null>(null);
  const speechServiceRef = useRef<SpeechService | null>(null);
  const animationRef = useRef<number | null>(null);

  useEffect(() => {
    processorRef.current = new SEMGProcessor(language);
    speechServiceRef.current = new SpeechService();
    
    return () => {
      if (animationRef.current) cancelAnimationFrame(animationRef.current);
    };
  }, [language]);

  const toggleListening = () => {
    setIsListening(!isListening);
    if (!isListening) {
      startSimulatingSignals();
    } else {
      if (animationRef.current) cancelAnimationFrame(animationRef.current);
    }
  };

  const startSimulatingSignals = () => {
    const simulate = () => {
      // Generate random sEMG-like signals (0-1 range)
      const newSignals = new Array(8).fill(0).map(() => Math.random() * Math.sin(Date.now() / 100) + Math.random());
      setSignals(newSignals);

      if (processorRef.current) {
        const result = processorRef.current.processFrame(newSignals);
        if (result && Math.random() > 0.98) { // Simulate finding a word occasionally
          setLastPrediction(result);
          speechServiceRef.current?.speak(result.text, result.language);
        }
      }

      animationRef.current = requestAnimationFrame(simulate);
    };
    simulate();
  };

  return (
    <div className="flex flex-col gap-8 w-full max-w-2xl p-6 bg-white dark:bg-zinc-900 rounded-2xl shadow-xl border border-zinc-200 dark:border-zinc-800">
      <div className="flex justify-between items-center">
        <h2 className="text-xl font-bold text-zinc-800 dark:text-zinc-100">AlterEgo Prototype</h2>
        <div className="flex gap-2">
          <button 
            onClick={() => setLanguage('en')}
            className={`px-3 py-1 rounded-full text-sm font-medium transition-colors ${language === 'en' ? 'bg-blue-600 text-white' : 'bg-zinc-100 dark:bg-zinc-800 text-zinc-600'}`}
          >
            English
          </button>
          <button 
            onClick={() => setLanguage('hi')}
            className={`px-3 py-1 rounded-full text-sm font-medium transition-colors ${language === 'hi' ? 'bg-orange-600 text-white' : 'bg-zinc-100 dark:bg-zinc-800 text-zinc-600'}`}
          >
            हिन्दी
          </button>
        </div>
      </div>

      {/* Signal Visualizer */}
      <div className="grid grid-cols-8 gap-2 h-32 items-end bg-zinc-50 dark:bg-black p-4 rounded-lg border border-zinc-100 dark:border-zinc-800">
        {signals.map((s, i) => (
          <div 
            key={i} 
            className="bg-blue-500 dark:bg-blue-400 rounded-t-sm transition-all duration-75"
            style={{ height: `${Math.max(10, s * 100)}%` }}
          />
        ))}
      </div>

      <div className="flex flex-col items-center gap-4">
        <button
          onClick={toggleListening}
          className={`w-20 h-20 rounded-full flex items-center justify-center transition-all ${isListening ? 'bg-red-500 animate-pulse shadow-lg shadow-red-500/50' : 'bg-blue-600 hover:bg-blue-700'}`}
        >
          {isListening ? (
             <div className="w-6 h-6 bg-white rounded-sm" />
          ) : (
            <div className="w-0 h-0 border-t-[12px] border-t-transparent border-l-[20px] border-l-white border-b-[12px] border-b-transparent ml-1" />
          )}
        </button>
        <p className="text-sm font-medium text-zinc-500">
          {isListening ? 'Subvocalization active...' : 'Press to start sensing'}
        </p>
      </div>

      {/* Prediction Output */}
      <div className="min-h-[100px] flex flex-col items-center justify-center border-t border-zinc-100 dark:border-zinc-800 pt-6">
        {lastPrediction ? (
          <div className="text-center animate-in fade-in slide-in-from-bottom-2">
            <p className="text-zinc-400 text-xs uppercase tracking-widest mb-1">Detected Speech</p>
            <p className="text-4xl font-bold text-zinc-900 dark:text-white">
              {lastPrediction.text}
            </p>
            <p className="text-zinc-500 text-sm mt-1">
              Confidence: {(lastPrediction.confidence * 100).toFixed(1)}%
            </p>
          </div>
        ) : (
          <p className="text-zinc-400 italic">No speech detected yet</p>
        )}
      </div>
    </div>
  );
}
