from celery import Task
from celery_worker import celery
from services.training_service import TrainingService
from utils.callbacks import send_progress, send_completion, send_failure
from utils.logger import setup_logger

logger = setup_logger(__name__)


class CallbackTask(Task):
    """Custom task class with failure handling"""

    def on_failure(self, exc, task_id, args, kwargs, einfo):
        """Handle task failure"""
        job_id = kwargs.get('job_id', 'unknown')
        error_msg = str(exc)
        logger.error(f"Task failed for job {job_id}: {error_msg}")
        send_failure(job_id, error_msg)


@celery.task(bind=True, base=CallbackTask, name='tasks.train_model_async')
def train_model_async(self, job_id: str, file_path: str, config: dict):
    """
    Asynchronous model training task

    Args:
        job_id: Unique job identifier
        file_path: Path to data file
        config: Training configuration

    Returns:
        Training results dictionary
    """
    try:
        logger.info(f"Starting async training for job {job_id}")
        logger.info(f"Config received - optimize: {config.get('optimize_hyperparameters')}, n_trials: {config.get('n_trials')}")

        training_service = TrainingService()

        def progress_callback(job_id, progress, message):
            """Callback for progress updates"""
            send_progress(job_id, progress, message)
            self.update_state(
                state='PROGRESS',
                meta={'progress': progress, 'message': message}
            )

        # Execute training pipeline
        results = training_service.execute_training_pipeline(
            job_id=job_id,
            file_path=file_path,
            config=config,
            progress_callback=progress_callback
        )

        # Send completion callback to Spring Boot
        send_completion(job_id, results)

        logger.info(f"Training completed successfully for job {job_id}")
        return results

    except Exception as e:
        logger.error(f"Training failed for job {job_id}: {e}")
        send_failure(job_id, str(e))
        raise


@celery.task(name='tasks.predict_with_model')
def predict_with_model(job_id: str, model_path: str, file_path: str, config: dict):
    """
    Quick prediction using existing model

    Args:
        job_id: Job identifier
        model_path: Path to saved model
        file_path: Path to data file
        config: Prediction configuration

    Returns:
        Prediction results
    """
    try:
        logger.info(f"Starting prediction for job {job_id}")

        # Implementation for loading model and making predictions
        # This is a simplified version - full implementation would load the model

        send_progress(job_id, 100, "Prediction complete")
        return {'predictions': [], 'message': 'Not yet implemented'}

    except Exception as e:
        logger.error(f"Prediction failed: {e}")
        send_failure(job_id, str(e))
        raise

