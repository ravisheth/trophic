import React from 'react';

interface ControlsProps {
  running: boolean;
  speed: number;
  onPause: () => void;
  onResume: () => void;
  onReset: () => void;
  onSpeedChange: (speed: number) => void;
}

export function Controls({
  running = true,
  speed = 1,
  onPause,
  onResume,
  onReset,
  onSpeedChange,
}: ControlsProps) {
  const displaySpeed = speed ?? 1;

  return (
    <div style={styles.container}>
      <div style={styles.title}>Controls</div>

      <div style={styles.buttonGroup}>
        <button
          onClick={running ? onPause : onResume}
          style={{
            ...styles.button,
            ...styles.primaryButton,
            backgroundColor: running ? '#f59e0b' : '#22c55e',
          }}
        >
          {running ? 'Pause' : 'Play'}
        </button>

        <button onClick={onReset} style={{ ...styles.button, ...styles.dangerButton }}>
          Reset
        </button>
      </div>

      <div style={styles.speedControl}>
        <label style={styles.label}>Speed: {displaySpeed.toFixed(1)}x</label>
        <input
          type="range"
          min="0.5"
          max="3"
          step="0.1"
          value={displaySpeed}
          onChange={(e) => onSpeedChange(parseFloat(e.target.value))}
          style={styles.slider}
        />
      </div>
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  container: {
    padding: '16px',
    backgroundColor: 'rgba(255, 255, 255, 0.05)',
    borderRadius: '8px',
  },
  title: {
    fontSize: '14px',
    fontWeight: 'bold',
    marginBottom: '12px',
    color: '#aaa',
    textTransform: 'uppercase',
    letterSpacing: '1px',
  },
  buttonGroup: {
    display: 'flex',
    gap: '8px',
    marginBottom: '16px',
  },
  button: {
    flex: 1,
    padding: '10px 16px',
    border: 'none',
    borderRadius: '6px',
    cursor: 'pointer',
    fontSize: '14px',
    fontWeight: 'bold',
    transition: 'all 0.2s ease',
  },
  primaryButton: {
    color: '#fff',
  },
  dangerButton: {
    backgroundColor: 'rgba(239, 68, 68, 0.2)',
    color: '#ef4444',
    border: '1px solid #ef4444',
  },
  speedControl: {
    display: 'flex',
    flexDirection: 'column',
    gap: '8px',
  },
  label: {
    fontSize: '13px',
    color: '#aaa',
  },
  slider: {
    width: '100%',
    cursor: 'pointer',
  },
};
