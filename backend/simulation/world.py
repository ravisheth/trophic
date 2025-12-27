"""World state and spatial indexing for efficient neighbor queries."""
import math
import random
from typing import List, Dict, Set, Optional
from collections import defaultdict
from dataclasses import dataclass, field

from config import WORLD_WIDTH, WORLD_HEIGHT, CELL_SIZE
from .creature import Creature, CreatureType


@dataclass
class FertilityPatch:
    """A circular patch of high fertility."""
    x: float
    y: float
    radius: float
    intensity: float  # 1.0 = normal, 2.0 = double fertility


class OceanCurrents:
    """Simulates ocean currents that affect creature movement."""

    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.time = 0.0

    def get_current(self, x: float, y: float) -> tuple:
        """Get current velocity at position. Returns (vx, vy)."""
        # Create swirling current patterns
        import math

        # Normalize position
        nx = x / self.width
        ny = y / self.height

        # Create multiple current layers
        # Main horizontal current (stronger near surface)
        surface_factor = 1 - (ny * 0.5)  # Stronger at top
        base_vx = math.sin(ny * math.pi * 2 + self.time * 0.02) * 0.5 * surface_factor

        # Vertical mixing currents
        base_vy = math.sin(nx * math.pi * 3 + self.time * 0.015) * 0.3

        # Add some circular eddies
        eddy1_x, eddy1_y = 0.3, 0.4
        eddy2_x, eddy2_y = 0.7, 0.6
        for ex, ey in [(eddy1_x, eddy1_y), (eddy2_x, eddy2_y)]:
            dx = nx - ex
            dy = ny - ey
            dist = math.sqrt(dx * dx + dy * dy)
            if dist < 0.2 and dist > 0.01:
                strength = (0.2 - dist) * 2
                base_vx += -dy / dist * strength * 0.4
                base_vy += dx / dist * strength * 0.4

        return (base_vx, base_vy)

    def update(self):
        """Advance current simulation time."""
        self.time += 1


class FertilityMap:
    """Generates and queries fertility levels across the world."""

    def __init__(self, width: int, height: int, num_patches: int = 5):
        self.width = width
        self.height = height
        self.patches: List[FertilityPatch] = []
        self._generate_patches(num_patches)

    def _generate_patches(self, num_patches: int):
        """Generate random fertile patches."""
        for _ in range(num_patches):
            patch = FertilityPatch(
                x=random.uniform(50, self.width - 50),
                y=random.uniform(50, self.height - 50),
                radius=random.uniform(60, 120),
                intensity=random.uniform(1.5, 2.5),
            )
            self.patches.append(patch)

    def get_fertility(self, x: float, y: float) -> float:
        """Get fertility level at a position (1.0 = baseline)."""
        fertility = 0.5  # Base fertility (lower than patches)

        for patch in self.patches:
            dx = x - patch.x
            dy = y - patch.y
            dist = math.sqrt(dx * dx + dy * dy)

            if dist < patch.radius:
                # Smooth falloff from center to edge
                falloff = 1 - (dist / patch.radius)
                fertility = max(fertility, patch.intensity * falloff + 0.5 * (1 - falloff))

        return fertility

    def to_dict(self) -> List[dict]:
        """Convert patches to dictionary for frontend visualization."""
        return [
            {"x": p.x, "y": p.y, "radius": p.radius, "intensity": p.intensity}
            for p in self.patches
        ]


class SpatialHash:
    """Grid-based spatial hashing for O(1) neighbor lookups."""

    def __init__(self, width: int, height: int, cell_size: int):
        self.width = width
        self.height = height
        self.cell_size = cell_size
        self.cols = math.ceil(width / cell_size)
        self.rows = math.ceil(height / cell_size)
        self.cells: Dict[tuple, Set[str]] = defaultdict(set)
        self.creature_cells: Dict[str, tuple] = {}

    def _get_cell(self, x: float, y: float) -> tuple:
        """Get the cell coordinates for a position."""
        col = int(x // self.cell_size) % self.cols
        row = int(y // self.cell_size) % self.rows
        return (col, row)

    def insert(self, creature: Creature):
        """Insert a creature into the spatial hash."""
        cell = self._get_cell(creature.x, creature.y)
        self.cells[cell].add(creature.id)
        self.creature_cells[creature.id] = cell

    def remove(self, creature: Creature):
        """Remove a creature from the spatial hash."""
        if creature.id in self.creature_cells:
            old_cell = self.creature_cells[creature.id]
            self.cells[old_cell].discard(creature.id)
            del self.creature_cells[creature.id]

    def update(self, creature: Creature):
        """Update a creature's position in the spatial hash."""
        new_cell = self._get_cell(creature.x, creature.y)
        if creature.id in self.creature_cells:
            old_cell = self.creature_cells[creature.id]
            if old_cell != new_cell:
                self.cells[old_cell].discard(creature.id)
                self.cells[new_cell].add(creature.id)
                self.creature_cells[creature.id] = new_cell
        else:
            self.insert(creature)

    def get_nearby_cells(self, x: float, y: float, radius: float) -> List[tuple]:
        """Get all cells within radius of a position."""
        cells_needed = math.ceil(radius / self.cell_size) + 1
        center_col, center_row = self._get_cell(x, y)

        nearby = []
        for dc in range(-cells_needed, cells_needed + 1):
            for dr in range(-cells_needed, cells_needed + 1):
                col = (center_col + dc) % self.cols
                row = (center_row + dr) % self.rows
                nearby.append((col, row))
        return nearby

    def get_creature_ids_in_radius(self, x: float, y: float, radius: float) -> Set[str]:
        """Get all creature IDs within radius of a position."""
        nearby_cells = self.get_nearby_cells(x, y, radius)
        ids = set()
        for cell in nearby_cells:
            ids.update(self.cells[cell])
        return ids

    def clear(self):
        """Clear all data."""
        self.cells.clear()
        self.creature_cells.clear()


class World:
    """The simulation world containing all creatures."""

    def __init__(self, ecosystem: str = "land"):
        self.width = WORLD_WIDTH
        self.height = WORLD_HEIGHT
        self.ecosystem = ecosystem  # "land" or "water"
        self.creatures: Dict[str, Creature] = {}
        self.spatial_hash = SpatialHash(WORLD_WIDTH, WORLD_HEIGHT, CELL_SIZE)
        self.fertility_map = FertilityMap(WORLD_WIDTH, WORLD_HEIGHT, num_patches=5)
        self.currents = OceanCurrents(WORLD_WIDTH, WORLD_HEIGHT)
        self.tick = 0

    def get_fertility(self, x: float, y: float) -> float:
        """Get fertility at a position."""
        return self.fertility_map.get_fertility(x, y)

    def get_current(self, x: float, y: float) -> tuple:
        """Get ocean current at position."""
        return self.currents.get_current(x, y)

    def get_light_level(self, y: float) -> float:
        """Get light level at depth (y). Surface = 1.0, deep = 0.2."""
        depth_ratio = y / self.height
        return max(0.2, 1.0 - depth_ratio * 0.8)

    def add_creature(self, creature: Creature):
        """Add a creature to the world."""
        self.creatures[creature.id] = creature
        self.spatial_hash.insert(creature)

    def remove_creature(self, creature_id: str):
        """Remove a creature from the world."""
        if creature_id in self.creatures:
            creature = self.creatures[creature_id]
            self.spatial_hash.remove(creature)
            del self.creatures[creature_id]

    def get_creatures_in_radius(
        self, x: float, y: float, radius: float, exclude_id: Optional[str] = None
    ) -> List[Creature]:
        """Get all creatures within radius of a position."""
        candidate_ids = self.spatial_hash.get_creature_ids_in_radius(x, y, radius)
        nearby = []

        for cid in candidate_ids:
            if cid == exclude_id:
                continue
            if cid not in self.creatures:
                continue

            creature = self.creatures[cid]
            # Calculate actual distance (accounting for world wrap)
            dx = abs(creature.x - x)
            dy = abs(creature.y - y)

            # Handle wrap-around distance
            if dx > self.width / 2:
                dx = self.width - dx
            if dy > self.height / 2:
                dy = self.height - dy

            dist = math.sqrt(dx * dx + dy * dy)
            if dist <= radius:
                nearby.append(creature)

        return nearby

    def get_nearest_of_types(
        self,
        x: float,
        y: float,
        radius: float,
        types: List[CreatureType],
        exclude_id: Optional[str] = None,
    ) -> Optional[Creature]:
        """Get the nearest creature of specified types within radius."""
        nearby = self.get_creatures_in_radius(x, y, radius, exclude_id)
        matching = [c for c in nearby if c.creature_type in types]

        if not matching:
            return None

        # Find nearest
        def distance(c):
            dx = abs(c.x - x)
            dy = abs(c.y - y)
            if dx > self.width / 2:
                dx = self.width - dx
            if dy > self.height / 2:
                dy = self.height - dy
            return math.sqrt(dx * dx + dy * dy)

        return min(matching, key=distance)

    def count_nearby_of_type(
        self, x: float, y: float, radius: float, creature_type: CreatureType
    ) -> int:
        """Count creatures of a specific type within radius."""
        nearby = self.get_creatures_in_radius(x, y, radius)
        return sum(1 for c in nearby if c.creature_type == creature_type)

    def get_herd_center(
        self, x: float, y: float, radius: float, creature_type: CreatureType, exclude_id: str
    ) -> Optional[tuple]:
        """Get the center of mass of nearby creatures of the same type (for herding)."""
        nearby = self.get_creatures_in_radius(x, y, radius, exclude_id)
        same_type = [c for c in nearby if c.creature_type == creature_type]

        if len(same_type) < 2:  # Need at least 2 others to form a herd
            return None

        # Calculate center of mass
        sum_x = sum(c.x for c in same_type)
        sum_y = sum(c.y for c in same_type)
        count = len(same_type)

        return (sum_x / count, sum_y / count)

    def get_population_counts(self) -> Dict[str, int]:
        """Get counts of each creature type."""
        counts = defaultdict(int)
        for creature in self.creatures.values():
            counts[creature.creature_type.value] += 1
        return dict(counts)

    def update_spatial_hash(self):
        """Update spatial hash for all creatures."""
        for creature in self.creatures.values():
            self.spatial_hash.update(creature)

    def reset(self, ecosystem: str = None):
        """Reset the world to empty state."""
        if ecosystem:
            self.ecosystem = ecosystem
        self.creatures.clear()
        self.spatial_hash.clear()
        self.fertility_map = FertilityMap(WORLD_WIDTH, WORLD_HEIGHT, num_patches=5)
        self.currents = OceanCurrents(WORLD_WIDTH, WORLD_HEIGHT)
        self.tick = 0

    def to_state(self) -> dict:
        """Convert world state to dictionary for transmission."""
        return {
            "tick": self.tick,
            "creatures": [c.to_dict() for c in self.creatures.values()],
            "population": self.get_population_counts(),
            "fertility_patches": self.fertility_map.to_dict(),
            "ecosystem": self.ecosystem,
        }
