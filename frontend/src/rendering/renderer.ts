import { Creature, CREATURE_INFO, CreatureType, FertilityPatch } from '../types';

interface TrailPoint {
  x: number;
  y: number;
  age: number;
  color: string;
}

const trails: Map<string, TrailPoint[]> = new Map();
const MAX_TRAIL_LENGTH = 20;
const TRAIL_LIFETIME = 30;

// Store fertility patches for rendering
let cachedFertilityPatches: FertilityPatch[] = [];
let currentEcosystem: 'land' | 'water' = 'land';

export function setFertilityPatches(patches: FertilityPatch[]) {
  cachedFertilityPatches = patches;
}

export function setEcosystem(ecosystem: 'land' | 'water') {
  currentEcosystem = ecosystem;
}

export function renderSimulation(
  ctx: CanvasRenderingContext2D,
  creatures: Creature[],
  width: number,
  height: number
) {
  // Clear canvas with ecosystem-appropriate background
  const gradient = ctx.createLinearGradient(0, 0, 0, height);

  if (currentEcosystem === 'water') {
    // Ocean depth gradient - light blue at top, dark blue at bottom
    gradient.addColorStop(0, '#0c4a6e');  // Light surface water
    gradient.addColorStop(0.3, '#075985');
    gradient.addColorStop(0.6, '#0369a1');
    gradient.addColorStop(1, '#082f49');   // Deep water
  } else {
    // Land - dark gradient
    gradient.addColorStop(0, '#0a0a15');
    gradient.addColorStop(1, '#151525');
  }

  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, width, height);

  // Draw fertility patches (land) or light rays (water)
  if (currentEcosystem === 'water') {
    renderLightRays(ctx, width, height);
  } else {
    renderFertilityPatches(ctx, cachedFertilityPatches);
  }

  // Draw subtle animated grid
  drawGrid(ctx, width, height);

  // Update and render trails
  updateTrails(creatures);
  renderTrails(ctx);

  // Render creatures sorted by type (plants first, then herbivores, then predators)
  const sortOrder: CreatureType[] = [
    'plant',
    'small_herbivore',
    'large_herbivore',
    'predator',
    'apex_predator',
  ];
  const sorted = [...creatures].sort(
    (a, b) => sortOrder.indexOf(a.type) - sortOrder.indexOf(b.type)
  );

  for (const creature of sorted) {
    renderCreature(ctx, creature);
  }
}

function renderLightRays(ctx: CanvasRenderingContext2D, width: number, height: number) {
  // Render subtle light rays from the surface
  const time = Date.now() / 1000;
  const numRays = 5;

  for (let i = 0; i < numRays; i++) {
    const baseX = (width / numRays) * (i + 0.5);
    const sway = Math.sin(time * 0.5 + i * 1.5) * 30;

    const gradient = ctx.createLinearGradient(baseX + sway, 0, baseX + sway + 50, height * 0.7);
    gradient.addColorStop(0, 'rgba(147, 197, 253, 0.15)');
    gradient.addColorStop(0.5, 'rgba(147, 197, 253, 0.05)');
    gradient.addColorStop(1, 'rgba(147, 197, 253, 0)');

    ctx.fillStyle = gradient;
    ctx.beginPath();
    ctx.moveTo(baseX + sway - 20, 0);
    ctx.lineTo(baseX + sway + 40, 0);
    ctx.lineTo(baseX + sway + 80, height * 0.7);
    ctx.lineTo(baseX + sway - 60, height * 0.7);
    ctx.closePath();
    ctx.fill();
  }

  // Add subtle bubble particles
  ctx.fillStyle = 'rgba(255, 255, 255, 0.1)';
  for (let i = 0; i < 20; i++) {
    const x = (Math.sin(time * 0.3 + i * 2) * 0.5 + 0.5) * width;
    const y = ((time * 20 + i * 50) % height);
    const size = 2 + Math.sin(i) * 1;
    ctx.beginPath();
    ctx.arc(x, height - y, size, 0, Math.PI * 2);
    ctx.fill();
  }
}

function renderFertilityPatches(ctx: CanvasRenderingContext2D, patches: FertilityPatch[]) {
  for (const patch of patches) {
    // Create radial gradient for each fertile patch
    const gradient = ctx.createRadialGradient(
      patch.x, patch.y, 0,
      patch.x, patch.y, patch.radius
    );

    // Green tint for fertile areas, intensity affects opacity
    const alpha = Math.min(0.15, (patch.intensity - 1) * 0.1);
    gradient.addColorStop(0, `rgba(74, 222, 128, ${alpha})`);
    gradient.addColorStop(0.7, `rgba(74, 222, 128, ${alpha * 0.5})`);
    gradient.addColorStop(1, 'rgba(74, 222, 128, 0)');

    ctx.fillStyle = gradient;
    ctx.beginPath();
    ctx.arc(patch.x, patch.y, patch.radius, 0, Math.PI * 2);
    ctx.fill();
  }
}

function drawGrid(ctx: CanvasRenderingContext2D, width: number, height: number) {
  ctx.strokeStyle = 'rgba(255, 255, 255, 0.02)';
  ctx.lineWidth = 1;
  const gridSize = 40;

  for (let x = 0; x < width; x += gridSize) {
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, height);
    ctx.stroke();
  }
  for (let y = 0; y < height; y += gridSize) {
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(width, y);
    ctx.stroke();
  }
}

function updateTrails(creatures: Creature[]) {
  const currentIds = new Set(creatures.map((c) => c.id));

  // Remove trails for dead creatures
  for (const id of trails.keys()) {
    if (!currentIds.has(id)) {
      trails.delete(id);
    }
  }

  // Update trails for living creatures (not plants)
  for (const creature of creatures) {
    if (creature.type === 'plant') continue;

    const info = CREATURE_INFO[creature.type];
    let trail = trails.get(creature.id);
    if (!trail) {
      trail = [];
      trails.set(creature.id, trail);
    }

    trail.push({ x: creature.x, y: creature.y, age: 0, color: info.color });

    for (let i = trail.length - 1; i >= 0; i--) {
      trail[i].age++;
      if (trail[i].age > TRAIL_LIFETIME) {
        trail.splice(i, 1);
      }
    }

    if (trail.length > MAX_TRAIL_LENGTH) {
      trail.splice(0, trail.length - MAX_TRAIL_LENGTH);
    }
  }
}

function hexToRgba(hex: string, alpha: number): string {
  const r = parseInt(hex.slice(1, 3), 16);
  const g = parseInt(hex.slice(3, 5), 16);
  const b = parseInt(hex.slice(5, 7), 16);
  return `rgba(${r}, ${g}, ${b}, ${alpha})`;
}

function renderTrails(ctx: CanvasRenderingContext2D) {
  for (const [, trail] of trails) {
    if (trail.length < 2) continue;

    // Draw trail with gradient opacity
    for (let i = 1; i < trail.length; i++) {
      const prev = trail[i - 1];
      const curr = trail[i];
      const alpha = (1 - curr.age / TRAIL_LIFETIME) * 0.5;

      ctx.beginPath();
      ctx.moveTo(prev.x, prev.y);
      ctx.lineTo(curr.x, curr.y);
      ctx.strokeStyle = hexToRgba(curr.color, alpha);
      ctx.lineWidth = 3;
      ctx.lineCap = 'round';
      ctx.stroke();
    }
  }
}

function renderCreature(ctx: CanvasRenderingContext2D, creature: Creature) {
  const info = CREATURE_INFO[creature.type];
  const { x, y, energy, direction } = creature;

  // Calculate size based on energy
  const baseSize = getBaseSize(creature.type);
  const maxEnergy = getMaxEnergy(creature.type);
  const energyRatio = Math.min(energy / maxEnergy, 1.5);
  const size = baseSize * (0.7 + 0.3 * energyRatio);

  ctx.save();
  ctx.translate(x, y);

  // Glow effect for all creatures
  const glowSize = size * 1.5;
  const glowGradient = ctx.createRadialGradient(0, 0, 0, 0, 0, glowSize);

  if (creature.type === 'apex_predator') {
    // Strong red glow for apex predators
    glowGradient.addColorStop(0, 'rgba(248, 113, 113, 0.5)');
    glowGradient.addColorStop(0.5, 'rgba(248, 113, 113, 0.2)');
    glowGradient.addColorStop(1, 'rgba(248, 113, 113, 0)');
  } else if (creature.type === 'predator') {
    // Orange glow for predators
    glowGradient.addColorStop(0, 'rgba(251, 146, 60, 0.3)');
    glowGradient.addColorStop(1, 'rgba(251, 146, 60, 0)');
  } else if (creature.type === 'plant') {
    // Soft green glow for plants
    glowGradient.addColorStop(0, 'rgba(74, 222, 128, 0.3)');
    glowGradient.addColorStop(1, 'rgba(74, 222, 128, 0)');
  } else {
    // Blue glow for herbivores
    glowGradient.addColorStop(0, 'rgba(96, 165, 250, 0.2)');
    glowGradient.addColorStop(1, 'rgba(96, 165, 250, 0)');
  }

  ctx.fillStyle = glowGradient;
  ctx.beginPath();
  ctx.arc(0, 0, glowSize, 0, Math.PI * 2);
  ctx.fill();

  // Draw emoji
  ctx.font = `${size * 2}px Arial`;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';

  // Rotate non-plant creatures to face direction of movement
  if (creature.type !== 'plant') {
    // Add slight bobbing animation based on creature id
    const bobOffset = Math.sin(Date.now() / 200 + creature.id.charCodeAt(0)) * 2;
    ctx.translate(0, bobOffset);
  } else {
    // Plants sway gently
    const swayAngle = Math.sin(Date.now() / 1000 + x * 0.1) * 0.1;
    ctx.rotate(swayAngle);
  }

  ctx.fillText(info.emoji, 0, 0);

  // Draw energy bar for non-plants
  if (creature.type !== 'plant') {
    const barWidth = size * 1.5;
    const barHeight = 3;
    const barY = size + 5;

    // Background
    ctx.fillStyle = 'rgba(0, 0, 0, 0.5)';
    ctx.fillRect(-barWidth / 2, barY, barWidth, barHeight);

    // Energy fill
    const fillWidth = (energy / maxEnergy) * barWidth;
    const energyColor = energy > maxEnergy * 0.5 ? '#4ade80' : energy > maxEnergy * 0.25 ? '#fbbf24' : '#ef4444';
    ctx.fillStyle = energyColor;
    ctx.fillRect(-barWidth / 2, barY, Math.min(fillWidth, barWidth), barHeight);
  }

  ctx.restore();
}

function getBaseSize(type: CreatureType): number {
  switch (type) {
    case 'plant': return 12;
    case 'small_herbivore': return 14;
    case 'large_herbivore': return 18;
    case 'predator': return 16;
    case 'apex_predator': return 20;
    default: return 14;
  }
}

function getMaxEnergy(type: CreatureType): number {
  switch (type) {
    case 'plant': return 50;
    case 'small_herbivore': return 100;
    case 'large_herbivore': return 200;
    case 'predator': return 150;
    case 'apex_predator': return 250;
    default: return 100;
  }
}

export function clearTrails() {
  trails.clear();
}
