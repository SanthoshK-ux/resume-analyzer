from datetime import datetime, timezone
from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    create_access_token, get_jwt, get_jwt_identity, jwt_required,
    set_access_cookies, unset_jwt_cookies
)
from sqlalchemy.exc import IntegrityError
from extensions import db, limiter
from models.user import User
from models.onboarding_state import OnboardingState
from models.revoked_token import RevokedToken

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/signup', methods=['POST'])
@limiter.limit('3 per hour')
def signup():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({'message': 'A valid JSON object is required.'}), 400

    name = data.get('name', '')
    email = data.get('email', '')
    password = data.get('password', '')

    if not all(isinstance(value, str) for value in (name, email, password)):
        return jsonify({'message': 'Name, email, and password must be text.'}), 400

    name = name.strip()
    email = email.strip().lower()
    if not name or not email or not password:
        return jsonify({'message': 'All fields are required.'}), 400
    if len(name) > 120 or len(email) > 200 or email.count('@') != 1:
        return jsonify({'message': 'Enter a valid name and email address.'}), 400
    if len(password) < 12:
        return jsonify({'message': 'Password must be at least 12 characters.'}), 400
    if len(password.encode('utf-8')) > 72:
        return jsonify({'message': 'Password must be no more than 72 UTF-8 bytes.'}), 400
    if User.query.filter_by(email=email).first():
        return jsonify({'message': 'Email already registered.'}), 409

    user = User(name=name, email=email)
    user.set_password(password)
    db.session.add(user)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        if User.query.filter_by(email=email).first():
            return jsonify({'message': 'Email already registered.'}), 409
        raise
    return jsonify({'message': 'Account created successfully.', 'user_id': user.id}), 201


@auth_bp.route('/login', methods=['POST'])
@limiter.limit('5 per minute')
def login():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({'message': 'A valid JSON object is required.'}), 400

    email = data.get('email', '')
    password = data.get('password', '')

    if not isinstance(email, str) or not isinstance(password, str):
        return jsonify({'message': 'Email and password must be text.'}), 400
    email = email.strip().lower()
    if not email or not password:
        return jsonify({'message': 'Email and password are required.'}), 400
    if len(email) > 200 or len(password.encode('utf-8')) > 72:
        return jsonify({'message': 'Invalid email or password.'}), 401

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({'message': 'Invalid email or password.'}), 401

    RevokedToken.query.filter(RevokedToken.expires_at < datetime.utcnow()).delete(synchronize_session=False)
    db.session.commit()
    token = create_access_token(identity=str(user.id))
    response = jsonify({'id': user.id, 'name': user.name, 'email': user.email})
    set_access_cookies(response, token)
    return response, 200


@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def profile():
    user_id = int(get_jwt_identity())
    user    = User.query.get_or_404(user_id)
    onboarding = db.session.get(OnboardingState, user_id)
    data = user.to_dict()
    data['first_login'] = onboarding is None or onboarding.completed_at is None
    return jsonify(data), 200


@auth_bp.route('/onboarding/complete', methods=['POST'])
@jwt_required()
def complete_onboarding():
    user_id = int(get_jwt_identity())
    onboarding = db.session.get(OnboardingState, user_id)
    if onboarding is None:
        onboarding = OnboardingState(user_id=user_id)
        db.session.add(onboarding)
    onboarding.completed_at = datetime.utcnow()
    db.session.commit()
    return jsonify({'message': 'Welcome setup completed.'}), 200


@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    claims = get_jwt()
    db.session.add(RevokedToken(
        jti=claims['jti'],
        expires_at=datetime.fromtimestamp(claims['exp'], tz=timezone.utc).replace(tzinfo=None)
    ))
    db.session.commit()
    response = jsonify({'message': 'Logged out successfully.'})
    unset_jwt_cookies(response)
    return response, 200
