from flask import Blueprint, request, jsonify, session
from app import db
from models import Player, Character, SkillTree, CharacterSkill
from utils.game_logic import calculate_level_from_xp, grant_skill_point

bp = Blueprint('character', __name__, url_prefix='/api/character')

def require_auth(f):
    def wrapper(*args, **kwargs):
        if 'player_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

@bp.route('/create', methods=['POST'])
@require_auth
def create_character():
    player_id = session['player_id']
    player = Player.query.get(player_id)

    if player.character:
        return jsonify({'error': 'Character already exists'}), 400

    data = request.json
    name = data.get('name')

    if not name:
        return jsonify({'error': 'Character name is required'}), 400

    character = Character(
        player_id=player_id,
        name=name
    )
    db.session.add(character)
    db.session.commit()

    return jsonify({
        'message': 'Character created successfully',
        'character': character_to_dict(character)
    }), 201

@bp.route('/', methods=['GET'])
@require_auth
def get_character():
    player_id = session['player_id']
    player = Player.query.get(player_id)

    if not player.character:
        return jsonify({'error': 'No character found'}), 404

    return jsonify(character_to_dict(player.character))

@bp.route('/skills', methods=['GET'])
@require_auth
def get_character_skills():
    player_id = session['player_id']
    player = Player.query.get(player_id)

    if not player.character:
        return jsonify({'error': 'No character found'}), 404

    character = player.character
    skill_trees = SkillTree.query.all()

    result = []
    for tree in skill_trees:
        character_skills = CharacterSkill.query.filter_by(
            character_id=character.id,
            skill_tree_id=tree.id
        ).all()

        unlocked_skills = {
            cs.skill_id: {'level': cs.level, 'unlocked_at': cs.unlocked_at.isoformat()}
            for cs in character_skills
        }

        result.append({
            'tree_id': tree.id,
            'tree_name': tree.name,
            'description': tree.description,
            'icon': tree.icon,
            'skills': tree.get_skills(),
            'unlocked': unlocked_skills
        })

    return jsonify({
        'skill_trees': result,
        'available_points': character.skill_points
    })

@bp.route('/skills/unlock', methods=['POST'])
@require_auth
def unlock_skill():
    player_id = session['player_id']
    player = Player.query.get(player_id)

    if not player.character:
        return jsonify({'error': 'No character found'}), 404

    data = request.json
    skill_tree_id = data.get('skill_tree_id')
    skill_id = data.get('skill_id')

    character = player.character

    if character.skill_points < 1:
        return jsonify({'error': 'Not enough skill points'}), 400

    # Check if already unlocked
    existing = CharacterSkill.query.filter_by(
        character_id=character.id,
        skill_tree_id=skill_tree_id,
        skill_id=skill_id
    ).first()

    if existing:
        # Level up the skill
        existing.level += 1
        character.skill_points -= 1
    else:
        # Unlock new skill
        new_skill = CharacterSkill(
            character_id=character.id,
            skill_tree_id=skill_tree_id,
            skill_id=skill_id,
            level=1
        )
        db.session.add(new_skill)
        character.skill_points -= 1

    db.session.commit()

    return jsonify({
        'message': 'Skill unlocked/upgraded successfully',
        'available_points': character.skill_points
    })

def character_to_dict(character):
    return {
        'id': character.id,
        'name': character.name,
        'level': character.level,
        'experience': character.experience,
        'stats': {
            'strength': character.strength,
            'agility': character.agility,
            'stamina': character.stamina,
            'intelligence': character.intelligence,
            'wisdom': character.wisdom
        },
        'resources': {
            'health': character.health,
            'max_health': character.max_health,
            'mana': character.mana,
            'max_mana': character.max_mana,
            'energy': character.energy,
            'max_energy': character.max_energy
        },
        'position': {
            'x': character.position_x,
            'y': character.position_y,
            'total_distance': character.total_distance
        },
        'skill_points': character.skill_points
    }
