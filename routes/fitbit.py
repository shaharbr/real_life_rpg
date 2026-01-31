from flask import Blueprint, request, jsonify, session, redirect
from app import db
from models import Player, Exercise
from utils.fitbit_client import get_fitbit_auth_url, exchange_code_for_token, sync_fitbit_activities
import os

bp = Blueprint('fitbit', __name__, url_prefix='/api/fitbit')

def require_auth(f):
    def wrapper(*args, **kwargs):
        if 'player_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

@bp.route('/connect', methods=['GET'])
@require_auth
def connect_fitbit():
    """Initiate Fitbit OAuth flow"""
    auth_url = get_fitbit_auth_url()
    return jsonify({'auth_url': auth_url})

@bp.route('/callback', methods=['GET'])
def fitbit_callback():
    """Handle Fitbit OAuth callback"""
    code = request.args.get('code')
    player_id = session.get('player_id')

    if not code or not player_id:
        return jsonify({'error': 'Invalid callback'}), 400

    player = Player.query.get(player_id)
    if not player:
        return jsonify({'error': 'Player not found'}), 404

    # Exchange code for tokens
    token_data = exchange_code_for_token(code)

    player.fitbit_user_id = token_data['user_id']
    player.fitbit_access_token = token_data['access_token']
    player.fitbit_refresh_token = token_data['refresh_token']
    player.fitbit_token_expires = token_data['expires_at']

    db.session.commit()

    # Redirect back to app with success
    return redirect('/?fitbit=connected')

@bp.route('/sync', methods=['POST'])
@require_auth
def sync_activities():
    """Manually trigger Fitbit activity sync"""
    player_id = session['player_id']
    player = Player.query.get(player_id)

    if not player.fitbit_user_id:
        return jsonify({'error': 'Fitbit not connected'}), 400

    # Sync activities from last 7 days
    new_activities = sync_fitbit_activities(player)

    return jsonify({
        'message': 'Sync completed',
        'new_activities': len(new_activities)
    })

@bp.route('/disconnect', methods=['POST'])
@require_auth
def disconnect_fitbit():
    """Disconnect Fitbit account"""
    player_id = session['player_id']
    player = Player.query.get(player_id)

    player.fitbit_user_id = None
    player.fitbit_access_token = None
    player.fitbit_refresh_token = None
    player.fitbit_token_expires = None

    db.session.commit()

    return jsonify({'message': 'Fitbit disconnected successfully'})
