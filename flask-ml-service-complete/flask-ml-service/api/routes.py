from flask import Blueprint, request, jsonify, current_app
from tasks.training_tasks import train_model_async
from models.model_factory import ModelFactory
from utils.file_utils import allowed_file, save_file
from utils.logger import setup_logger
from config import Config
import uuid

logger = setup_logger(__name__)

api_bp = Blueprint('api', __name__, url_prefix='/api/ml')


@api_bp.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'flask-ml-microservice',
        'version': '1.0.0'
    }), 200


@api_bp.route('/models/available', methods=['GET'])
def available_models():
    """Get list of available models"""
    models = ModelFactory.get_available_models()
    return jsonify({
        'models': models,
        'count': len(models)
    }), 200


@api_bp.route('/models/<model_type>/config', methods=['GET'])
def model_config(model_type):
    """Get default configuration for a model"""
    try:
        config = ModelFactory.get_default_config(model_type)
        return jsonify({
            'model_type': model_type,
            'default_config': config
        }), 200
    except ValueError as e:
        return jsonify({'error': str(e)}), 400


@api_bp.route('/train', methods=['POST'])
def train():
    """
    Start model training job

    Expected JSON body:
    {
        "job_id": "unique-job-id",
        "file_path": "/path/to/data.csv",
        "model_type": "tsmixer|tcn|lstm",
        "config": {
            "target_column": "Quantité_vendue",
            "date_column": "Date",
            "forecast_horizon": 17,
            "val_steps": 8,
            "optimize_hyperparameters": false,
            "n_trials": 50
        },
        "callback_url": "http://springboot:8080/api/ml/callback"
    }
    """
    try:
        data = request.get_json()

        # Validate required fields
        required_fields = ['job_id', 'file_path', 'model_type', 'config']
        missing = [f for f in required_fields if f not in data]
        if missing:
            return jsonify({
                'error': f'Missing required fields: {", ".join(missing)}'
            }), 400

        job_id = data['job_id']
        file_path = data['file_path']
        model_type = data['model_type']
        config = data['config']

        # Validate model type
        if model_type.lower() not in ModelFactory.get_available_models():
            return jsonify({
                'error': f'Invalid model type: {model_type}'
            }), 400

        # Add model_type to config
        config['model_type'] = model_type  # ← ADD THIS LINE

        # Queue Celery task
        task = train_model_async.delay(
            job_id=job_id,
            file_path=file_path,
            config=config
        )

        logger.info(f"Queued training job {job_id} with task {task.id}")

        return jsonify({
            'task_id': task.id,
            'job_id': job_id,
            'status': 'QUEUED',
            'message': 'Training job queued successfully'
        }), 202

    except Exception as e:
        logger.error(f"Failed to queue training job: {e}")
        return jsonify({'error': str(e)}), 500


@api_bp.route('/tasks/<task_id>/status', methods=['GET'])
def task_status(task_id):
    """Get status of a Celery task"""
    task = train_model_async.AsyncResult(task_id)

    response = {
        'task_id': task_id,
        'status': task.state,
    }

    if task.state == 'PROGRESS':
        response['progress'] = task.info.get('progress', 0)
        response['message'] = task.info.get('message', '')
    elif task.state == 'SUCCESS':
        response['result'] = task.result
    elif task.state == 'FAILURE':
        response['error'] = str(task.info)

    return jsonify(response), 200


@api_bp.route('/upload', methods=['POST'])
def upload_file():
    """
    Upload CSV file for processing

    Returns job_id and file_path
    """
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400

        file = request.files['file']

        if file.filename == '':
            return jsonify({'error': 'Empty filename'}), 400

        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Allowed: csv, xlsx'}), 400

        # Generate job ID
        job_id = str(uuid.uuid4())

        # Save file
        file_path = save_file(file, job_id)

        logger.info(f"File uploaded for job {job_id}: {file_path}")

        return jsonify({
            'job_id': job_id,
            'file_path': file_path,
            'filename': file.filename
        }), 200

    except Exception as e:
        logger.error(f"File upload failed: {e}")
        return jsonify({'error': str(e)}), 500


@api_bp.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404


@api_bp.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

