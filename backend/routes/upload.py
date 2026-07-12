import os
import sys
import uuid
import json

from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename

from extensions import db
from models.resume import Resume
from models.result import Result

upload_bp = Blueprint('upload', __name__)


def allowed_file(filename):
    exts = current_app.config['ALLOWED_EXTENSIONS']
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in exts


@upload_bp.route('/analyze', methods=['POST'])
@jwt_required()
def analyze():
    # Lazy imports to avoid circular/path issues at module load time
    from services.resume_parser       import ResumeParser
    from services.ats_score           import ATSScorer
    from services.skill_extractor     import SkillExtractor
    from services.jd_matcher          import JDMatcher
    from services.interview_generator import InterviewGenerator
    from services.ai_feedback         import AIFeedback

    user_id = int(get_jwt_identity())

    if 'resume' not in request.files:
        return jsonify({'message': 'No resume file provided.'}), 400

    file = request.files['resume']
    if not file.filename or not allowed_file(file.filename):
        return jsonify({'message': 'Only PDF and DOCX files are allowed.'}), 400

    safe_name   = secure_filename(file.filename)
    unique_name = f"{uuid.uuid4().hex}_{safe_name}"
    save_path   = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_name)
    file.save(save_path)

    job_description = request.form.get('job_description', '').strip()

    try:
        parser   = ResumeParser(save_path)
        raw_text = parser.extract_text()
        info     = parser.extract_info(raw_text)

        scorer    = ATSScorer()
        ats_score = scorer.calculate(raw_text, job_description)
        ats_breakdown = scorer.breakdown(raw_text, job_description)

        skill_extractor = SkillExtractor()
        resume_skills   = skill_extractor.extract(raw_text)

        job_match, matched_skills, missing_skills, recommendations = None, resume_skills, [], []
        if job_description:
            matcher         = JDMatcher()
            job_match       = matcher.similarity_score(raw_text, job_description)
            jd_skills       = skill_extractor.extract(job_description)
            matched_skills  = list(set(resume_skills) & set(jd_skills))
            missing_skills  = list(set(jd_skills) - set(resume_skills))
            recommendations = matcher.get_recommendations(missing_skills)

        questions = InterviewGenerator().generate(raw_text, job_description)
        feedback  = AIFeedback().generate(raw_text, job_description, ats_score)

        resume_obj = Resume(user_id=user_id, file_name=safe_name,
                            file_path=save_path, raw_text=raw_text)
        db.session.add(resume_obj)
        db.session.flush()

        result = Result(resume_id=resume_obj.id, user_id=user_id)
        result.ats_score       = round(ats_score, 2)
        result.job_match       = round(job_match, 2) if job_match is not None else None
        result.job_description = job_description
        # Store feedback as proper JSON string (not Python repr)
        result.ai_feedback     = json.dumps(feedback) if isinstance(feedback, dict) else str(feedback)
        result.set_matched_skills(matched_skills)
        result.set_missing_skills(missing_skills)
        result.set_recommendations(recommendations)
        result.set_interview_questions(questions)
        result.set_ats_breakdown(ats_breakdown)
        db.session.add(result)
        db.session.commit()

        return jsonify({
            'result_id':           result.id,
            'file_name':           safe_name,
            'resume_info':         info,
            'ats_score':           result.ats_score,
            'ats_breakdown':       ats_breakdown,
            'job_match':           result.job_match,
            'skills': {
                'matched':         matched_skills,
                'missing':         missing_skills,
                'recommendations': recommendations
            },
            'interview_questions': questions,
            'ai_feedback':         feedback
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Analysis failed: {str(e)}'}), 500


@upload_bp.route('/history', methods=['GET'])
@jwt_required()
def history():
    user_id = int(get_jwt_identity())
    results = (Result.query.filter_by(user_id=user_id)
               .order_by(Result.created_at.desc()).limit(20).all())
    return jsonify([r.to_dict() for r in results]), 200
