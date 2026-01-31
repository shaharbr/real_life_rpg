from flask import Blueprint, request, jsonify, session
from app import db
from models import Player, Character, Exercise
from utils.game_logic import process_exercise_rewards
from datetime import datetime

bp = Blueprint('exercise', __name__, url_prefix='/api/exercise')

def require_auth(f):
    def wrapper(*args, **kwargs):
        if 'player_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

@bp.route('/log', methods=['POST'])
@require_auth
def log_exercise():
    player_id = session['player_id']
    player = Player.query.get(player_id)

    if not player.character:
        return jsonify({'error': 'No character found'}), 404

    data = request.json
    exercise_type = data.get('exercise_type')
    exercise_name = data.get('exercise_name', '')

    # Create exercise record
    exercise = Exercise(
        player_id=player_id,
        exercise_type=exercise_type,
        exercise_name=exercise_name,
        duration=data.get('duration'),
        distance=data.get('distance'),
        steps=data.get('steps'),
        calories=data.get('calories'),
        heart_rate_avg=data.get('heart_rate_avg'),
        reps=data.get('reps'),
        sets=data.get('sets'),
        weight=data.get('weight'),
        source='manual'
    )

    # Process rewards
    rewards = process_exercise_rewards(player.character, exercise)
    exercise.experience_gained = rewards['experience']
    exercise.stat_bonuses = str(rewards['stat_bonuses'])

    db.session.add(exercise)
    db.session.commit()

    return jsonify({
        'message': 'Exercise logged successfully',
        'exercise_id': exercise.id,
        'rewards': rewards,
        'character': {
            'level': player.character.level,
            'experience': player.character.experience,
            'skill_points': player.character.skill_points
        }
    }), 201

@bp.route('/history', methods=['GET'])
@require_auth
def get_exercise_history():
    player_id = session['player_id']
    limit = request.args.get('limit', 20, type=int)

    exercises = Exercise.query.filter_by(player_id=player_id)\
        .order_by(Exercise.logged_at.desc())\
        .limit(limit)\
        .all()

    return jsonify({
        'exercises': [exercise_to_dict(e) for e in exercises]
    })

@bp.route('/types', methods=['GET'])
def get_exercise_types():
    """Return available exercise types and their stat mappings"""
    return jsonify({
        'cardio': {
            'name': 'Cardio',
            'examples': ['Running', 'Cycling', 'Swimming', 'Jump Rope'],
            'primary_stats': ['stamina', 'agility'],
            'metrics': ['duration', 'distance', 'steps', 'calories', 'heart_rate_avg']
        },
        'strength': {
            'name': 'Strength Training',
            'examples': ['Bench Press', 'Squats', 'Deadlift', 'Shoulder Press'],
            'primary_stats': ['strength'],
            'metrics': ['sets', 'reps', 'weight']
        },
        'bodyweight': {
            'name': 'Bodyweight Exercise',
            'examples': ['Push-ups', 'Pull-ups', 'Sit-ups', 'Planks'],
            'primary_stats': ['strength', 'agility'],
            'metrics': ['sets', 'reps', 'duration']
        },
        'flexibility': {
            'name': 'Flexibility & Yoga',
            'examples': ['Yoga', 'Stretching', 'Pilates'],
            'primary_stats': ['wisdom', 'stamina'],
            'metrics': ['duration']
        },
        'sports': {
            'name': 'Sports & Recreation',
            'examples': ['Basketball', 'Soccer', 'Tennis', 'Martial Arts'],
            'primary_stats': ['agility', 'stamina'],
            'metrics': ['duration', 'calories']
        }
    })

def exercise_to_dict(exercise):
    return {
        'id': exercise.id,
        'exercise_type': exercise.exercise_type,
        'exercise_name': exercise.exercise_name,
        'duration': exercise.duration,
        'distance': exercise.distance,
        'steps': exercise.steps,
        'calories': exercise.calories,
        'heart_rate_avg': exercise.heart_rate_avg,
        'reps': exercise.reps,
        'sets': exercise.sets,
        'weight': exercise.weight,
        'experience_gained': exercise.experience_gained,
        'source': exercise.source,
        'logged_at': exercise.logged_at.isoformat()
    }
