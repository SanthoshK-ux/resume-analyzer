from datetime import datetime
from extensions import db
import bcrypt


class User(db.Model):
    __tablename__ = 'users'

    id             = db.Column(db.Integer, primary_key=True)
    name           = db.Column(db.String(120), nullable=False)
    email          = db.Column(db.String(200), unique=True, nullable=False)
    password       = db.Column(db.String(255), nullable=False)
    is_verified    = db.Column(db.Boolean, default=False, nullable=False)
    otp_code       = db.Column(db.String(6), nullable=True)
    otp_expires_at = db.Column(db.DateTime, nullable=True)
    created_at     = db.Column(db.DateTime, default=datetime.utcnow)

    resumes = db.relationship('Resume', backref='owner', lazy=True)

    def set_password(self, plain_password: str):
        self.password = bcrypt.hashpw(
            plain_password.encode('utf-8'), bcrypt.gensalt()
        ).decode('utf-8')

    def check_password(self, plain_password: str) -> bool:
        return bcrypt.checkpw(
            plain_password.encode('utf-8'),
            self.password.encode('utf-8')
        )

    def to_dict(self):
        return {
            'id':          self.id,
            'name':        self.name,
            'email':       self.email,
            'is_verified': self.is_verified,
            'created_at':  self.created_at.isoformat()
        }
