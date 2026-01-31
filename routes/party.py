from flask import Blueprint, request, jsonify, session
from app import db
from models import Player, Character, Party, PartyMember

bp = Blueprint('party', __name__, url_prefix='/api/party')

def require_auth(f):
    def wrapper(*args, **kwargs):
        if 'player_id' not in session:
            return jsonify({'error': 'Not authenticated'}), 401
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

@bp.route('/create', methods=['POST'])
@require_auth
def create_party():
    player_id = session['player_id']
    player = Player.query.get(player_id)

    if not player.character:
        return jsonify({'error': 'No character found'}), 404

    if player.character.party_membership:
        return jsonify({'error': 'Already in a party'}), 400

    data = request.json
    party_name = data.get('name')

    if not party_name:
        return jsonify({'error': 'Party name is required'}), 400

    party = Party(
        name=party_name,
        leader_id=player.character.id
    )
    db.session.add(party)
    db.session.flush()

    # Add creator as first member
    member = PartyMember(
        party_id=party.id,
        character_id=player.character.id
    )
    db.session.add(member)
    db.session.commit()

    return jsonify({
        'message': 'Party created successfully',
        'party': party_to_dict(party)
    }), 201

@bp.route('/join/<int:party_id>', methods=['POST'])
@require_auth
def join_party(party_id):
    player_id = session['player_id']
    player = Player.query.get(player_id)

    if not player.character:
        return jsonify({'error': 'No character found'}), 404

    if player.character.party_membership:
        return jsonify({'error': 'Already in a party'}), 400

    party = Party.query.get(party_id)
    if not party:
        return jsonify({'error': 'Party not found'}), 404

    member = PartyMember(
        party_id=party.id,
        character_id=player.character.id
    )
    db.session.add(member)
    db.session.commit()

    return jsonify({
        'message': 'Joined party successfully',
        'party': party_to_dict(party)
    })

@bp.route('/leave', methods=['POST'])
@require_auth
def leave_party():
    player_id = session['player_id']
    player = Player.query.get(player_id)

    if not player.character or not player.character.party_membership:
        return jsonify({'error': 'Not in a party'}), 404

    membership = player.character.party_membership
    party = membership.party

    # If leader is leaving and party has other members, transfer leadership
    if party.leader_id == player.character.id:
        other_members = [m for m in party.members if m.character_id != player.character.id]
        if other_members:
            party.leader_id = other_members[0].character_id
        else:
            # Last member leaving, delete party
            db.session.delete(party)

    db.session.delete(membership)
    db.session.commit()

    return jsonify({'message': 'Left party successfully'})

@bp.route('/my-party', methods=['GET'])
@require_auth
def get_my_party():
    player_id = session['player_id']
    player = Player.query.get(player_id)

    if not player.character or not player.character.party_membership:
        return jsonify({'error': 'Not in a party'}), 404

    party = player.character.party_membership.party

    return jsonify(party_to_dict(party))

@bp.route('/list', methods=['GET'])
def list_parties():
    """List all active parties"""
    parties = Party.query.all()
    return jsonify({
        'parties': [party_to_dict(p) for p in parties]
    })

def party_to_dict(party):
    return {
        'id': party.id,
        'name': party.name,
        'leader_id': party.leader_id,
        'leader_name': party.leader.name,
        'total_experience': party.total_experience,
        'member_count': len(party.members),
        'members': [{
            'character_id': m.character.id,
            'character_name': m.character.name,
            'level': m.character.level,
            'contribution_points': m.contribution_points,
            'joined_at': m.joined_at.isoformat()
        } for m in party.members],
        'created_at': party.created_at.isoformat()
    }
