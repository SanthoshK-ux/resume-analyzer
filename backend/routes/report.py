import os
from flask import Blueprint, request, jsonify, send_file, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.result import Result

report_bp = Blueprint('report', __name__)


@report_bp.route('/download', methods=['POST'])
@jwt_required()
def download_report():
    from utils.helper import generate_pdf_report
    user_id   = int(get_jwt_identity())
    data      = request.get_json()
    result_id = data.get('result_id')

    if not result_id:
        return jsonify({'message': 'result_id is required.'}), 400

    result = Result.query.filter_by(id=result_id, user_id=user_id).first_or_404()

    if not result.report_path or not os.path.exists(result.report_path):
        report_path        = generate_pdf_report(result, current_app.config['REPORTS_FOLDER'])
        result.report_path = report_path
        db.session.commit()

    return send_file(result.report_path, as_attachment=True,
                     download_name='resume_analysis_report.pdf',
                     mimetype='application/pdf')


@report_bp.route('/preview/<int:result_id>', methods=['GET'])
@jwt_required()
def preview_report(result_id):
    user_id = int(get_jwt_identity())
    result  = Result.query.filter_by(id=result_id, user_id=user_id).first_or_404()
    return jsonify(result.to_dict()), 200
