from flask import Flask
from flask_cors import CORS
from config import config
from api.routes import api_bp
from utils.logger import setup_logger
import os

logger = setup_logger(__name__)


def create_app(config_name=None):
    """
    Application factory

    Args:
        config_name: Configuration name (development, production, testing)

    Returns:
        Flask application instance
    """
    # Determine config
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')

    # Create Flask app
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Initialize configuration
    config[config_name].init_app(app)

    # Enable CORS
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # Register blueprints
    app.register_blueprint(api_bp)

    # Root endpoint
    @app.route('/')
    def index():
        return {
            'service': 'Flask ML Microservice',
            'version': '1.0.0',
            'status': 'running',
            'endpoints': {
                'health': '/api/ml/health',
                'models': '/api/ml/models/available',
                'train': '/api/ml/train',
                'upload': '/api/ml/upload'
            }
        }

    # Global error handlers
    @app.errorhandler(404)
    def not_found(error):
        return {'error': 'Resource not found'}, 404

    @app.errorhandler(500)
    def internal_error(error):
        logger.error(f"Internal error: {error}")
        return {'error': 'Internal server error'}, 500

    logger.info(f"Flask app created with config: {config_name}")

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )

