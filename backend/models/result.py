from datetime import datetime
import json
from extensions import db


class Result(db.Model):
    __tablename__ = 'results'

    id                  = db.Column(db.Integer, primary_key=True)
    resume_id           = db.Column(db.Integer, db.ForeignKey('resumes.id'), nullable=False)
    user_id             = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    ats_score           = db.Column(db.Float, default=0.0)
    job_match           = db.Column(db.Float, nullable=True)
    job_description     = db.Column(db.Text, nullable=True)
    matched_skills      = db.Column(db.Text, default='[]')
    missing_skills      = db.Column(db.Text, default='[]')
    recommendations     = db.Column(db.Text, default='[]')
    interview_questions = db.Column(db.Text, default='[]')
    ats_breakdown       = db.Column(db.Text, default='{}')   # per-category ATS sub-scores
    ai_feedback         = db.Column(db.Text, nullable=True)
    report_path         = db.Column(db.String(500), nullable=True)
    created_at          = db.Column(db.DateTime, default=datetime.utcnow)

    def get_matched_skills(self):      return json.loads(self.matched_skills or '[]')
    def get_missing_skills(self):      return json.loads(self.missing_skills or '[]')
    def get_recommendations(self):     return json.loads(self.recommendations or '[]')
    def get_interview_questions(self): return json.loads(self.interview_questions or '[]')
    def get_ats_breakdown(self):       return json.loads(self.ats_breakdown or '{}')

    def set_matched_skills(self, lst):      self.matched_skills = json.dumps(lst)
    def set_missing_skills(self, lst):      self.missing_skills = json.dumps(lst)
    def set_recommendations(self, lst):     self.recommendations = json.dumps(lst)
    def set_interview_questions(self, lst): self.interview_questions = json.dumps(lst)
    def set_ats_breakdown(self, d):         self.ats_breakdown = json.dumps(d)

    def get_ai_feedback(self):
        """Return ai_feedback as Python object (dict or str)."""
        if not self.ai_feedback:
            return None
        try:
            return json.loads(self.ai_feedback)
        except (json.JSONDecodeError, TypeError):
            return self.ai_feedback  # legacy plain string

    def to_dict(self):
        return {
            'result_id':           self.id,
            'ats_score':           self.ats_score,
            'ats_breakdown':       self.get_ats_breakdown(),
            'job_match':           self.job_match,
            'skills': {
                'matched':         self.get_matched_skills(),
                'missing':         self.get_missing_skills(),
                'recommendations': self.get_recommendations()
            },
            'interview_questions': self.get_interview_questions(),
            'ai_feedback':         self.get_ai_feedback(),
            'created_at':          self.created_at.isoformat()
        }
