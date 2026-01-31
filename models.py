from app import db
from datetime import datetime
import json

class Player(db.Model):
    __tablename__ = 'players'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Fitbit integration (optional)
    fitbit_user_id = db.Column(db.String(120), unique=True, nullable=True)
    fitbit_access_token = db.Column(db.String(512), nullable=True)
    fitbit_refresh_token = db.Column(db.String(512), nullable=True)
    fitbit_token_expires = db.Column(db.DateTime, nullable=True)

    # Relationships
    character = db.relationship('Character', backref='player', uselist=False, cascade='all, delete-orphan')
    exercises = db.relationship('Exercise', backref='player', cascade='all, delete-orphan')

class Character(db.Model):
    __tablename__ = 'characters'

    id = db.Column(db.Integer, primary_key=True)
    player_id = db.Column(db.Integer, db.ForeignKey('players.id'), nullable=False)
    name = db.Column(db.String(80), nullable=False)
    level = db.Column(db.Integer, default=1)
    experience = db.Column(db.Integer, default=0)

    # Core stats
    strength = db.Column(db.Integer, default=10)
    agility = db.Column(db.Integer, default=10)
    stamina = db.Column(db.Integer, default=10)
    intelligence = db.Column(db.Integer, default=10)
    wisdom = db.Column(db.Integer, default=10)

    # Resources
    health = db.Column(db.Integer, default=100)
    max_health = db.Column(db.Integer, default=100)
    mana = db.Column(db.Integer, default=50)
    max_mana = db.Column(db.Integer, default=50)
    energy = db.Column(db.Integer, default=100)
    max_energy = db.Column(db.Integer, default=100)

    # Position in game world
    position_x = db.Column(db.Float, default=0.0)
    position_y = db.Column(db.Float, default=0.0)
    total_distance = db.Column(db.Float, default=0.0)  # in km

    # Skill points available to spend
    skill_points = db.Column(db.Integer, default=0)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    skills = db.relationship('CharacterSkill', backref='character', cascade='all, delete-orphan')
    party_membership = db.relationship('PartyMember', backref='character', uselist=False, cascade='all, delete-orphan')

class SkillTree(db.Model):
    __tablename__ = 'skill_trees'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)  # e.g., "Combat", "Magic", "Healing"
    description = db.Column(db.Text)
    icon = db.Column(db.String(50))  # icon identifier

    # Skills in this tree (stored as JSON)
    # Format: [{"id": "fireball", "name": "Fireball", "level": 1, "requires": [], "cost": 1, "effect": {...}}, ...]
    skills_data = db.Column(db.Text, nullable=False)

    def get_skills(self):
        return json.loads(self.skills_data)

    def set_skills(self, skills):
        self.skills_data = json.dumps(skills)

class CharacterSkill(db.Model):
    __tablename__ = 'character_skills'

    id = db.Column(db.Integer, primary_key=True)
    character_id = db.Column(db.Integer, db.ForeignKey('characters.id'), nullable=False)
    skill_tree_id = db.Column(db.Integer, db.ForeignKey('skill_trees.id'), nullable=False)
    skill_id = db.Column(db.String(80), nullable=False)  # references skill in SkillTree.skills_data
    level = db.Column(db.Integer, default=1)
    unlocked_at = db.Column(db.DateTime, default=datetime.utcnow)

    skill_tree = db.relationship('SkillTree', backref='character_skills')

class Exercise(db.Model):
    __tablename__ = 'exercises'

    id = db.Column(db.Integer, primary_key=True)
    player_id = db.Column(db.Integer, db.ForeignKey('players.id'), nullable=False)

    # Exercise details
    exercise_type = db.Column(db.String(80), nullable=False)  # "running", "lifting", "bodyweight", etc.
    exercise_name = db.Column(db.String(120))  # "Bench Press", "Push-ups", etc.

    # Metrics (different exercises use different fields)
    duration = db.Column(db.Integer)  # minutes
    distance = db.Column(db.Float)  # km
    steps = db.Column(db.Integer)
    calories = db.Column(db.Integer)
    heart_rate_avg = db.Column(db.Integer)
    reps = db.Column(db.Integer)
    sets = db.Column(db.Integer)
    weight = db.Column(db.Float)  # kg

    # Rewards granted
    experience_gained = db.Column(db.Integer, default=0)
    stat_bonuses = db.Column(db.Text)  # JSON: {"strength": 2, "stamina": 1}

    # Source
    source = db.Column(db.String(20), default='manual')  # 'manual' or 'fitbit'
    fitbit_activity_id = db.Column(db.String(120), unique=True, nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    logged_at = db.Column(db.DateTime, default=datetime.utcnow)

class Party(db.Model):
    __tablename__ = 'parties'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    leader_id = db.Column(db.Integer, db.ForeignKey('characters.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Party stats/progress
    total_experience = db.Column(db.Integer, default=0)
    active_quest = db.Column(db.Text)  # JSON for quest data

    # Relationships
    leader = db.relationship('Character', foreign_keys=[leader_id])
    members = db.relationship('PartyMember', backref='party', cascade='all, delete-orphan')

class PartyMember(db.Model):
    __tablename__ = 'party_members'

    id = db.Column(db.Integer, primary_key=True)
    party_id = db.Column(db.Integer, db.ForeignKey('parties.id'), nullable=False)
    character_id = db.Column(db.Integer, db.ForeignKey('characters.id'), nullable=False, unique=True)
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)
    contribution_points = db.Column(db.Integer, default=0)
