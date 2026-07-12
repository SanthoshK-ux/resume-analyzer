from datetime import datetime
from extensions import db


class Resume(db.Model):
    __tablename__ = 'resumes'

    id          = db.Column(db.Integer, primary_key=True)
    user_id     = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    file_name   = db.Column(db.String(255), nullable=False)
    file_path   = db.Column(db.String(500), nullable=False)
    raw_text    = db.Column(db.Text)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)

    results     = db.relationship('Result', backref='resume', lazy=True)

    def to_dict(self):
        return {
            'id':          self.id,
            'user_id':     self.user_id,
            'file_name':   self.file_name,
            'uploaded_at': self.uploaded_at.isoformat()
        }
