"""Simulation configuration parameters."""

# World settings
WORLD_WIDTH = 800
WORLD_HEIGHT = 600
CELL_SIZE = 50  # For spatial hashing

# Simulation settings
TICK_RATE = 30  # Updates per second
TICK_INTERVAL = 1.0 / TICK_RATE

# Ecosystem types
ECOSYSTEM_LAND = "land"
ECOSYSTEM_WATER = "water"

# Creature type configurations for LAND ecosystem
CREATURE_CONFIGS = {
    "plant": {
        "speed": 0,
        "vision_range": 0,
        "max_energy": 50,
        "energy_gain": 0.5,  # Per tick from sunlight
        "reproduction_threshold": 40,
        "reproduction_cost": 20,
        "reproduction_chance": 0.01,
        "max_age": 500,
        "spread_radius": 30,
    },
    "small_herbivore": {
        "speed": 3.0,
        "vision_range": 60,
        "max_energy": 100,
        "energy_gain": 30,  # From eating plant
        "energy_cost": 0.2,  # Per tick
        "reproduction_threshold": 80,
        "reproduction_cost": 40,
        "max_age": 800,
    },
    "large_herbivore": {
        "speed": 1.5,
        "vision_range": 80,
        "max_energy": 200,
        "energy_gain": 40,
        "energy_cost": 0.3,
        "reproduction_threshold": 150,
        "reproduction_cost": 80,
        "max_age": 1200,
    },
    "predator": {
        "speed": 2.5,
        "vision_range": 100,
        "max_energy": 150,
        "energy_gain": 60,  # From eating prey
        "energy_cost": 0.3,
        "reproduction_threshold": 120,
        "reproduction_cost": 60,
        "max_age": 1000,
    },
    "apex_predator": {
        "speed": 2.0,
        "vision_range": 120,
        "max_energy": 250,
        "energy_gain": 80,
        "energy_cost": 0.4,
        "reproduction_threshold": 200,
        "reproduction_cost": 100,
        "max_age": 1500,
    },
}

# Food chain - what each creature can eat
PREY_MAP = {
    "plant": [],
    "small_herbivore": ["plant"],
    "large_herbivore": ["plant"],
    "predator": ["small_herbivore"],
    "apex_predator": ["small_herbivore", "large_herbivore", "predator"],
}

# Predator map - what threatens each creature
PREDATOR_MAP = {
    "plant": ["small_herbivore", "large_herbivore"],
    "small_herbivore": ["predator", "apex_predator"],
    "large_herbivore": ["apex_predator"],
    "predator": ["apex_predator"],
    "apex_predator": [],
}

# ============ WATER ECOSYSTEM ============
# Fundamentally different dynamics:
# - Everything moves (drifts with currents)
# - Schooling behavior is stronger
# - Depth affects light (phytoplankton prefer surface)
# - Filter feeding for lower trophic levels

WATER_CREATURE_CONFIGS = {
    "phytoplankton": {
        "speed": 0.3,  # Drifts slowly with current
        "vision_range": 0,
        "max_energy": 30,
        "energy_gain": 0.4,  # Photosynthesis (affected by depth) - reduced
        "reproduction_threshold": 28,
        "reproduction_cost": 12,
        "reproduction_chance": 0.008,  # Slower division
        "max_age": 200,  # Shorter lifespan
        "spread_radius": 15,
        "depth_preference": 0.2,  # Prefers surface (0=top, 1=bottom)
    },
    "zooplankton": {
        "speed": 1.0,
        "vision_range": 30,
        "max_energy": 50,
        "energy_gain": 15,  # Filter feeding - less per meal but constant
        "energy_cost": 0.1,  # Very efficient
        "reproduction_threshold": 40,
        "reproduction_cost": 20,
        "max_age": 400,
        "school_strength": 0.8,  # Strong schooling
    },
    "small_fish": {
        "speed": 2.5,
        "vision_range": 70,
        "max_energy": 100,
        "energy_gain": 25,
        "energy_cost": 0.2,
        "reproduction_threshold": 80,
        "reproduction_cost": 40,
        "max_age": 600,
        "school_strength": 0.9,  # Very strong schooling
    },
    "large_fish": {
        "speed": 2.0,
        "vision_range": 100,
        "max_energy": 180,
        "energy_gain": 50,
        "energy_cost": 0.25,
        "reproduction_threshold": 140,
        "reproduction_cost": 70,
        "max_age": 900,
        "school_strength": 0.3,  # Loose grouping
    },
    "shark": {
        "speed": 2.8,
        "vision_range": 150,
        "max_energy": 300,
        "energy_gain": 80,
        "energy_cost": 0.35,
        "reproduction_threshold": 250,
        "reproduction_cost": 120,
        "max_age": 1500,
        "school_strength": 0.0,  # Solitary
    },
}

# Water food chain
WATER_PREY_MAP = {
    "phytoplankton": [],
    "zooplankton": ["phytoplankton"],
    "small_fish": ["zooplankton", "phytoplankton"],
    "large_fish": ["small_fish", "zooplankton"],
    "shark": ["small_fish", "large_fish"],
}

# Water predator map
WATER_PREDATOR_MAP = {
    "phytoplankton": ["zooplankton", "small_fish"],
    "zooplankton": ["small_fish", "large_fish"],
    "small_fish": ["large_fish", "shark"],
    "large_fish": ["shark"],
    "shark": [],
}
