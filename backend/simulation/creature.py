"""Creature classes for the ecosystem simulation."""
import math
import random
from enum import Enum
from dataclasses import dataclass, field
from typing import Optional
import uuid

from config import CREATURE_CONFIGS, WATER_CREATURE_CONFIGS, WORLD_WIDTH, WORLD_HEIGHT


class CreatureType(str, Enum):
    # Land ecosystem
    PLANT = "plant"
    SMALL_HERBIVORE = "small_herbivore"
    LARGE_HERBIVORE = "large_herbivore"
    PREDATOR = "predator"
    APEX_PREDATOR = "apex_predator"
    # Water ecosystem
    PHYTOPLANKTON = "phytoplankton"
    ZOOPLANKTON = "zooplankton"
    SMALL_FISH = "small_fish"
    LARGE_FISH = "large_fish"
    SHARK = "shark"


LAND_CREATURES = {CreatureType.PLANT, CreatureType.SMALL_HERBIVORE, CreatureType.LARGE_HERBIVORE, CreatureType.PREDATOR, CreatureType.APEX_PREDATOR}
WATER_CREATURES = {CreatureType.PHYTOPLANKTON, CreatureType.ZOOPLANKTON, CreatureType.SMALL_FISH, CreatureType.LARGE_FISH, CreatureType.SHARK}


@dataclass
class Creature:
    """Base creature class with position, energy, and behavior state."""

    creature_type: CreatureType
    x: float
    y: float
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    energy: float = field(default=50.0)
    age: int = field(default=0)
    direction: float = field(default_factory=lambda: random.uniform(0, 2 * math.pi))
    target_x: Optional[float] = field(default=None)
    target_y: Optional[float] = field(default=None)
    is_alive: bool = field(default=True)
    satiation: float = field(default=0.0)  # Fullness level, decreases over time

    def __post_init__(self):
        config = self.config
        if self.energy == 50.0:  # Default value, set to half max
            self.energy = config["max_energy"] / 2

    @property
    def config(self) -> dict:
        if self.creature_type in WATER_CREATURES:
            return WATER_CREATURE_CONFIGS[self.creature_type.value]
        return CREATURE_CONFIGS[self.creature_type.value]

    @property
    def speed(self) -> float:
        return self.config["speed"]

    @property
    def vision_range(self) -> float:
        return self.config["vision_range"]

    @property
    def max_energy(self) -> float:
        return self.config["max_energy"]

    def distance_to(self, other: "Creature") -> float:
        """Calculate distance to another creature."""
        dx = other.x - self.x
        dy = other.y - self.y
        return math.sqrt(dx * dx + dy * dy)

    def angle_to(self, other: "Creature") -> float:
        """Calculate angle to another creature."""
        dx = other.x - self.x
        dy = other.y - self.y
        return math.atan2(dy, dx)

    def move_toward(self, target_x: float, target_y: float, speed_multiplier: float = 1.0):
        """Move toward a target position."""
        dx = target_x - self.x
        dy = target_y - self.y
        dist = math.sqrt(dx * dx + dy * dy)

        if dist > 0:
            speed = self.speed * speed_multiplier
            move_dist = min(speed, dist)
            self.x += (dx / dist) * move_dist
            self.y += (dy / dist) * move_dist
            self.direction = math.atan2(dy, dx)

        self._clamp_position()

    def move_away_from(self, threat_x: float, threat_y: float, speed_multiplier: float = 1.0):
        """Move away from a threat."""
        dx = self.x - threat_x
        dy = self.y - threat_y
        dist = math.sqrt(dx * dx + dy * dy)

        if dist > 0:
            speed = self.speed * speed_multiplier
            self.x += (dx / dist) * speed
            self.y += (dy / dist) * speed
            self.direction = math.atan2(dy, dx)

        self._clamp_position()

    def wander(self):
        """Random wandering movement."""
        # Slightly adjust direction randomly
        self.direction += random.uniform(-0.3, 0.3)

        # Move in current direction
        self.x += math.cos(self.direction) * self.speed
        self.y += math.sin(self.direction) * self.speed

        self._clamp_position()

    def _clamp_position(self):
        """Keep creature within world bounds by bouncing off edges."""
        # Bounce off edges instead of wrapping
        if self.x < 0:
            self.x = -self.x
            self.direction = math.pi - self.direction  # Reverse horizontal direction
        elif self.x >= WORLD_WIDTH:
            self.x = 2 * WORLD_WIDTH - self.x
            self.direction = math.pi - self.direction  # Reverse horizontal direction

        if self.y < 0:
            self.y = -self.y
            self.direction = -self.direction  # Reverse vertical direction
        elif self.y >= WORLD_HEIGHT:
            self.y = 2 * WORLD_HEIGHT - self.y
            self.direction = -self.direction  # Reverse vertical direction

        # Final clamp to ensure within bounds
        self.x = max(0, min(self.x, WORLD_WIDTH - 1))
        self.y = max(0, min(self.y, WORLD_HEIGHT - 1))

    def consume_energy(self):
        """Consume energy each tick (for mobile creatures)."""
        if "energy_cost" in self.config:
            self.energy -= self.config["energy_cost"]

    def gain_energy(self, amount: Optional[float] = None):
        """Gain energy from eating or sunlight."""
        if amount is None:
            amount = self.config["energy_gain"]
        self.energy = min(self.energy + amount, self.max_energy)

    def eat_prey(self, prey: "Creature", efficiency: float = 0.15):
        """Eat prey and gain energy based on transfer efficiency (10% rule)."""
        # Gain a percentage of prey's energy (realistic trophic transfer)
        energy_gained = prey.energy * efficiency
        self.energy = min(self.energy + energy_gained, self.max_energy)
        # Become satiated - won't hunt for a while
        self.satiation = 1.0
        prey.is_alive = False

    def is_hungry(self) -> bool:
        """Check if creature is hungry enough to hunt."""
        return self.satiation < 0.3 and self.energy < self.max_energy * 0.8

    def digest(self):
        """Reduce satiation over time (digestion)."""
        if self.satiation > 0:
            self.satiation = max(0, self.satiation - 0.02)

    def can_reproduce(self) -> bool:
        """Check if creature has enough energy to reproduce."""
        return self.energy >= self.config["reproduction_threshold"]

    def reproduce(self) -> Optional["Creature"]:
        """Create offspring if possible."""
        if not self.can_reproduce():
            return None

        # Spend energy on reproduction
        self.energy -= self.config["reproduction_cost"]

        # Create offspring nearby
        offset_x = random.uniform(-20, 20)
        offset_y = random.uniform(-20, 20)

        offspring = Creature(
            creature_type=self.creature_type,
            x=self.x + offset_x,
            y=self.y + offset_y,
            energy=self.config["reproduction_cost"] * 0.8,
        )
        offspring._clamp_position()
        return offspring

    def update_age(self):
        """Age the creature and check for death."""
        self.age += 1

        # Die of old age
        if self.age >= self.config["max_age"]:
            self.is_alive = False

        # Die of starvation
        if self.energy <= 0:
            self.is_alive = False

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "id": self.id,
            "type": self.creature_type.value,
            "x": round(self.x, 1),
            "y": round(self.y, 1),
            "energy": round(self.energy, 1),
            "age": self.age,
            "direction": round(self.direction, 2),
        }
