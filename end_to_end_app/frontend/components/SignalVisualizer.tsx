'use client';

/**
 * Real-time sEMG Signal Visualizer
 */

import React, { useEffect, useRef } from 'react';

interface SignalVisualizerProps {
  data: number[][];
  width?: number;
  height?: number;
  channels?: number;
  showGrid?: boolean;
  color?: string;
}

export function SignalVisualizer({
  data,
  width = 800,
  height = 400,
  channels = 8,
  showGrid = true,
  color = '#3b82f6',
}: SignalVisualizerProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas || !data || data.length === 0) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    ctx.clearRect(0, 0, width, height);

    if (showGrid) {
      drawGrid(ctx, width, height, channels);
    }

    drawSignals(ctx, data, width, height, channels, color);
  }, [data, width, height, channels, showGrid, color]);

  return (
    <div className="border rounded-lg overflow-hidden bg-gray-900">
      <canvas
        ref={canvasRef}
        width={width}
        height={height}
        className="w-full h-auto"
      />
    </div>
  );
}

function drawGrid(
  ctx: CanvasRenderingContext2D,
  width: number,
  height: number,
  channels: number
) {
  ctx.strokeStyle = '#374151';
  ctx.lineWidth = 0.5;

  const channelHeight = height / channels;

  for (let i = 0; i <= channels; i++) {
    const y = i * channelHeight;
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(width, y);
    ctx.stroke();
  }

  for (let i = 0; i <= 10; i++) {
    const x = (width / 10) * i;
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, height);
    ctx.stroke();
  }
}

function drawSignals(
  ctx: CanvasRenderingContext2D,
  data: number[][],
  width: number,
  height: number,
  channels: number,
  color: string
) {
  const channelHeight = height / channels;

  for (let ch = 0; ch < Math.min(channels, data[0]?.length || 0); ch++) {
    ctx.strokeStyle = color;
    ctx.lineWidth = 1.5;
    ctx.beginPath();

    const centerY = (ch + 0.5) * channelHeight;
    const scale = channelHeight * 0.4;

    for (let x = 0; x < width; x++) {
      const dataIndex = Math.floor(x * (data.length / width));
      if (dataIndex >= data.length) break;

      const value = data[dataIndex][ch] || 0;
      const y = centerY - value * scale;

      if (x === 0) {
        ctx.moveTo(x, y);
      } else {
        ctx.lineTo(x, y);
      }
    }

    ctx.stroke();
  }

  ctx.fillStyle = '#9ca3af';
  ctx.font = '12px monospace';
  for (let ch = 0; ch < channels; ch++) {
    const y = (ch + 0.5) * channelHeight;
    ctx.fillText(`Ch ${ch + 1}`, 10, y - channelHeight * 0.35);
  }
}
