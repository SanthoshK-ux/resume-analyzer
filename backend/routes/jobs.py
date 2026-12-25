from datetime import date
from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from extensions import db, limiter
from models.job_application import JobApplication
from models.result import Result

jobs_bp = Blueprint('jobs', __name__)
VALID_STATUSES = {'planned', 'applied', 'interview', 'offer', 'rejected'}
TEXT_LIMITS = {'role_title': 120, 'company': 120, 'location': 120, 'notes': 2000}


def _read_application(data, application=None):
    if not isinstance(data, dict):
        return None, 'A valid JSON object is required.'

    values = {}
    for field, max_length in TEXT_LIMITS.items():
        if application is not None and field not in data:
            continue
        value = data.get(field, '')
        if not isinstance(value, str):
            return None, f'{field.replace("_", " ").capitalize()} must be text.'
        value = value.strip()
        if field in ('role_title', 'company') and not value:
            return None, f'{field.replace("_", " ").capitalize()} is required.'
        if len(value) > max_length:
            return None, f'{field.replace("_", " ").capitalize()} must be {max_length} characters or fewer.'
        values[field] = value

    if application is None or 'status' in data:
        status = data.get('status', 'planned')
        if not isinstance(status, str) or status not in VALID_STATUSES:
            return None, 'Choose a valid application status.'
        values['status'] = status

    if application is None or 'applied_date' in data:
        raw_date = data.get('applied_date') or None
        if raw_date is not None and not isinstance(raw_date, str):
            return None, 'Applied date must be an ISO date.'
        try:
            values['applied_date'] = date.fromisoformat(raw_date) if raw_date else None
        except ValueError:
            return None, 'Applied date must use YYYY-MM-DD format.'

    return values, None


@jobs_bp.route('/recommendations', methods=['GET'])
@jwt_required()
@limiter.limit('10 per minute')
def recommend_jobs():
    result_id = request.args.get('result_id', type=int)
    location = request.args.get('location', 'India, Chennai').strip()
    if not result_id or result_id < 1:
        return jsonify({'message': 'A valid resume analysis result_id is required.'}), 400
    if not location or len(location) > 120:
        return jsonify({'message': 'Location must be between 1 and 120 characters.'}), 400

    result = Result.query.filter_by(
        id=result_id,
        user_id=int(get_jwt_identity()),
    ).first()
    if result is None:
        return jsonify({'message': 'Analysis result not found.'}), 404

    from services.remote_jobs import RemoteJobFeedError, find_remote_jobs

    try:
        jobs = find_remote_jobs(result.get_matched_skills(), location)
    except RemoteJobFeedError:
        return jsonify({'message': 'Live remote jobs are temporarily unavailable. Please try again later.'}), 502

    return jsonify({
        'source': 'Remote OK',
        'source_url': 'https://remoteok.com/',
        'location': location,
        'jobs': jobs,
    }), 200


@jobs_bp.route('', methods=['GET'])
@jwt_required()
@limiter.limit('60 per minute')
def list_applications():
    user_id = int(get_jwt_identity())
    applications = (JobApplication.query.filter_by(user_id=user_id)
                    .order_by(JobApplication.updated_at.desc()).all())
    return jsonify([application.to_dict() for application in applications]), 200


@jobs_bp.route('', methods=['POST'])
@jwt_required()
@limiter.limit('30 per minute')
def create_application():
    values, error = _read_application(request.get_json(silent=True))
    if error:
        return jsonify({'message': error}), 400
    application = JobApplication(user_id=int(get_jwt_identity()), **values)
    db.session.add(application)
    db.session.commit()
    return jsonify(application.to_dict()), 201


@jobs_bp.route('/<int:application_id>', methods=['PATCH'])
@jwt_required()
@limiter.limit('30 per minute')
def update_application(application_id):
    user_id = int(get_jwt_identity())
    application = JobApplication.query.filter_by(id=application_id, user_id=user_id).first_or_404()
    values, error = _read_application(request.get_json(silent=True), application)
    if error:
        return jsonify({'message': error}), 400
    for field, value in values.items():
        setattr(application, field, value)
    db.session.commit()
    return jsonify(application.to_dict()), 200


@jobs_bp.route('/<int:application_id>', methods=['DELETE'])
@jwt_required()
@limiter.limit('30 per minute')
def delete_application(application_id):
    user_id = int(get_jwt_identity())
    application = JobApplication.query.filter_by(id=application_id, user_id=user_id).first_or_404()
    db.session.delete(application)
    db.session.commit()
    return jsonify({'message': 'Application deleted.'}), 200
