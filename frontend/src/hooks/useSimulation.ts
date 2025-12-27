import { useState, useEffect, useCallback, useRef } from 'react';
import { SimulationState, CreatureType, WorldConfig, Population } from '../types';

const WS_URL = 'ws://localhost:8000/ws';
const API_URL = 'http://localhost:8000';

const DEFAULT_STATE: SimulationState = {
  tick: 0,
  creatures: [],
  population: {},
  running: true,
  speed: 1,
};

const MAX_HISTORY = 300;

export function useSimulation() {
  const [state, setState] = useState<SimulationState>(DEFAULT_STATE);
  const [connected, setConnected] = useState(false);
  const [worldConfig, setWorldConfig] = useState<WorldConfig>({ width: 800, height: 600 });
  const [populationHistory, setPopulationHistory] = useState<Population[]>([]);
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const mountedRef = useRef(true);
  const lastTickRef = useRef<number>(-1);

  // Fetch config on mount
  useEffect(() => {
    fetch(`${API_URL}/config`)
      .then((res) => res.json())
      .then((config) => {
        if (mountedRef.current) {
          setWorldConfig(config.world);
        }
      })
      .catch((err) => console.error('Failed to fetch config:', err));
  }, []);

  // WebSocket connection
  useEffect(() => {
    mountedRef.current = true;

    const connect = () => {
      if (!mountedRef.current) return;
      if (wsRef.current?.readyState === WebSocket.OPEN) return;

      console.log('Connecting to WebSocket...');
      const ws = new WebSocket(WS_URL);

      ws.onopen = () => {
        if (mountedRef.current) {
          console.log('WebSocket connected');
          setConnected(true);
        }
      };

      ws.onmessage = (event) => {
        if (!mountedRef.current) return;
        try {
          const data = JSON.parse(event.data);
          if (data.tick !== undefined) {
            setState(data);
            // Track population history (sample every 5 ticks to reduce data)
            if (data.tick > lastTickRef.current && data.tick % 5 === 0) {
              lastTickRef.current = data.tick;
              setPopulationHistory((prev) => {
                const next = [...prev, data.population];
                return next.length > MAX_HISTORY ? next.slice(-MAX_HISTORY) : next;
              });
            }
          }
        } catch (e) {
          console.error('Failed to parse message:', e);
        }
      };

      ws.onclose = () => {
        console.log('WebSocket closed');
        if (mountedRef.current) {
          setConnected(false);
          wsRef.current = null;
          // Reconnect after delay
          reconnectTimeoutRef.current = setTimeout(connect, 1000);
        }
      };

      ws.onerror = (error) => {
        console.error('WebSocket error:', error);
      };

      wsRef.current = ws;
    };

    connect();

    return () => {
      mountedRef.current = false;
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
      if (wsRef.current) {
        wsRef.current.close();
        wsRef.current = null;
      }
    };
  }, []);

  const addCreature = useCallback(async (type: CreatureType, x: number, y: number) => {
    console.log('Adding creature:', type, 'at', x, y);
    try {
      const response = await fetch(`${API_URL}/creatures`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ type, x, y }),
      });
      const result = await response.json();
      console.log('Add creature result:', result);
    } catch (e) {
      console.error('Failed to add creature:', e);
    }
  }, []);

  const reset = useCallback(async () => {
    try {
      await fetch(`${API_URL}/reset`, { method: 'POST' });
      setPopulationHistory([]);
      lastTickRef.current = -1;
    } catch (e) {
      console.error('Failed to reset:', e);
    }
  }, []);

  const pause = useCallback(async () => {
    try {
      await fetch(`${API_URL}/pause`, { method: 'POST' });
    } catch (e) {
      console.error('Failed to pause:', e);
    }
  }, []);

  const resume = useCallback(async () => {
    try {
      await fetch(`${API_URL}/resume`, { method: 'POST' });
    } catch (e) {
      console.error('Failed to resume:', e);
    }
  }, []);

  const setSpeed = useCallback(async (speed: number) => {
    try {
      await fetch(`${API_URL}/speed`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ speed }),
      });
    } catch (e) {
      console.error('Failed to set speed:', e);
    }
  }, []);

  const updateConfig = useCallback(async (creatureType: string, param: string, value: number) => {
    try {
      await fetch(`${API_URL}/config`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ creature_type: creatureType, param, value }),
      });
    } catch (e) {
      console.error('Failed to update config:', e);
    }
  }, []);

  const switchEcosystem = useCallback(async (ecosystem: 'land' | 'water') => {
    try {
      await fetch(`${API_URL}/ecosystem`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ecosystem }),
      });
      setPopulationHistory([]);
      lastTickRef.current = -1;
    } catch (e) {
      console.error('Failed to switch ecosystem:', e);
    }
  }, []);

  return {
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
  };
}
