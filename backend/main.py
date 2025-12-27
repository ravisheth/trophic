"""FastAPI backend for the ecosystem simulation."""
import asyncio
import json
from typing import Set
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from simulation import SimulationEngine
from config import WORLD_WIDTH, WORLD_HEIGHT, CREATURE_CONFIGS, WATER_CREATURE_CONFIGS


class CreatureCreate(BaseModel):
    type: str
    x: float
    y: float


class SpeedUpdate(BaseModel):
    speed: float


class ConfigUpdate(BaseModel):
    creature_type: str
    param: str
    value: float


class EcosystemSwitch(BaseModel):
    ecosystem: str  # "land" or "water"


# Global simulation engine and connected clients
engine = SimulationEngine()
connected_clients: Set[WebSocket] = set()


async def broadcast_state(state: dict):
    """Broadcast simulation state to all connected clients."""
    if not connected_clients:
        return

    message = json.dumps(state)
    disconnected = set()

    # Iterate over a copy to avoid "Set changed size during iteration"
    for client in list(connected_clients):
        try:
            await client.send_text(message)
        except Exception:
            disconnected.add(client)

    # Remove disconnected clients
    for client in disconnected:
        connected_clients.discard(client)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage simulation lifecycle."""
    engine.set_broadcast_callback(broadcast_state)
    await engine.start()
    yield
    await engine.stop()


app = FastAPI(title="Ecosystem Simulation", lifespan=lifespan)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time state updates."""
    await websocket.accept()
    connected_clients.add(websocket)

    # Send initial state
    await websocket.send_text(json.dumps(engine.get_state()))

    try:
        while True:
            # Keep connection alive, handle any incoming messages
            data = await websocket.receive_text()
            try:
                message = json.loads(data)
                # Handle client commands
                if message.get("action") == "ping":
                    await websocket.send_text(json.dumps({"action": "pong"}))
            except json.JSONDecodeError:
                pass
    except WebSocketDisconnect:
        connected_clients.discard(websocket)
    except Exception:
        connected_clients.discard(websocket)


@app.post("/creatures")
async def add_creature(creature: CreatureCreate):
    """Add a new creature to the simulation."""
    valid_configs = WATER_CREATURE_CONFIGS if engine.world.ecosystem == "water" else CREATURE_CONFIGS
    if creature.type not in valid_configs:
        return {"error": f"Invalid creature type: {creature.type}"}

    c = engine.add_creature(creature.type, creature.x, creature.y)

    # Broadcast updated state immediately so UI reflects the new creature
    await broadcast_state(engine.get_state())

    return {"success": True, "creature": c.to_dict()}


@app.post("/reset")
async def reset_simulation():
    """Reset the simulation to empty state."""
    engine.reset()

    # Broadcast updated state immediately
    await broadcast_state(engine.get_state())

    return {"success": True}


@app.post("/pause")
async def pause_simulation():
    """Pause the simulation."""
    await engine.stop()
    return {"success": True, "running": False}


@app.post("/resume")
async def resume_simulation():
    """Resume the simulation."""
    await engine.start()
    return {"success": True, "running": True}


@app.post("/speed")
async def set_speed(update: SpeedUpdate):
    """Set simulation speed multiplier."""
    engine.set_speed(update.speed)
    return {"success": True, "speed": engine.speed_multiplier}


@app.get("/state")
async def get_state():
    """Get current simulation state."""
    return engine.get_state()


@app.get("/config")
async def get_config():
    """Get simulation configuration."""
    ecosystem = engine.world.ecosystem
    creatures = WATER_CREATURE_CONFIGS if ecosystem == "water" else CREATURE_CONFIGS
    return {
        "world": {"width": WORLD_WIDTH, "height": WORLD_HEIGHT},
        "creatures": creatures,
        "ecosystem": ecosystem,
    }


@app.post("/ecosystem")
async def switch_ecosystem(switch: EcosystemSwitch):
    """Switch between land and water ecosystems."""
    if switch.ecosystem not in ("land", "water"):
        return {"error": f"Invalid ecosystem: {switch.ecosystem}"}

    engine.world.reset(ecosystem=switch.ecosystem)

    # Broadcast updated state
    await broadcast_state(engine.get_state())

    return {"success": True, "ecosystem": switch.ecosystem}


@app.post("/config")
async def update_config(update: ConfigUpdate):
    """Update a creature configuration parameter."""
    if update.creature_type not in CREATURE_CONFIGS:
        return {"error": f"Invalid creature type: {update.creature_type}"}

    config = CREATURE_CONFIGS[update.creature_type]
    if update.param not in config:
        return {"error": f"Invalid parameter: {update.param}"}

    config[update.param] = update.value
    return {"success": True, "creature_type": update.creature_type, "param": update.param, "value": update.value}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
