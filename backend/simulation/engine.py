"""Simulation engine that runs the world update loop."""
import asyncio
import time
from typing import Set, Callable, Optional
from dataclasses import dataclass, field

from config import TICK_INTERVAL
from .world import World
from .creature import Creature, CreatureType
from .behaviors import update_creature


@dataclass
class SimulationEngine:
    """Main simulation engine that updates the world state."""

    world: World = field(default_factory=World)
    running: bool = False
    speed_multiplier: float = 1.0
    _task: Optional[asyncio.Task] = field(default=None, init=False)
    _broadcast_callback: Optional[Callable] = field(default=None, init=False)

    def set_broadcast_callback(self, callback: Callable):
        """Set the callback function to broadcast state updates."""
        self._broadcast_callback = callback

    async def start(self):
        """Start the simulation loop."""
        if self.running:
            return

        self.running = True
        self._task = asyncio.create_task(self._run_loop())

    async def stop(self):
        """Stop the simulation loop."""
        self.running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
            self._task = None

    async def _run_loop(self):
        """Main simulation loop."""
        last_time = time.time()

        while self.running:
            current_time = time.time()
            elapsed = current_time - last_time

            # Calculate tick interval based on speed
            interval = TICK_INTERVAL / self.speed_multiplier

            if elapsed >= interval:
                last_time = current_time
                self._tick()

                # Broadcast state to clients
                if self._broadcast_callback:
                    await self._broadcast_callback(self.world.to_state())

            # Small sleep to prevent busy-waiting
            await asyncio.sleep(0.001)

    def _tick(self):
        """Perform one simulation tick."""
        self.world.tick += 1

        # Collect creatures to remove and add
        to_remove: Set[str] = set()
        to_add: list[Creature] = []

        # Update all creatures
        for creature in list(self.world.creatures.values()):
            offspring = update_creature(creature, self.world)

            if offspring:
                to_add.append(offspring)

            if not creature.is_alive:
                to_remove.add(creature.id)

        # Remove dead creatures
        for cid in to_remove:
            self.world.remove_creature(cid)

        # Add new creatures (offspring)
        for creature in to_add:
            self.world.add_creature(creature)

        # Update spatial hash
        self.world.update_spatial_hash()

    def add_creature(self, creature_type: str, x: float, y: float) -> Creature:
        """Add a new creature at the specified position."""
        ctype = CreatureType(creature_type)
        creature = Creature(creature_type=ctype, x=x, y=y)
        self.world.add_creature(creature)
        return creature

    def reset(self):
        """Reset the simulation."""
        self.world.reset()

    def set_speed(self, multiplier: float):
        """Set simulation speed multiplier."""
        self.speed_multiplier = max(0.1, min(5.0, multiplier))

    def get_state(self) -> dict:
        """Get current simulation state."""
        return {
            **self.world.to_state(),
            "running": self.running,
            "speed": self.speed_multiplier,
        }
