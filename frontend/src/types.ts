export type CreatureType =
  | 'plant'
  | 'small_herbivore'
  | 'large_herbivore'
  | 'predator'
  | 'apex_predator'
  // Water ecosystem
  | 'phytoplankton'
  | 'zooplankton'
  | 'small_fish'
  | 'large_fish'
  | 'shark';

export type EcosystemType = 'land' | 'water';

export interface Creature {
  id: string;
  type: CreatureType;
  x: number;
  y: number;
  energy: number;
  age: number;
  direction: number;
}

export interface Population {
  // Land
  plant?: number;
  small_herbivore?: number;
  large_herbivore?: number;
  predator?: number;
  apex_predator?: number;
  // Water
  phytoplankton?: number;
  zooplankton?: number;
  small_fish?: number;
  large_fish?: number;
  shark?: number;
}

export interface FertilityPatch {
  x: number;
  y: number;
  radius: number;
  intensity: number;
}

export interface SimulationState {
  tick: number;
  creatures: Creature[];
  population: Population;
  running: boolean;
  speed: number;
  fertility_patches?: FertilityPatch[];
  ecosystem?: EcosystemType;
}

export interface WorldConfig {
  width: number;
  height: number;
}

export const CREATURE_INFO: Record<
  CreatureType,
  { name: string; color: string; emoji: string; shape: 'circle' | 'triangle' | 'diamond'; ecosystem: EcosystemType }
> = {
  // Land ecosystem
  plant: { name: 'Plant', color: '#4ade80', emoji: '🌿', shape: 'circle', ecosystem: 'land' },
  small_herbivore: { name: 'Rabbit', color: '#60a5fa', emoji: '🐰', shape: 'triangle', ecosystem: 'land' },
  large_herbivore: { name: 'Deer', color: '#2dd4bf', emoji: '🦌', shape: 'triangle', ecosystem: 'land' },
  predator: { name: 'Fox', color: '#fb923c', emoji: '🦊', shape: 'diamond', ecosystem: 'land' },
  apex_predator: { name: 'Wolf', color: '#f87171', emoji: '🐺', shape: 'diamond', ecosystem: 'land' },
  // Water ecosystem
  phytoplankton: { name: 'Phytoplankton', color: '#34d399', emoji: '🦠', shape: 'circle', ecosystem: 'water' },
  zooplankton: { name: 'Zooplankton', color: '#a78bfa', emoji: '🔬', shape: 'circle', ecosystem: 'water' },
  small_fish: { name: 'Small Fish', color: '#38bdf8', emoji: '🐟', shape: 'triangle', ecosystem: 'water' },
  large_fish: { name: 'Tuna', color: '#0ea5e9', emoji: '🐠', shape: 'triangle', ecosystem: 'water' },
  shark: { name: 'Shark', color: '#64748b', emoji: '🦈', shape: 'diamond', ecosystem: 'water' },
};
