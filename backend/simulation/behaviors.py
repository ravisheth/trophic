"""Creature behavior logic for the simulation."""
import random
import math
from typing import Optional

from config import PREY_MAP, PREDATOR_MAP, CREATURE_CONFIGS, WATER_PREY_MAP, WATER_PREDATOR_MAP
from .creature import Creature, CreatureType, WATER_CREATURES
from .world import World


def update_plant(plant: Creature, world: World) -> Optional[Creature]:
    """Update a plant - grow and spread with carrying capacity and fertility."""
    # Get local fertility (affects growth rate)
    fertility = world.get_fertility(plant.x, plant.y)

    # Gain energy from sunlight (scaled by fertility)
    base_gain = plant.config["energy_gain"]
    plant.gain_energy(base_gain * fertility)

    # Check local density for carrying capacity
    config = plant.config
    density_radius = config.get("spread_radius", 30) * 1.5
    local_plants = world.count_nearby_of_type(plant.x, plant.y, density_radius, CreatureType.PLANT)

    # Carrying capacity: higher in fertile areas
    max_local_plants = int(6 + fertility * 4)  # 6-14 depending on fertility
    density_factor = max(0, 1 - (local_plants / max_local_plants))

    # Reproduction chance: boosted by fertility, reduced by density
    effective_chance = config["reproduction_chance"] * density_factor * fertility

    if plant.can_reproduce() and random.random() < effective_chance:
        spread_radius = config["spread_radius"]
        offspring = Creature(
            creature_type=CreatureType.PLANT,
            x=plant.x + random.uniform(-spread_radius, spread_radius),
            y=plant.y + random.uniform(-spread_radius, spread_radius),
            energy=config["reproduction_cost"] * 0.5,
        )
        plant.energy -= config["reproduction_cost"]
        offspring._clamp_position()
        return offspring

    return None


def update_herbivore(herbivore: Creature, world: World) -> Optional[Creature]:
    """Update a herbivore - graze, flee, herd, reproduce with satiation."""
    # Digest food over time
    herbivore.digest()

    # Check for predators first - always flee regardless of hunger
    predator_types = [CreatureType(t) for t in PREDATOR_MAP[herbivore.creature_type.value]]
    predator = world.get_nearest_of_types(
        herbivore.x, herbivore.y, herbivore.vision_range, predator_types, herbivore.id
    )

    if predator:
        # Flee from predator at increased speed
        herbivore.move_away_from(predator.x, predator.y, speed_multiplier=1.5)
    elif herbivore.is_hungry():
        # Only look for food if hungry (satiation-based)
        prey_types = [CreatureType(t) for t in PREY_MAP[herbivore.creature_type.value]]
        food = world.get_nearest_of_types(
            herbivore.x, herbivore.y, herbivore.vision_range, prey_types, herbivore.id
        )

        if food:
            dist = herbivore.distance_to(food)
            if dist < 10:  # Close enough to eat
                # Eat the plant with energy transfer efficiency
                herbivore.eat_prey(food, efficiency=0.25)  # Plants transfer more energy
            else:
                herbivore.move_toward(food.x, food.y)
        else:
            # No food visible, try to stay with herd
            herd_center = world.get_herd_center(
                herbivore.x, herbivore.y, herbivore.vision_range * 1.5,
                herbivore.creature_type, herbivore.id
            )
            if herd_center:
                herbivore.move_toward(herd_center[0], herd_center[1], speed_multiplier=0.5)
            else:
                herbivore.wander()
    else:
        # Not hungry - herd behavior (safety in numbers)
        herd_center = world.get_herd_center(
            herbivore.x, herbivore.y, herbivore.vision_range * 1.5,
            herbivore.creature_type, herbivore.id
        )
        if herd_center and random.random() < 0.7:  # 70% chance to move toward herd
            herbivore.move_toward(herd_center[0], herd_center[1], speed_multiplier=0.4)
        else:
            # Wander a bit to prevent clumping too tightly
            herbivore.wander()

    # Consume energy for movement
    herbivore.consume_energy()

    # Try to reproduce if well-fed and random chance
    offspring = None
    if herbivore.can_reproduce() and random.random() < 0.02:
        offspring = herbivore.reproduce()

    return offspring


def update_predator(predator: Creature, world: World) -> Optional[Creature]:
    """Update a predator - hunt, flee from apex, reproduce with satiation."""
    # Digest food over time
    predator.digest()

    # Check for apex predators (if this is a regular predator) - always flee
    predator_types = [CreatureType(t) for t in PREDATOR_MAP[predator.creature_type.value]]
    threat = None
    if predator_types:
        threat = world.get_nearest_of_types(
            predator.x, predator.y, predator.vision_range, predator_types, predator.id
        )

    if threat:
        # Flee from apex predator
        predator.move_away_from(threat.x, threat.y, speed_multiplier=1.3)
    elif predator.is_hungry():
        # Only hunt if hungry (Holling Type II - satiation limits consumption)
        prey_types = [CreatureType(t) for t in PREY_MAP[predator.creature_type.value]]
        prey = world.get_nearest_of_types(
            predator.x, predator.y, predator.vision_range, prey_types, predator.id
        )

        if prey:
            dist = predator.distance_to(prey)
            if dist < 12:  # Close enough to catch
                # Eat the prey with 15% energy transfer (10% rule)
                predator.eat_prey(prey, efficiency=0.15)
            else:
                # Chase at slightly increased speed
                predator.move_toward(prey.x, prey.y, speed_multiplier=1.2)
        else:
            # Wander randomly
            predator.wander()
    else:
        # Not hungry, just wander (satiated predator doesn't hunt)
        predator.wander()

    # Consume energy
    predator.consume_energy()

    # Try to reproduce if well-fed
    offspring = None
    if predator.can_reproduce() and random.random() < 0.015:
        offspring = predator.reproduce()

    return offspring


# ============ WATER ECOSYSTEM BEHAVIORS ============

def apply_current(creature: Creature, world: World):
    """Apply ocean current to creature movement."""
    vx, vy = world.get_current(creature.x, creature.y)
    creature.x += vx
    creature.y += vy
    creature._clamp_position()


def update_phytoplankton(plankton: Creature, world: World) -> Optional[Creature]:
    """Update phytoplankton - photosynthesis affected by depth, drifts with current."""
    # Apply current drift
    apply_current(plankton, world)

    # Slight random drift
    plankton.x += random.uniform(-0.3, 0.3)
    plankton.y += random.uniform(-0.3, 0.3)
    plankton._clamp_position()

    # Base metabolic cost (respiration)
    plankton.energy -= 0.15

    # Photosynthesis - affected by light (depth)
    light_level = world.get_light_level(plankton.y)
    base_gain = plankton.config["energy_gain"]
    plankton.gain_energy(base_gain * light_level)

    # Check local density for carrying capacity
    config = plankton.config
    density_radius = config.get("spread_radius", 15) * 2
    local_plankton = world.count_nearby_of_type(
        plankton.x, plankton.y, density_radius, CreatureType.PHYTOPLANKTON
    )

    # Also check global population
    global_count = world.get_population_counts().get("phytoplankton", 0)
    global_cap = 150  # Hard cap on total phytoplankton
    global_factor = max(0, 1 - (global_count / global_cap)) ** 2

    # Carrying capacity: more plankton allowed near surface (higher light)
    max_local = int(3 + light_level * 3)  # 3-6 depending on light
    density_factor = max(0, 1 - (local_plankton / max_local)) ** 2  # Quadratic falloff

    # Reproduction - cell division (reduced by both local and global density)
    effective_chance = config["reproduction_chance"] * light_level * density_factor * global_factor
    if plankton.can_reproduce() and random.random() < effective_chance:
        spread = config["spread_radius"]
        offspring = Creature(
            creature_type=CreatureType.PHYTOPLANKTON,
            x=plankton.x + random.uniform(-spread, spread),
            y=plankton.y + random.uniform(-spread, spread),
            energy=config["reproduction_cost"] * 0.5,
        )
        plankton.energy -= config["reproduction_cost"]
        offspring._clamp_position()
        return offspring

    return None


def update_zooplankton(zoo: Creature, world: World) -> Optional[Creature]:
    """Update zooplankton - filter feeds, schools strongly."""
    zoo.digest()
    apply_current(zoo, world)

    # Strong schooling behavior
    school_center = world.get_herd_center(
        zoo.x, zoo.y, zoo.vision_range * 2, zoo.creature_type, zoo.id
    )

    # Filter feeding - eat nearby phytoplankton
    if zoo.is_hungry():
        food = world.get_nearest_of_types(
            zoo.x, zoo.y, zoo.vision_range,
            [CreatureType.PHYTOPLANKTON], zoo.id
        )
        if food:
            dist = zoo.distance_to(food)
            if dist < 8:
                zoo.eat_prey(food, efficiency=0.3)
            else:
                zoo.move_toward(food.x, food.y, speed_multiplier=0.8)
        elif school_center:
            zoo.move_toward(school_center[0], school_center[1], speed_multiplier=0.6)
        else:
            zoo.wander()
    else:
        # School when not feeding
        if school_center and random.random() < 0.8:
            zoo.move_toward(school_center[0], school_center[1], speed_multiplier=0.5)
        else:
            zoo.wander()

    zoo.consume_energy()

    offspring = None
    if zoo.can_reproduce() and random.random() < 0.02:
        offspring = zoo.reproduce()

    return offspring


def update_small_fish(fish: Creature, world: World) -> Optional[Creature]:
    """Update small fish - schools tightly, eats zooplankton."""
    fish.digest()
    apply_current(fish, world)

    # Check for predators
    predators = [CreatureType.LARGE_FISH, CreatureType.SHARK]
    threat = world.get_nearest_of_types(fish.x, fish.y, fish.vision_range, predators, fish.id)

    school_center = world.get_herd_center(
        fish.x, fish.y, fish.vision_range * 1.5, fish.creature_type, fish.id
    )

    if threat:
        # Flee but try to stay with school
        fish.move_away_from(threat.x, threat.y, speed_multiplier=1.5)
        if school_center:
            # Bias toward school while fleeing
            fish.x += (school_center[0] - fish.x) * 0.1
            fish.y += (school_center[1] - fish.y) * 0.1
    elif fish.is_hungry():
        prey_types = [CreatureType.ZOOPLANKTON, CreatureType.PHYTOPLANKTON]
        food = world.get_nearest_of_types(fish.x, fish.y, fish.vision_range, prey_types, fish.id)
        if food:
            dist = fish.distance_to(food)
            if dist < 10:
                fish.eat_prey(food, efficiency=0.2)
            else:
                fish.move_toward(food.x, food.y)
        elif school_center:
            fish.move_toward(school_center[0], school_center[1], speed_multiplier=0.7)
        else:
            fish.wander()
    else:
        # Tight schooling
        if school_center and random.random() < 0.9:
            fish.move_toward(school_center[0], school_center[1], speed_multiplier=0.6)
        else:
            fish.wander()

    fish._clamp_position()
    fish.consume_energy()

    offspring = None
    if fish.can_reproduce() and random.random() < 0.018:
        offspring = fish.reproduce()

    return offspring


def update_large_fish(fish: Creature, world: World) -> Optional[Creature]:
    """Update large fish - hunts smaller fish, loose grouping."""
    fish.digest()
    apply_current(fish, world)

    # Check for sharks
    threat = world.get_nearest_of_types(fish.x, fish.y, fish.vision_range, [CreatureType.SHARK], fish.id)

    if threat:
        fish.move_away_from(threat.x, threat.y, speed_multiplier=1.3)
    elif fish.is_hungry():
        prey_types = [CreatureType.SMALL_FISH, CreatureType.ZOOPLANKTON]
        prey = world.get_nearest_of_types(fish.x, fish.y, fish.vision_range, prey_types, fish.id)
        if prey:
            dist = fish.distance_to(prey)
            if dist < 12:
                fish.eat_prey(prey, efficiency=0.15)
            else:
                fish.move_toward(prey.x, prey.y, speed_multiplier=1.1)
        else:
            fish.wander()
    else:
        # Loose grouping
        group_center = world.get_herd_center(
            fish.x, fish.y, fish.vision_range, fish.creature_type, fish.id
        )
        if group_center and random.random() < 0.3:
            fish.move_toward(group_center[0], group_center[1], speed_multiplier=0.4)
        else:
            fish.wander()

    fish._clamp_position()
    fish.consume_energy()

    offspring = None
    if fish.can_reproduce() and random.random() < 0.012:
        offspring = fish.reproduce()

    return offspring


def update_shark(shark: Creature, world: World) -> Optional[Creature]:
    """Update shark - apex predator, solitary, efficient hunter."""
    shark.digest()
    # Sharks less affected by current
    vx, vy = world.get_current(shark.x, shark.y)
    shark.x += vx * 0.3
    shark.y += vy * 0.3

    if shark.is_hungry():
        prey_types = [CreatureType.SMALL_FISH, CreatureType.LARGE_FISH]
        prey = world.get_nearest_of_types(shark.x, shark.y, shark.vision_range, prey_types, shark.id)
        if prey:
            dist = shark.distance_to(prey)
            if dist < 15:
                shark.eat_prey(prey, efficiency=0.12)
            else:
                # Sharks are fast hunters
                shark.move_toward(prey.x, prey.y, speed_multiplier=1.3)
        else:
            # Patrol - wider wandering
            shark.direction += random.uniform(-0.2, 0.2)
            shark.x += math.cos(shark.direction) * shark.speed * 1.2
            shark.y += math.sin(shark.direction) * shark.speed * 1.2
    else:
        # Slow cruising when full
        shark.direction += random.uniform(-0.1, 0.1)
        shark.x += math.cos(shark.direction) * shark.speed * 0.5
        shark.y += math.sin(shark.direction) * shark.speed * 0.5

    shark._clamp_position()
    shark.consume_energy()

    offspring = None
    if shark.can_reproduce() and random.random() < 0.008:
        offspring = shark.reproduce()

    return offspring


def update_creature(creature: Creature, world: World) -> Optional[Creature]:
    """Update a creature based on its type. Returns offspring if reproduced."""
    if not creature.is_alive:
        return None

    offspring = None

    # Land ecosystem creatures
    if creature.creature_type == CreatureType.PLANT:
        offspring = update_plant(creature, world)
    elif creature.creature_type in (CreatureType.SMALL_HERBIVORE, CreatureType.LARGE_HERBIVORE):
        offspring = update_herbivore(creature, world)
    elif creature.creature_type in (CreatureType.PREDATOR, CreatureType.APEX_PREDATOR):
        offspring = update_predator(creature, world)
    # Water ecosystem creatures
    elif creature.creature_type == CreatureType.PHYTOPLANKTON:
        offspring = update_phytoplankton(creature, world)
    elif creature.creature_type == CreatureType.ZOOPLANKTON:
        offspring = update_zooplankton(creature, world)
    elif creature.creature_type == CreatureType.SMALL_FISH:
        offspring = update_small_fish(creature, world)
    elif creature.creature_type == CreatureType.LARGE_FISH:
        offspring = update_large_fish(creature, world)
    elif creature.creature_type == CreatureType.SHARK:
        offspring = update_shark(creature, world)

    # Age the creature
    creature.update_age()

    return offspring
