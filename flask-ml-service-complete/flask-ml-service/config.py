import os
from datetime import timedelta

class Config:
    """Base configuration"""
    
    # Flask
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
    
    # File Upload
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'storage', 'uploads')
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB max file size
    ALLOWED_EXTENSIONS = {'csv', 'xlsx'}
    
    # Model Storage
    MODEL_FOLDER = os.path.join(os.path.dirname(__file__), 'storage', 'models')
    RESULTS_FOLDER = os.path.join(os.path.dirname(__file__), 'storage', 'results')
    
    # Celery Configuration
    CELERY_BROKER_URL = os.getenv('CELERY_BROKER_URL', 'redis://localhost:6379/0')
    CELERY_RESULT_BACKEND = os.getenv('CELERY_RESULT_BACKEND', 'redis://localhost:6379/0')
    CELERY_TASK_SERIALIZER = 'json'
    CELERY_RESULT_SERIALIZER = 'json'
    CELERY_ACCEPT_CONTENT = ['json']
    CELERY_TIMEZONE = 'UTC'
    CELERY_TASK_TRACK_STARTED = True
    CELERY_TASK_TIME_LIMIT = 7200  # 2 hours
    CELERY_TASK_SOFT_TIME_LIMIT = 6900  # 1h 55min
    
    # Spring Boot Integration
    SPRING_BOOT_CALLBACK_URL = os.getenv('SPRING_BOOT_CALLBACK_URL', 'http://localhost:8080/api/ml/callback')
    SPRING_BOOT_API_KEY = os.getenv('SPRING_BOOT_API_KEY', 'dev-api-key')
    
    # GPU Configuration
    USE_GPU = os.getenv('USE_GPU', 'True').lower() == 'true'
    GPU_DEVICE = int(os.getenv('GPU_DEVICE', '0'))
    
    # Model Training Defaults
    DEFAULT_FORECAST_HORIZON = 17
    DEFAULT_VAL_STEPS = 8
    DEFAULT_INPUT_CHUNK_LENGTH = 24
    DEFAULT_N_EPOCHS = 40
    DEFAULT_BATCH_SIZE = 32
    
    # Optuna Configuration
    DEFAULT_N_TRIALS = 50
    OPTUNA_TIMEOUT = 3600  # 1 hour for optimization
    
    # Data Requirements
    MIN_DATA_POINTS = 50
    REQUIRED_COLUMNS = ['Date', 'Quantité_vendue']
    
    # CSV Parsing
    SUPPORTED_DATE_FORMATS = [
        '%Y-%m-%d',
        '%d/%m/%Y',
        '%m/%d/%Y',
        '%Y/%m/%d',
        '%d-%m-%Y',
        '%Y%m%d'
    ]
    SUPPORTED_DELIMITERS = [',', ';', '\t', '|']
    SUPPORTED_ENCODINGS = ['utf-8', 'ISO-8859-1', 'latin1']
    
    @staticmethod
    def init_app(app):
        """Initialize application with config"""
        # Create necessary directories
        os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
        os.makedirs(Config.MODEL_FOLDER, exist_ok=True)
        os.makedirs(Config.RESULTS_FOLDER, exist_ok=True)


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False
    # In production, these should be set via environment variables
    SECRET_KEY = os.getenv('SECRET_KEY')
    SPRING_BOOT_CALLBACK_URL = os.getenv('SPRING_BOOT_CALLBACK_URL')
    SPRING_BOOT_API_KEY = os.getenv('SPRING_BOOT_API_KEY')


class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    DEBUG = True
    CELERY_TASK_ALWAYS_EAGER = True  # Execute tasks synchronously in tests


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
