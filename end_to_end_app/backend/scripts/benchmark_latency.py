"""
Performance Benchmarking Script
Measures latency for each stage of the pipeline
"""

import asyncio
import time
import numpy as np
from typing import List, Dict
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.inference_service import InferenceService, SignalProcessor, ModelInference
from services.tts_service import TTSService, TTSConfig, TTSProvider


class PerformanceBenchmark:
    def __init__(self, num_iterations: int = 100):
        self.num_iterations = num_iterations
        self.results: Dict[str, List[float]] = {
            "signal_preprocessing": [],
            "feature_extraction": [],
            "model_inference": [],
            "tts_synthesis": [],
            "end_to_end": [],
        }

    async def benchmark_signal_processing(self):
        """Benchmark signal preprocessing"""
        print("Benchmarking signal preprocessing...")
        processor = SignalProcessor(sample_rate=1000, window_size=200)
        
        for i in range(self.num_iterations):
            signal = np.random.randn(200, 8)
            
            start = time.time()
            processed = processor.preprocess_signal(signal)
            latency = (time.time() - start) * 1000
            
            self.results["signal_preprocessing"].append(latency)
            
            if (i + 1) % 20 == 0:
                print(f"  Processed {i + 1}/{self.num_iterations} samples")

    async def benchmark_feature_extraction(self):
        """Benchmark feature extraction"""
        print("\nBenchmarking feature extraction...")
        processor = SignalProcessor(sample_rate=1000, window_size=200)
        
        for i in range(self.num_iterations):
            signal = np.random.randn(200, 8)
            
            start = time.time()
            features = processor.extract_features(signal)
            latency = (time.time() - start) * 1000
            
            self.results["feature_extraction"].append(latency)
            
            if (i + 1) % 20 == 0:
                print(f"  Extracted features from {i + 1}/{self.num_iterations} samples")

    async def benchmark_model_inference(self):
        """Benchmark model inference"""
        print("\nBenchmarking model inference...")
        model_inference = ModelInference()
        
        if not model_inference.is_loaded():
            print("  Skipping: Model not loaded")
            return
        
        processor = SignalProcessor()
        
        for i in range(self.num_iterations):
            signal = np.random.randn(200, 8)
            features = processor.extract_features(signal)
            
            start = time.time()
            await model_inference.predict(features)
            latency = (time.time() - start) * 1000
            
            self.results["model_inference"].append(latency)
            
            if (i + 1) % 20 == 0:
                print(f"  Inference on {i + 1}/{self.num_iterations} samples")

    async def benchmark_tts(self):
        """Benchmark TTS synthesis"""
        print("\nBenchmarking TTS synthesis...")
        tts_service = TTSService()
        
        available_providers = tts_service.get_available_providers()
        if not available_providers:
            print("  Skipping: No TTS providers available")
            return
        
        config = TTSConfig(provider=available_providers[0])
        
        for i in range(min(10, self.num_iterations)):  # TTS is slower, fewer iterations
            start = time.time()
            try:
                await tts_service.synthesize_speech("Hello world", config)
                latency = (time.time() - start) * 1000
                self.results["tts_synthesis"].append(latency)
            except Exception as e:
                print(f"  TTS error: {e}")
                break
            
            print(f"  Synthesized {i + 1}/10 samples")

    async def benchmark_end_to_end(self):
        """Benchmark full pipeline"""
        print("\nBenchmarking end-to-end pipeline...")
        inference_service = InferenceService()
        
        for i in range(self.num_iterations):
            signal = np.random.randn(200, 8)
            
            start = time.time()
            result = await inference_service.process_signal_batch(signal)
            latency = (time.time() - start) * 1000
            
            self.results["end_to_end"].append(latency)
            
            if (i + 1) % 20 == 0:
                print(f"  Processed {i + 1}/{self.num_iterations} samples")

    def print_statistics(self):
        """Print benchmark statistics"""
        print("\n" + "=" * 60)
        print("PERFORMANCE BENCHMARK RESULTS")
        print("=" * 60)
        
        for stage, latencies in self.results.items():
            if not latencies:
                continue
            
            latencies_arr = np.array(latencies)
            
            print(f"\n{stage.replace('_', ' ').title()}:")
            print(f"  Samples:        {len(latencies)}")
            print(f"  Mean:           {np.mean(latencies_arr):.2f} ms")
            print(f"  Median:         {np.median(latencies_arr):.2f} ms")
            print(f"  Std Dev:        {np.std(latencies_arr):.2f} ms")
            print(f"  Min:            {np.min(latencies_arr):.2f} ms")
            print(f"  Max:            {np.max(latencies_arr):.2f} ms")
            print(f"  P95:            {np.percentile(latencies_arr, 95):.2f} ms")
            print(f"  P99:            {np.percentile(latencies_arr, 99):.2f} ms")
            
            # Calculate throughput
            if np.mean(latencies_arr) > 0:
                throughput = 1000 / np.mean(latencies_arr)
                print(f"  Throughput:     {throughput:.2f} samples/sec")
        
        print("\n" + "=" * 60)

    async def run_all_benchmarks(self):
        """Run all benchmarks"""
        print("Starting performance benchmarks...")
        print(f"Iterations per test: {self.num_iterations}\n")
        
        await self.benchmark_signal_processing()
        await self.benchmark_feature_extraction()
        await self.benchmark_model_inference()
        await self.benchmark_tts()
        await self.benchmark_end_to_end()
        
        self.print_statistics()


async def main():
    benchmark = PerformanceBenchmark(num_iterations=100)
    await benchmark.run_all_benchmarks()


if __name__ == "__main__":
    asyncio.run(main())
