import React, { useRef, useEffect } from 'react';
import { Population, CREATURE_INFO, CreatureType, EcosystemType } from '../types';

interface PopulationGraphProps {
  history: Population[];
  width?: number;
  height?: number;
  ecosystem?: EcosystemType;
}

const LAND_TYPES: CreatureType[] = [
  'plant',
  'small_herbivore',
  'large_herbivore',
  'predator',
  'apex_predator',
];

const WATER_TYPES: CreatureType[] = [
  'phytoplankton',
  'zooplankton',
  'small_fish',
  'large_fish',
  'shark',
];

export function PopulationGraph({ history, width = 800, height = 150, ecosystem = 'land' }: PopulationGraphProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const creatureTypes = ecosystem === 'water' ? WATER_TYPES : LAND_TYPES;

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    // Clear canvas
    ctx.fillStyle = '#1e1e2e';
    ctx.fillRect(0, 0, width, height);

    if (history.length < 2) return;

    // Find max population for scaling (log scale)
    let maxPop = 10;
    for (const pop of history) {
      for (const type of creatureTypes) {
        const val = pop[type] || 0;
        if (val > maxPop) maxPop = val;
      }
    }

    // Log scale helpers
    const minLog = 0; // log10(1) = 0
    const maxLog = Math.log10(Math.max(maxPop, 10));
    const logRange = maxLog - minLog;

    const valueToY = (val: number, graphHeight: number, topPadding: number) => {
      if (val <= 0) return topPadding + graphHeight; // Bottom of graph
      const logVal = Math.log10(Math.max(val, 1));
      const normalized = (logVal - minLog) / logRange;
      return topPadding + graphHeight - normalized * graphHeight;
    };

    const padding = { left: 40, right: 10, top: 10, bottom: 25 };
    const graphWidth = width - padding.left - padding.right;
    const graphHeight = height - padding.top - padding.bottom;

    // Draw log scale grid lines
    ctx.strokeStyle = '#333';
    ctx.lineWidth = 1;
    const logLabels = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000].filter(v => v <= maxPop * 1.2);

    for (const labelVal of logLabels) {
      const y = valueToY(labelVal, graphHeight, padding.top);
      if (y >= padding.top && y <= height - padding.bottom) {
        ctx.beginPath();
        ctx.moveTo(padding.left, y);
        ctx.lineTo(width - padding.right, y);
        ctx.stroke();

        // Y-axis labels
        ctx.fillStyle = '#666';
        ctx.font = '10px monospace';
        ctx.textAlign = 'right';
        ctx.fillText(labelVal.toString(), padding.left - 5, y + 3);
      }
    }

    // Draw lines for each creature type
    const dataPoints = Math.min(history.length, 300); // Show last 300 ticks
    const startIdx = Math.max(0, history.length - dataPoints);
    const xStep = graphWidth / (dataPoints - 1);

    for (const type of creatureTypes) {
      ctx.strokeStyle = CREATURE_INFO[type].color;
      ctx.lineWidth = 2;
      ctx.beginPath();

      let firstPoint = true;
      for (let i = 0; i < dataPoints; i++) {
        const pop = history[startIdx + i];
        const val = pop[type] || 0;
        const x = padding.left + i * xStep;
        const y = valueToY(val, graphHeight, padding.top);

        if (firstPoint) {
          ctx.moveTo(x, y);
          firstPoint = false;
        } else {
          ctx.lineTo(x, y);
        }
      }
      ctx.stroke();
    }

    // Draw axis
    ctx.strokeStyle = '#555';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(padding.left, padding.top);
    ctx.lineTo(padding.left, height - padding.bottom);
    ctx.lineTo(width - padding.right, height - padding.bottom);
    ctx.stroke();

  }, [history, width, height, ecosystem, creatureTypes]);

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <span style={styles.title}>Population (log scale)</span>
        <div style={styles.legend}>
          {creatureTypes.map((type) => (
            <div key={type} style={styles.legendItem}>
              <span
                style={{
                  ...styles.legendColor,
                  backgroundColor: CREATURE_INFO[type].color,
                }}
              />
              <span style={styles.legendLabel}>{CREATURE_INFO[type].emoji}</span>
            </div>
          ))}
        </div>
      </div>
      <canvas
        ref={canvasRef}
        width={width}
        height={height}
        style={styles.canvas}
      />
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  container: {
    backgroundColor: '#1e1e2e',
    borderRadius: '8px',
    overflow: 'hidden',
  },
  header: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: '8px 12px',
    backgroundColor: 'rgba(255, 255, 255, 0.05)',
  },
  title: {
    fontSize: '12px',
    color: '#aaa',
    textTransform: 'uppercase',
    letterSpacing: '1px',
  },
  legend: {
    display: 'flex',
    gap: '12px',
  },
  legendItem: {
    display: 'flex',
    alignItems: 'center',
    gap: '4px',
  },
  legendColor: {
    width: '12px',
    height: '3px',
    borderRadius: '1px',
  },
  legendLabel: {
    fontSize: '12px',
  },
  canvas: {
    display: 'block',
  },
};
