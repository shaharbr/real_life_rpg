"""Initialize game data like skill trees"""
from app import db
from models import SkillTree
import json

def initialize_skill_trees():
    """Create initial skill trees if they don't exist"""

    # Check if already initialized
    if SkillTree.query.count() > 0:
        return

    # Combat Skill Tree
    combat_skills = [
        {
            'id': 'power_strike',
            'name': 'Power Strike',
            'description': 'Increase damage from strength exercises',
            'level': 1,
            'max_level': 5,
            'requires': [],
            'cost': 1,
            'effect': {'type': 'damage_bonus', 'value': 10}
        },
        {
            'id': 'endurance_training',
            'name': 'Endurance Training',
            'description': 'Increase stamina gains from cardio',
            'level': 1,
            'max_level': 5,
            'requires': [],
            'cost': 1,
            'effect': {'type': 'stat_multiplier', 'stat': 'stamina', 'value': 1.2}
        },
        {
            'id': 'warrior_rage',
            'name': 'Warrior Rage',
            'description': 'Bonus XP when exercising at high heart rate',
            'level': 2,
            'max_level': 3,
            'requires': ['power_strike'],
            'cost': 1,
            'effect': {'type': 'xp_multiplier', 'value': 1.15}
        },
        {
            'id': 'iron_body',
            'name': 'Iron Body',
            'description': 'Massively increase max health',
            'level': 2,
            'max_level': 3,
            'requires': ['endurance_training'],
            'cost': 1,
            'effect': {'type': 'max_health', 'value': 50}
        },
        {
            'id': 'berserker',
            'name': 'Berserker',
            'description': 'Ultimate combat ability - huge strength bonus',
            'level': 3,
            'max_level': 1,
            'requires': ['warrior_rage', 'iron_body'],
            'cost': 2,
            'effect': {'type': 'stat_bonus', 'stat': 'strength', 'value': 20}
        }
    ]

    combat_tree = SkillTree(
        name='Combat',
        description='Master physical combat through strength and endurance',
        icon='⚔️',
        skills_data=json.dumps(combat_skills)
    )

    # Magic Skill Tree
    magic_skills = [
        {
            'id': 'mana_pool',
            'name': 'Expanded Mana Pool',
            'description': 'Increase maximum mana',
            'level': 1,
            'max_level': 5,
            'requires': [],
            'cost': 1,
            'effect': {'type': 'max_mana', 'value': 20}
        },
        {
            'id': 'mental_focus',
            'name': 'Mental Focus',
            'description': 'Gain intelligence from flexibility exercises',
            'level': 1,
            'max_level': 5,
            'requires': [],
            'cost': 1,
            'effect': {'type': 'stat_multiplier', 'stat': 'intelligence', 'value': 1.2}
        },
        {
            'id': 'elemental_mastery',
            'name': 'Elemental Mastery',
            'description': 'Unlock elemental spells and abilities',
            'level': 2,
            'max_level': 3,
            'requires': ['mental_focus'],
            'cost': 1,
            'effect': {'type': 'unlock_spells', 'spells': ['fireball', 'ice_shard']}
        },
        {
            'id': 'arcane_knowledge',
            'name': 'Arcane Knowledge',
            'description': 'Bonus XP from all activities',
            'level': 2,
            'max_level': 3,
            'requires': ['mana_pool'],
            'cost': 1,
            'effect': {'type': 'xp_multiplier', 'value': 1.1}
        },
        {
            'id': 'archmage',
            'name': 'Archmage',
            'description': 'Master of magic - massive intelligence boost',
            'level': 3,
            'max_level': 1,
            'requires': ['elemental_mastery', 'arcane_knowledge'],
            'cost': 2,
            'effect': {'type': 'stat_bonus', 'stat': 'intelligence', 'value': 25}
        }
    ]

    magic_tree = SkillTree(
        name='Magic',
        description='Harness mystical energies through mental discipline',
        icon='🔮',
        skills_data=json.dumps(magic_skills)
    )

    # Healing Skill Tree
    healing_skills = [
        {
            'id': 'first_aid',
            'name': 'First Aid',
            'description': 'Restore health after each workout',
            'level': 1,
            'max_level': 5,
            'requires': [],
            'cost': 1,
            'effect': {'type': 'health_regen', 'value': 10}
        },
        {
            'id': 'meditation',
            'name': 'Meditation',
            'description': 'Gain wisdom from yoga and flexibility work',
            'level': 1,
            'max_level': 5,
            'requires': [],
            'cost': 1,
            'effect': {'type': 'stat_multiplier', 'stat': 'wisdom', 'value': 1.3}
        },
        {
            'id': 'group_heal',
            'name': 'Group Healing',
            'description': 'Your workouts grant small bonuses to party members',
            'level': 2,
            'max_level': 3,
            'requires': ['first_aid'],
            'cost': 1,
            'effect': {'type': 'party_bonus', 'value': 5}
        },
        {
            'id': 'inner_peace',
            'name': 'Inner Peace',
            'description': 'Reduce energy cost of all activities',
            'level': 2,
            'max_level': 3,
            'requires': ['meditation'],
            'cost': 1,
            'effect': {'type': 'energy_efficiency', 'value': 0.8}
        },
        {
            'id': 'divine_blessing',
            'name': 'Divine Blessing',
            'description': 'Ultimate healing - massive wisdom and health boost',
            'level': 3,
            'max_level': 1,
            'requires': ['group_heal', 'inner_peace'],
            'cost': 2,
            'effect': {'type': 'stat_bonus', 'stats': {'wisdom': 20, 'max_health': 100}}
        }
    ]

    healing_tree = SkillTree(
        name='Healing',
        description='Support yourself and allies through wisdom and recovery',
        icon='✨',
        skills_data=json.dumps(healing_skills)
    )

    # Agility Skill Tree
    agility_skills = [
        {
            'id': 'swift_foot',
            'name': 'Swift Foot',
            'description': 'Move further in the game world per km run',
            'level': 1,
            'max_level': 5,
            'requires': [],
            'cost': 1,
            'effect': {'type': 'movement_multiplier', 'value': 1.2}
        },
        {
            'id': 'acrobatics',
            'name': 'Acrobatics',
            'description': 'Gain extra agility from bodyweight exercises',
            'level': 1,
            'max_level': 5,
            'requires': [],
            'cost': 1,
            'effect': {'type': 'stat_multiplier', 'stat': 'agility', 'value': 1.3}
        },
        {
            'id': 'dodge',
            'name': 'Dodge',
            'description': 'Chance to avoid damage in combat events',
            'level': 2,
            'max_level': 3,
            'requires': ['acrobatics'],
            'cost': 1,
            'effect': {'type': 'dodge_chance', 'value': 15}
        },
        {
            'id': 'explorer',
            'name': 'Explorer',
            'description': 'Find bonus loot while traveling',
            'level': 2,
            'max_level': 3,
            'requires': ['swift_foot'],
            'cost': 1,
            'effect': {'type': 'loot_bonus', 'value': 1.25}
        },
        {
            'id': 'shadow_master',
            'name': 'Shadow Master',
            'description': 'Master of agility - huge agility boost',
            'level': 3,
            'max_level': 1,
            'requires': ['dodge', 'explorer'],
            'cost': 2,
            'effect': {'type': 'stat_bonus', 'stat': 'agility', 'value': 25}
        }
    ]

    agility_tree = SkillTree(
        name='Agility',
        description='Master speed and dexterity through cardio and bodyweight training',
        icon='🏃',
        skills_data=json.dumps(agility_skills)
    )

    # Add all trees to database
    db.session.add(combat_tree)
    db.session.add(magic_tree)
    db.session.add(healing_tree)
    db.session.add(agility_tree)
    db.session.commit()

    print("✓ Skill trees initialized")
