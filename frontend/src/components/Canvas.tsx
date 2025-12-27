import { useRef, useEffect } from 'react';
import { Creature, CreatureType, WorldConfig, FertilityPatch, EcosystemType } from '../types';
import { renderSimulation, clearTrails, setFertilityPatches, setEcosystem } from '../rendering/renderer';

interface CanvasProps {
  creatures: Creature[];
  worldConfig: WorldConfig;
  selectedCreature: CreatureType | null;
  onCanvasClick: (x: number, y: number) => void;
  fertilityPatches?: FertilityPatch[];
  ecosystem?: EcosystemType;
}

export function Canvas({ creatures, worldConfig, selectedCreature, onCanvasClick, fertilityPatches, ecosystem }: CanvasProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const creaturesRef = useRef<Creature[]>(creatures);

  // Keep creatures ref updated
  creaturesRef.current = creatures;

  // Animation loop - runs continuously
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    let animationId: number;
    let running = true;

    const render = () => {
      if (!running) return;
      renderSimulation(ctx, creaturesRef.current, worldConfig.width, worldConfig.height);
      animationId = requestAnimationFrame(render);
    };

    render();

    return () => {
      running = false;
      cancelAnimationFrame(animationId);
    };
  }, [worldConfig.width, worldConfig.height]);

  // Clear trails when reset
  useEffect(() => {
    if (creatures.length === 0) {
      clearTrails();
    }
  }, [creatures.length]);

  // Update fertility patches for rendering
  useEffect(() => {
    if (fertilityPatches) {
      setFertilityPatches(fertilityPatches);
    }
  }, [fertilityPatches]);

  // Update ecosystem for rendering
  useEffect(() => {
    if (ecosystem) {
      setEcosystem(ecosystem);
    }
  }, [ecosystem]);

  // Handle click - simplified coordinate calculation
  const handleClick = (e: React.MouseEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas) {
      console.log('No canvas ref');
      return;
    }

    const rect = canvas.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;

    console.log('Canvas clicked at:', x, y, 'selectedCreature:', selectedCreature);
    onCanvasClick(x, y);
  };

  return (
    <canvas
      ref={canvasRef}
      width={worldConfig.width}
      height={worldConfig.height}
      onClick={handleClick}
      style={{
        width: worldConfig.width,
        height: worldConfig.height,
        cursor: selectedCreature ? 'crosshair' : 'default',
        borderRadius: 8,
        boxShadow: '0 4px 24px rgba(0, 0, 0, 0.5)',
        backgroundColor: '#0f0f1a',
        display: 'block',
      }}
    />
  );
}
