from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.result import Result
from models.resume import Resume

analyzer_bp = Blueprint('analyzer', __name__)


def _result_with_resume(result):
    """Extend result.to_dict() with file_name and resume_info."""
    data = result.to_dict()
    resume = Resume.query.get(result.resume_id)
    if resume:
        data['file_name'] = resume.file_name
        # Re-extract basic info from stored raw text
        if resume.raw_text:
            try:
                from services.resume_parser import ResumeParser
                info = ResumeParser(resume.file_path).extract_info(resume.raw_text)
                data['resume_info'] = info
            except Exception:
                data['resume_info'] = {}
        else:
            data['resume_info'] = {}
    return data


@analyzer_bp.route('/result/<int:result_id>', methods=['GET'])
@jwt_required()
def get_result(result_id):
    user_id = int(get_jwt_identity())
    result  = Result.query.filter_by(id=result_id, user_id=user_id).first_or_404()
    return jsonify(_result_with_resume(result)), 200


@analyzer_bp.route('/results', methods=['GET'])
@jwt_required()
def list_results():
    user_id = int(get_jwt_identity())
    results = (Result.query.filter_by(user_id=user_id)
               .order_by(Result.created_at.desc()).all())
    # For list view, skip heavy re-parsing; just include file_name
    out = []
    for r in results:
        d = r.to_dict()
        resume = Resume.query.get(r.resume_id)
        if resume:
            d['file_name'] = resume.file_name
        out.append(d)
    return jsonify(out), 200
