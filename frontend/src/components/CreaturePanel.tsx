import React from 'react';
import { CreatureType, CREATURE_INFO, EcosystemType } from '../types';

interface CreaturePanelProps {
  selectedCreature: CreatureType | null;
  onSelect: (type: CreatureType | null) => void;
  ecosystem: EcosystemType;
}

const LAND_CREATURES: CreatureType[] = [
  'plant',
  'small_herbivore',
  'large_herbivore',
  'predator',
  'apex_predator',
];

const WATER_CREATURES: CreatureType[] = [
  'phytoplankton',
  'zooplankton',
  'small_fish',
  'large_fish',
  'shark',
];

export function CreaturePanel({ selectedCreature, onSelect, ecosystem }: CreaturePanelProps) {
  const creatures = ecosystem === 'water' ? WATER_CREATURES : LAND_CREATURES;

  return (
    <div style={styles.container}>
      <div style={styles.title}>Creatures</div>
      <div style={styles.grid}>
        {creatures.map((type) => {
          const info = CREATURE_INFO[type];
          const isSelected = selectedCreature === type;

          return (
            <button
              key={type}
              onClick={() => onSelect(isSelected ? null : type)}
              style={{
                ...styles.button,
                backgroundColor: isSelected ? info.color : 'rgba(255, 255, 255, 0.1)',
                borderColor: info.color,
                color: isSelected ? '#1a1a2e' : '#fff',
              }}
              title={`Click to place ${info.name}`}
            >
              <span style={styles.emoji}>{info.emoji}</span>
              <span style={styles.name}>{info.name}</span>
            </button>
          );
        })}
      </div>
      {selectedCreature && (
        <div style={styles.hint}>Click on canvas to place {CREATURE_INFO[selectedCreature].name}</div>
      )}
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
  grid: {
    display: 'flex',
    flexDirection: 'column',
    gap: '8px',
  },
  button: {
    display: 'flex',
    alignItems: 'center',
    gap: '10px',
    padding: '10px 14px',
    border: '2px solid',
    borderRadius: '6px',
    cursor: 'pointer',
    transition: 'all 0.2s ease',
    fontSize: '14px',
    fontWeight: 500,
  },
  emoji: {
    fontSize: '20px',
  },
  name: {
    flex: 1,
    textAlign: 'left',
  },
  hint: {
    marginTop: '12px',
    fontSize: '12px',
    color: '#888',
    fontStyle: 'italic',
  },
};
