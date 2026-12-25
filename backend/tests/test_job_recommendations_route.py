import unittest
from unittest.mock import patch

from flask import Flask
from flask_jwt_extended import JWTManager, create_access_token

from extensions import db, limiter
from models.job_application import JobApplication
from models.result import Result
from models.resume import Resume
from models.user import User
from routes.jobs import jobs_bp


class JobRecommendationsRouteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = Flask(__name__)
        cls.app.config.update(
            TESTING=True,
            SQLALCHEMY_DATABASE_URI='sqlite://',
            SQLALCHEMY_TRACK_MODIFICATIONS=False,
            JWT_SECRET_KEY='test-only-secret-with-at-least-32-bytes',
            JWT_TOKEN_LOCATION=['headers'],
            RATELIMIT_STORAGE_URI='memory://',
        )
        db.init_app(cls.app)
        JWTManager(cls.app)
        limiter.init_app(cls.app)
        cls.app.register_blueprint(jobs_bp, url_prefix='/api/jobs')
        cls.client = cls.app.test_client()

    def setUp(self):
        with self.app.app_context():
            db.drop_all()
            db.create_all()
            self.user = User(name='Test User', email='test@example.com', password='test-hash')
            self.other_user = User(name='Other User', email='other@example.com', password='test-hash')
            db.session.add_all([self.user, self.other_user])
            db.session.flush()
            resume = Resume(
                user_id=self.user.id,
                file_name='resume.pdf',
                file_path='resume.pdf',
                raw_text='Python developer',
            )
            db.session.add(resume)
            db.session.flush()
            self.result = Result(resume_id=resume.id, user_id=self.user.id)
            self.result.set_matched_skills(['Python'])
            db.session.add(self.result)
            db.session.commit()
            self.result_id = self.result.id
            self.user_id = self.user.id
            self.other_user_id = self.other_user.id

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()
            db.engine.dispose()

    def test_authenticated_owner_gets_resume_matched_listings(self):
        with self.app.app_context():
            token = create_access_token(identity=str(self.user_id))
        with patch(
            'services.remote_jobs.find_remote_jobs',
            return_value=[{'id': '123', 'company': 'Example'}],
        ) as find_jobs:
            response = self.client.get(
                f'/api/jobs/recommendations?result_id={self.result_id}&location=India%2C%20Chennai',
                headers={'Authorization': f'Bearer {token}'},
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()['jobs'][0]['company'], 'Example')
        find_jobs.assert_called_once_with(['Python'], 'India, Chennai')

    def test_does_not_expose_another_users_analysis(self):
        with self.app.app_context():
            token = create_access_token(identity=str(self.other_user_id))
        with patch('services.remote_jobs.find_remote_jobs') as find_jobs:
            response = self.client.get(
                f'/api/jobs/recommendations?result_id={self.result_id}',
                headers={'Authorization': f'Bearer {token}'},
            )

        self.assertEqual(response.status_code, 404)
        find_jobs.assert_not_called()


if __name__ == '__main__':
    unittest.main()
