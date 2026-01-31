from flask import Blueprint, request, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash
from app import db
from models import Player, Character

bp = Blueprint('auth', __name__, url_prefix='/api/auth')

@bp.route('/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')

    if not username or not email or not password:
        return jsonify({'error': 'Missing required fields'}), 400

    # Check if user exists
    if Player.query.filter_by(username=username).first():
        return jsonify({'error': 'Username already exists'}), 400
    if Player.query.filter_by(email=email).first():
        return jsonify({'error': 'Email already exists'}), 400

    # Create player
    player = Player(
        username=username,
        email=email,
        password_hash=generate_password_hash(password)
    )
    db.session.add(player)
    db.session.commit()

    session['player_id'] = player.id

    return jsonify({
        'message': 'Player registered successfully',
        'player': {
            'id': player.id,
            'username': player.username,
            'email': player.email
        }
    }), 201

@bp.route('/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')

    player = Player.query.filter_by(username=username).first()

    if not player or not check_password_hash(player.password_hash, password):
        return jsonify({'error': 'Invalid credentials'}), 401

    session['player_id'] = player.id

    return jsonify({
        'message': 'Login successful',
        'player': {
            'id': player.id,
            'username': player.username,
            'email': player.email,
            'has_character': player.character is not None
        }
    })

@bp.route('/logout', methods=['POST'])
def logout():
    session.pop('player_id', None)
    return jsonify({'message': 'Logged out successfully'})

@bp.route('/me', methods=['GET'])
def get_current_player():
    player_id = session.get('player_id')
    if not player_id:
        return jsonify({'error': 'Not authenticated'}), 401

    player = Player.query.get(player_id)
    if not player:
        return jsonify({'error': 'Player not found'}), 404

    return jsonify({
        'id': player.id,
        'username': player.username,
        'email': player.email,
        'has_character': player.character is not None,
        'has_fitbit': player.fitbit_user_id is not None
    })
