from flask import Flask, jsonify, request, session, redirect, url_for
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv
import os
from datetime import datetime

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-me')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URI', 'sqlite:///game.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

CORS(app)
db = SQLAlchemy(app)

# Import models and routes
from models import Player, Character, Exercise, SkillTree, CharacterSkill, Party, PartyMember
from routes import auth, character, exercise, fitbit, party

# Register blueprints
app.register_blueprint(auth.bp)
app.register_blueprint(character.bp)
app.register_blueprint(exercise.bp)
app.register_blueprint(fitbit.bp)
app.register_blueprint(party.bp)

@app.route('/')
def index():
    return app.send_static_file('index.html')

@app.route('/health')
def health():
    return jsonify({'status': 'ok', 'message': 'Real-Life RPG API is running'})

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Initialize skill trees if they don't exist
        from utils.initialize_data import initialize_skill_trees
        initialize_skill_trees()

    app.run(debug=True, host='0.0.0.0', port=5000)
