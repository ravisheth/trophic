import React, { useState } from 'react';

interface TuningPanelProps {
  onUpdateConfig: (creatureType: string, param: string, value: number) => void;
}

interface SliderConfig {
  label: string;
  creatureType: string;
  param: string;
  min: number;
  max: number;
  step: number;
  defaultValue: number;
}

const SLIDERS: SliderConfig[] = [
  {
    label: 'Plant Growth',
    creatureType: 'plant',
    param: 'reproduction_chance',
    min: 0.005,
    max: 0.05,
    step: 0.005,
    defaultValue: 0.01,
  },
  {
    label: 'Plant Spread',
    creatureType: 'plant',
    param: 'spread_radius',
    min: 10,
    max: 60,
    step: 5,
    defaultValue: 30,
  },
  {
    label: 'Herbivore Energy Cost',
    creatureType: 'small_herbivore',
    param: 'energy_cost',
    min: 0.1,
    max: 0.5,
    step: 0.05,
    defaultValue: 0.2,
  },
  {
    label: 'Herbivore Vision',
    creatureType: 'small_herbivore',
    param: 'vision_range',
    min: 30,
    max: 120,
    step: 10,
    defaultValue: 60,
  },
  {
    label: 'Predator Energy Cost',
    creatureType: 'predator',
    param: 'energy_cost',
    min: 0.1,
    max: 0.6,
    step: 0.05,
    defaultValue: 0.3,
  },
  {
    label: 'Predator Vision',
    creatureType: 'predator',
    param: 'vision_range',
    min: 50,
    max: 150,
    step: 10,
    defaultValue: 100,
  },
];

export function TuningPanel({ onUpdateConfig }: TuningPanelProps) {
  const [values, setValues] = useState<Record<string, number>>(() => {
    const initial: Record<string, number> = {};
    SLIDERS.forEach((s) => {
      initial[`${s.creatureType}.${s.param}`] = s.defaultValue;
    });
    return initial;
  });

  const handleChange = (slider: SliderConfig, value: number) => {
    const key = `${slider.creatureType}.${slider.param}`;
    setValues((prev) => ({ ...prev, [key]: value }));
    onUpdateConfig(slider.creatureType, slider.param, value);
  };

  return (
    <div style={styles.container}>
      <div style={styles.title}>Tuning</div>
      {SLIDERS.map((slider) => {
        const key = `${slider.creatureType}.${slider.param}`;
        const value = values[key];
        return (
          <div key={key} style={styles.sliderGroup}>
            <label style={styles.label}>
              {slider.label}: {value.toFixed(slider.step < 1 ? 2 : 0)}
            </label>
            <input
              type="range"
              min={slider.min}
              max={slider.max}
              step={slider.step}
              value={value}
              onChange={(e) => handleChange(slider, parseFloat(e.target.value))}
              style={styles.slider}
            />
          </div>
        );
      })}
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
  sliderGroup: {
    marginBottom: '12px',
  },
  label: {
    fontSize: '12px',
    color: '#aaa',
    display: 'block',
    marginBottom: '4px',
  },
  slider: {
    width: '100%',
    cursor: 'pointer',
  },
};
