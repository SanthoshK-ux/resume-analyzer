from datetime import datetime
from extensions import db


class OnboardingState(db.Model):
    __tablename__ = 'user_onboarding'

    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), primary_key=True)
    completed_at = db.Column(db.DateTime, nullable=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
