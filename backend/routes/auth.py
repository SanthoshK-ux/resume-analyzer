"""
auth.py — Authentication routes with OTP email verification
"""
import random
import string
from datetime import datetime, timedelta

from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity

from extensions import db
from models.user import User
from services.email_service import send_otp_email

auth_bp = Blueprint('auth', __name__)


def _generate_otp() -> str:
    """Generate a secure 6-digit numeric OTP."""
    return ''.join(random.choices(string.digits, k=6))


# ── SIGNUP ────────────────────────────────────────────────────────────────────
@auth_bp.route('/signup', methods=['POST'])
def signup():
    data     = request.get_json()
    name     = (data.get('name', '') or '').strip()
    email    = (data.get('email', '') or '').strip().lower()
    password = data.get('password', '')

    if not name or not email or not password:
        return jsonify({'message': 'All fields are required.'}), 400
    if len(password) < 6:
        return jsonify({'message': 'Password must be at least 6 characters.'}), 400

    existing = User.query.filter_by(email=email).first()

    if existing and existing.is_verified:
        return jsonify({'message': 'Email already registered.'}), 409

    otp     = _generate_otp()
    expires = datetime.utcnow() + timedelta(minutes=10)

    if existing and not existing.is_verified:
        # Resend OTP — update existing unverified account
        existing.name           = name
        existing.otp_code       = otp
        existing.otp_expires_at = expires
        existing.set_password(password)
        db.session.commit()
        user = existing
    else:
        # Brand new account
        user = User(name=name, email=email)
        user.set_password(password)
        user.is_verified    = False
        user.otp_code       = otp
        user.otp_expires_at = expires
        db.session.add(user)
        db.session.commit()

    # Send OTP email
    sent = send_otp_email(email, name, otp)
    if not sent:
        return jsonify({'message': 'Failed to send verification email. Try again.'}), 500

    return jsonify({
        'message': f'OTP sent to {email}. Please verify your account.',
        'email':   email
    }), 201


# ── VERIFY OTP ────────────────────────────────────────────────────────────────
@auth_bp.route('/verify-otp', methods=['POST'])
def verify_otp():
    data  = request.get_json()
    email = (data.get('email', '') or '').strip().lower()
    otp   = (data.get('otp', '') or '').strip()

    if not email or not otp:
        return jsonify({'message': 'Email and OTP are required.'}), 400

    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({'message': 'Account not found.'}), 404

    if user.is_verified:
        return jsonify({'message': 'Account already verified. Please login.'}), 200

    # Check OTP expiry
    if not user.otp_expires_at or datetime.utcnow() > user.otp_expires_at:
        return jsonify({'message': 'OTP has expired. Please sign up again to get a new OTP.'}), 400

    # Check OTP value
    if user.otp_code != otp:
        return jsonify({'message': 'Incorrect OTP. Please check your email.'}), 400

    # Mark verified — clear OTP
    user.is_verified    = True
    user.otp_code       = None
    user.otp_expires_at = None
    db.session.commit()

    # Auto-login after verification
    token = create_access_token(identity=str(user.id))
    return jsonify({
        'message': 'Email verified successfully! Welcome to ResumeAI.',
        'token':   token,
        'name':    user.name,
        'email':   user.email
    }), 200


# ── RESEND OTP ────────────────────────────────────────────────────────────────
@auth_bp.route('/resend-otp', methods=['POST'])
def resend_otp():
    data  = request.get_json()
    email = (data.get('email', '') or '').strip().lower()

    if not email:
        return jsonify({'message': 'Email is required.'}), 400

    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({'message': 'Account not found.'}), 404
    if user.is_verified:
        return jsonify({'message': 'Account already verified.'}), 200

    otp     = _generate_otp()
    expires = datetime.utcnow() + timedelta(minutes=10)

    user.otp_code       = otp
    user.otp_expires_at = expires
    db.session.commit()

    sent = send_otp_email(email, user.name, otp)
    if not sent:
        return jsonify({'message': 'Failed to send email. Try again.'}), 500

    return jsonify({'message': f'New OTP sent to {email}.'}), 200


# ── LOGIN ─────────────────────────────────────────────────────────────────────
@auth_bp.route('/login', methods=['POST'])
def login():
    data     = request.get_json()
    email    = (data.get('email', '') or '').strip().lower()
    password = data.get('password', '')

    if not email or not password:
        return jsonify({'message': 'Email and password are required.'}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({'message': 'Invalid email or password.'}), 401

    # Block unverified accounts
    if not user.is_verified:
        # Resend a fresh OTP
        otp     = _generate_otp()
        expires = datetime.utcnow() + timedelta(minutes=10)
        user.otp_code       = otp
        user.otp_expires_at = expires
        db.session.commit()
        send_otp_email(email, user.name, otp)
        return jsonify({
            'message':      'Email not verified. A new OTP has been sent to your email.',
            'requires_otp': True,
            'email':        email
        }), 403

    token = create_access_token(identity=str(user.id))
    return jsonify({'token': token, 'name': user.name, 'email': user.email}), 200


# ── PROFILE ───────────────────────────────────────────────────────────────────
@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def profile():
    user_id = int(get_jwt_identity())
    user    = User.query.get_or_404(user_id)
    return jsonify(user.to_dict()), 200
