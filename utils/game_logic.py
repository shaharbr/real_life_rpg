"""Core game logic for character progression and rewards"""
import json
import math

def calculate_level_from_xp(experience):
    """Calculate level based on experience points"""
    # Level formula: level = floor(sqrt(xp / 100))
    return max(1, int(math.sqrt(experience / 100)))

def calculate_xp_for_level(level):
    """Calculate XP required to reach a level"""
    return level * level * 100

def grant_skill_point(character):
    """Grant a skill point to character"""
    character.skill_points += 1

def process_exercise_rewards(character, exercise):
    """
    Process exercise and grant rewards to character
    Returns dict with rewards info
    """
    rewards = {
        'experience': 0,
        'stat_bonuses': {},
        'distance_moved': 0,
        'skill_points_gained': 0,
        'level_up': False
    }

    old_level = character.level

    # Calculate base experience from exercise
    if exercise.exercise_type == 'cardio':
        # Cardio: distance, duration, steps
        base_xp = 0
        if exercise.distance:
            base_xp += exercise.distance * 50  # 50 XP per km
        if exercise.duration:
            base_xp += exercise.duration * 5  # 5 XP per minute
        if exercise.steps:
            base_xp += exercise.steps * 0.05  # 0.05 XP per step

        # Stats: stamina and agility
        stamina_gain = max(1, int(exercise.duration / 20)) if exercise.duration else 0
        agility_gain = max(1, int(exercise.distance / 5)) if exercise.distance else 0

        character.stamina += stamina_gain
        character.agility += agility_gain
        rewards['stat_bonuses'] = {'stamina': stamina_gain, 'agility': agility_gain}

        # Move character in world
        if exercise.distance:
            character.total_distance += exercise.distance
            rewards['distance_moved'] = exercise.distance
            # Simple movement - move along X axis for now
            character.position_x += exercise.distance * 10

    elif exercise.exercise_type == 'strength':
        # Strength training: sets, reps, weight
        base_xp = 0
        if exercise.sets and exercise.reps:
            base_xp += exercise.sets * exercise.reps * 2  # 2 XP per rep
        if exercise.weight:
            base_xp += exercise.weight * exercise.sets * 3  # Bonus for heavier weights

        # Stats: strength
        strength_gain = max(1, int((exercise.sets or 0) * (exercise.reps or 0) / 30))
        character.strength += strength_gain
        rewards['stat_bonuses'] = {'strength': strength_gain}

    elif exercise.exercise_type == 'bodyweight':
        # Bodyweight: reps, sets, duration
        base_xp = 0
        if exercise.sets and exercise.reps:
            base_xp += exercise.sets * exercise.reps * 1.5
        if exercise.duration:
            base_xp += exercise.duration * 3

        # Stats: strength and agility
        strength_gain = max(1, int((exercise.reps or 0) / 20))
        agility_gain = max(1, int((exercise.reps or 0) / 30))
        character.strength += strength_gain
        character.agility += agility_gain
        rewards['stat_bonuses'] = {'strength': strength_gain, 'agility': agility_gain}

    elif exercise.exercise_type == 'flexibility':
        # Yoga/flexibility: duration
        base_xp = exercise.duration * 4 if exercise.duration else 0

        # Stats: wisdom and stamina
        wisdom_gain = max(1, int((exercise.duration or 0) / 15))
        stamina_gain = max(1, int((exercise.duration or 0) / 20))
        character.wisdom += wisdom_gain
        character.stamina += stamina_gain
        rewards['stat_bonuses'] = {'wisdom': wisdom_gain, 'stamina': stamina_gain}

    elif exercise.exercise_type == 'sports':
        # Sports: duration, calories
        base_xp = 0
        if exercise.duration:
            base_xp += exercise.duration * 6
        if exercise.calories:
            base_xp += exercise.calories * 0.5

        # Stats: agility and stamina
        agility_gain = max(1, int((exercise.duration or 0) / 15))
        stamina_gain = max(1, int((exercise.duration or 0) / 20))
        character.agility += agility_gain
        character.stamina += stamina_gain
        rewards['stat_bonuses'] = {'agility': agility_gain, 'stamina': stamina_gain}

    else:
        # Default/unknown exercise type
        base_xp = exercise.duration * 3 if exercise.duration else 50

    # Apply XP multipliers based on heart rate (if available)
    xp_multiplier = 1.0
    if exercise.heart_rate_avg:
        if exercise.heart_rate_avg >= 150:
            xp_multiplier = 1.5  # High intensity
        elif exercise.heart_rate_avg >= 120:
            xp_multiplier = 1.2  # Moderate intensity

    final_xp = int(base_xp * xp_multiplier)
    rewards['experience'] = final_xp

    # Grant XP to character
    character.experience += final_xp

    # Check for level up
    new_level = calculate_level_from_xp(character.experience)
    if new_level > old_level:
        character.level = new_level
        levels_gained = new_level - old_level

        # Grant skill points (1 per level)
        character.skill_points += levels_gained
        rewards['skill_points_gained'] = levels_gained
        rewards['level_up'] = True

        # Increase max resources
        character.max_health += 10 * levels_gained
        character.max_mana += 5 * levels_gained
        character.max_energy += 5 * levels_gained

        # Restore resources on level up
        character.health = character.max_health
        character.mana = character.max_mana
        character.energy = character.max_energy

    return rewards

def restore_energy(character, amount):
    """Restore character energy"""
    character.energy = min(character.max_energy, character.energy + amount)

def consume_energy(character, amount):
    """Consume character energy (returns False if not enough)"""
    if character.energy < amount:
        return False
    character.energy -= amount
    return True
