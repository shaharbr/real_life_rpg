"""Fitbit API integration"""
import os
import requests
from datetime import datetime, timedelta
from app import db
from models import Exercise
from utils.game_logic import process_exercise_rewards

FITBIT_CLIENT_ID = os.getenv('FITBIT_CLIENT_ID')
FITBIT_CLIENT_SECRET = os.getenv('FITBIT_CLIENT_SECRET')
FITBIT_REDIRECT_URI = os.getenv('FITBIT_REDIRECT_URI')

def get_fitbit_auth_url():
    """Generate Fitbit OAuth authorization URL"""
    scope = 'activity heartrate profile'
    auth_url = (
        f"https://www.fitbit.com/oauth2/authorize"
        f"?response_type=code"
        f"&client_id={FITBIT_CLIENT_ID}"
        f"&redirect_uri={FITBIT_REDIRECT_URI}"
        f"&scope={scope}"
    )
    return auth_url

def exchange_code_for_token(code):
    """Exchange authorization code for access token"""
    token_url = "https://api.fitbit.com/oauth2/token"

    data = {
        'client_id': FITBIT_CLIENT_ID,
        'grant_type': 'authorization_code',
        'redirect_uri': FITBIT_REDIRECT_URI,
        'code': code
    }

    auth = (FITBIT_CLIENT_ID, FITBIT_CLIENT_SECRET)

    response = requests.post(token_url, data=data, auth=auth)
    response.raise_for_status()

    token_data = response.json()

    return {
        'access_token': token_data['access_token'],
        'refresh_token': token_data['refresh_token'],
        'user_id': token_data['user_id'],
        'expires_at': datetime.utcnow() + timedelta(seconds=token_data['expires_in'])
    }

def refresh_access_token(refresh_token):
    """Refresh an expired access token"""
    token_url = "https://api.fitbit.com/oauth2/token"

    data = {
        'grant_type': 'refresh_token',
        'refresh_token': refresh_token
    }

    auth = (FITBIT_CLIENT_ID, FITBIT_CLIENT_SECRET)

    response = requests.post(token_url, data=data, auth=auth)
    response.raise_for_status()

    token_data = response.json()

    return {
        'access_token': token_data['access_token'],
        'refresh_token': token_data['refresh_token'],
        'expires_at': datetime.utcnow() + timedelta(seconds=token_data['expires_in'])
    }

def get_valid_token(player):
    """Get a valid access token, refreshing if necessary"""
    if datetime.utcnow() >= player.fitbit_token_expires:
        # Token expired, refresh it
        new_tokens = refresh_access_token(player.fitbit_refresh_token)
        player.fitbit_access_token = new_tokens['access_token']
        player.fitbit_refresh_token = new_tokens['refresh_token']
        player.fitbit_token_expires = new_tokens['expires_at']
        db.session.commit()

    return player.fitbit_access_token

def sync_fitbit_activities(player):
    """Sync recent Fitbit activities for a player"""
    access_token = get_valid_token(player)

    # Get activities from last 7 days
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=7)

    headers = {'Authorization': f'Bearer {access_token}'}

    # Fetch activity logs
    activities_url = f"https://api.fitbit.com/1/user/-/activities/list.json"
    params = {
        'afterDate': start_date.strftime('%Y-%m-%d'),
        'sort': 'desc',
        'limit': 20,
        'offset': 0
    }

    response = requests.get(activities_url, headers=headers, params=params)
    response.raise_for_status()

    data = response.json()
    activities = data.get('activities', [])

    new_activities = []

    for activity in activities:
        activity_id = str(activity['logId'])

        # Check if already imported
        existing = Exercise.query.filter_by(
            player_id=player.id,
            fitbit_activity_id=activity_id
        ).first()

        if existing:
            continue

        # Map Fitbit activity to our exercise types
        activity_name = activity.get('activityName', 'Unknown')
        exercise_type = map_fitbit_activity_type(activity_name)

        # Create exercise record
        exercise = Exercise(
            player_id=player.id,
            exercise_type=exercise_type,
            exercise_name=activity_name,
            duration=activity.get('duration', 0) // 60000,  # Convert ms to minutes
            distance=activity.get('distance', 0),
            steps=activity.get('steps'),
            calories=activity.get('calories'),
            heart_rate_avg=activity.get('averageHeartRate'),
            source='fitbit',
            fitbit_activity_id=activity_id,
            logged_at=datetime.strptime(activity['startTime'], '%Y-%m-%dT%H:%M:%S.%f')
        )

        # Process rewards
        if player.character:
            rewards = process_exercise_rewards(player.character, exercise)
            exercise.experience_gained = rewards['experience']
            exercise.stat_bonuses = str(rewards['stat_bonuses'])

        db.session.add(exercise)
        new_activities.append(exercise)

    db.session.commit()

    return new_activities

def map_fitbit_activity_type(activity_name):
    """Map Fitbit activity names to our exercise types"""
    activity_lower = activity_name.lower()

    if any(word in activity_lower for word in ['run', 'walk', 'bike', 'cycle', 'swim', 'hike']):
        return 'cardio'
    elif any(word in activity_lower for word in ['weights', 'strength', 'lift']):
        return 'strength'
    elif any(word in activity_lower for word in ['yoga', 'stretch', 'pilates']):
        return 'flexibility'
    elif any(word in activity_lower for word in ['sport', 'basketball', 'soccer', 'tennis']):
        return 'sports'
    else:
        return 'cardio'  # Default to cardio
