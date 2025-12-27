import { useState, useCallback } from 'react';
import { useSimulation } from './hooks/useSimulation';
import { Canvas } from './components/Canvas';
import { CreaturePanel } from './components/CreaturePanel';
import { Controls } from './components/Controls';
import { Stats } from './components/Stats';
import { TuningPanel } from './components/TuningPanel';
import { PopulationGraph } from './components/PopulationGraph';
import { CreatureType } from './types';

function App() {
  const {
    state,
    connected,
    worldConfig,
    populationHistory,
    addCreature,
    reset,
    pause,
    resume,
    setSpeed,
    updateConfig,
    switchEcosystem,
  } = useSimulation();

  const currentEcosystem = state.ecosystem || 'land';

  const [selectedCreature, setSelectedCreature] = useState<CreatureType | null>('plant');

  const handleCanvasClick = useCallback(
    (x: number, y: number) => {
      console.log('handleCanvasClick called:', { x, y, selectedCreature });
      if (selectedCreature) {
        addCreature(selectedCreature, x, y);
      }
    },
    [selectedCreature, addCreature]
  );

  return (
    <div style={styles.container}>
      <header style={styles.header}>
        <h1 style={styles.title}>Ecosystem Simulation</h1>
        <p style={styles.subtitle}>
          Select a creature type, then click on the canvas to place it
        </p>
      </header>

      <div style={styles.main}>
        <aside style={styles.sidebar}>
          <div style={styles.ecosystemToggle}>
            <div style={styles.toggleTitle}>Ecosystem</div>
            <div style={styles.toggleButtons}>
              <button
                onClick={() => switchEcosystem('land')}
                style={{
                  ...styles.toggleButton,
                  backgroundColor: currentEcosystem === 'land' ? '#4ade80' : 'rgba(255,255,255,0.1)',
                  color: currentEcosystem === 'land' ? '#1a1a2e' : '#fff',
                }}
              >
                🌍 Land
              </button>
              <button
                onClick={() => switchEcosystem('water')}
                style={{
                  ...styles.toggleButton,
                  backgroundColor: currentEcosystem === 'water' ? '#38bdf8' : 'rgba(255,255,255,0.1)',
                  color: currentEcosystem === 'water' ? '#1a1a2e' : '#fff',
                }}
              >
                🌊 Water
              </button>
            </div>
          </div>
          <CreaturePanel
            selectedCreature={selectedCreature}
            onSelect={setSelectedCreature}
            ecosystem={currentEcosystem}
          />
          <Controls
            running={state.running}
            speed={state.speed}
            onPause={pause}
            onResume={resume}
            onReset={reset}
            onSpeedChange={setSpeed}
          />
          <Stats
            population={state.population}
            tick={state.tick}
            connected={connected}
            ecosystem={currentEcosystem}
          />
        </aside>

        <main style={styles.canvasContainer}>
          <Canvas
            creatures={state.creatures}
            worldConfig={worldConfig}
            selectedCreature={selectedCreature}
            onCanvasClick={handleCanvasClick}
            fertilityPatches={state.fertility_patches}
            ecosystem={currentEcosystem}
          />
          <PopulationGraph
            history={populationHistory}
            width={worldConfig.width}
            height={150}
            ecosystem={currentEcosystem}
          />
        </main>

        <aside style={styles.rightSidebar}>
          <TuningPanel onUpdateConfig={updateConfig} />
        </aside>
      </div>
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  container: {
    minHeight: '100vh',
    display: 'flex',
    flexDirection: 'column',
    padding: 20,
    backgroundColor: '#1a1a2e',
  },
  header: {
    textAlign: 'center',
    marginBottom: 20,
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    margin: 0,
    color: '#60a5fa',
  },
  subtitle: {
    fontSize: 14,
    color: '#888',
    marginTop: 8,
  },
  main: {
    display: 'flex',
    gap: 20,
    flex: 1,
    justifyContent: 'center',
  },
  sidebar: {
    width: 220,
    display: 'flex',
    flexDirection: 'column',
    gap: 16,
  },
  rightSidebar: {
    width: 200,
    display: 'flex',
    flexDirection: 'column',
    gap: 16,
  },
  canvasContainer: {
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'flex-start',
    gap: 16,
  },
  ecosystemToggle: {
    padding: '16px',
    backgroundColor: 'rgba(255, 255, 255, 0.05)',
    borderRadius: '8px',
  },
  toggleTitle: {
    fontSize: '14px',
    fontWeight: 'bold',
    marginBottom: '12px',
    color: '#aaa',
    textTransform: 'uppercase' as const,
    letterSpacing: '1px',
  },
  toggleButtons: {
    display: 'flex',
    gap: '8px',
  },
  toggleButton: {
    flex: 1,
    padding: '10px 12px',
    border: 'none',
    borderRadius: '6px',
    cursor: 'pointer',
    fontSize: '14px',
    fontWeight: 'bold',
    transition: 'all 0.2s ease',
  },
};

export default App;
