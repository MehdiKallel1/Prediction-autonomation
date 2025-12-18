from celery import Celery
from config import Config

# Initialize Celery
celery = Celery('flask_ml_service')
celery.config_from_object(Config)

# Import tasks (ensures they're registered)
from tasks import training_tasks

if __name__ == '__main__':
    celery.start()

