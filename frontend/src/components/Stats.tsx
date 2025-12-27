import React from 'react';
import { Population, CREATURE_INFO, CreatureType, EcosystemType } from '../types';

interface StatsProps {
  population: Population;
  tick: number;
  connected: boolean;
  ecosystem?: EcosystemType;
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

export function Stats({ population = {}, tick = 0, connected = false, ecosystem = 'land' }: StatsProps) {
  const pop = population ?? {};
  const creatureOrder = ecosystem === 'water' ? WATER_CREATURES : LAND_CREATURES;
  const total = creatureOrder.reduce((sum, type) => sum + (pop[type] || 0), 0);

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <div style={styles.title}>Population</div>
        <div
          style={{
            ...styles.status,
            backgroundColor: connected ? '#22c55e' : '#ef4444',
          }}
        />
      </div>

      <div style={styles.tickInfo}>Tick: {tick}</div>

      <div style={styles.stats}>
        {creatureOrder.map((type) => {
          const info = CREATURE_INFO[type];
          const count = pop[type] || 0;

          return (
            <div key={type} style={styles.statRow}>
              <span style={styles.emoji}>{info.emoji}</span>
              <span style={styles.statName}>{info.name}</span>
              <span style={{ ...styles.statCount, color: info.color }}>{count}</span>
            </div>
          );
        })}
      </div>

      <div style={styles.total}>
        Total: <strong>{total}</strong>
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
  header: {
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'space-between',
    marginBottom: '8px',
  },
  title: {
    fontSize: '14px',
    fontWeight: 'bold',
    color: '#aaa',
    textTransform: 'uppercase',
    letterSpacing: '1px',
  },
  status: {
    width: '10px',
    height: '10px',
    borderRadius: '50%',
  },
  tickInfo: {
    fontSize: '12px',
    color: '#666',
    marginBottom: '12px',
  },
  stats: {
    display: 'flex',
    flexDirection: 'column',
    gap: '6px',
  },
  statRow: {
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
  },
  emoji: {
    fontSize: '16px',
    width: '24px',
  },
  statName: {
    flex: 1,
    fontSize: '13px',
    color: '#ccc',
  },
  statCount: {
    fontWeight: 'bold',
    fontSize: '14px',
    fontFamily: 'monospace',
  },
  total: {
    marginTop: '12px',
    paddingTop: '12px',
    borderTop: '1px solid rgba(255, 255, 255, 0.1)',
    fontSize: '14px',
    color: '#aaa',
  },
};
