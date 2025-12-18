import os
import time
from typing import Dict, Any, Callable
from services.data_service import DataService
from services.preprocessing_service import PreprocessingService
from services.optimization_service import OptimizationService
from models.model_factory import ModelFactory
from utils.validation import walk_forward_validation, calculate_errors, denormalize_predictions
from utils.logger import setup_logger
from config import Config

logger = setup_logger(__name__)


class TrainingService:
    """Orchestrates the complete training pipeline"""

    def __init__(self):
        self.data_service = DataService()
        self.preprocessing_service = PreprocessingService()
        self.optimization_service = OptimizationService()

    def execute_training_pipeline(self,
                                   job_id: str,
                                   file_path: str,
                                   config: Dict[str, Any],
                                   progress_callback: Callable[[str, int, str], None]) -> Dict[str, Any]:
        """
        Execute complete training pipeline

        Args:
            job_id: Unique job identifier
            file_path: Path to CSV file
            config: Training configuration
            progress_callback: Callback function (job_id, progress, message)

        Returns:
            Results dictionary with predictions and metrics
        """
        start_time = time.time()

        try:
            # PHASE 1: Load Data (0-10%)
            progress_callback(job_id, 5, "Loading data...")
            df, metadata = self.data_service.load_and_validate(
                file_path=file_path,
                date_column=config.get('date_column', 'Date'),
                target_column=config.get('target_column', 'Quantité_vendue')
            )
            progress_callback(job_id, 10, f"Data loaded: {metadata['rows']} rows")

            # PHASE 2: Preprocess (10-20%)
            progress_callback(job_id, 12, "Preprocessing data...")
            df_normalized, series_mean, series_std = self.preprocessing_service.preprocess_and_normalize(
                df,
                target_column=config.get('target_column', 'Quantité_vendue')
            )

            progress_callback(job_id, 17, "Converting to time series...")
            history = self.preprocessing_service.convert_to_timeseries(
                df_normalized,
                value_col=config.get('target_column', 'Quantité_vendue'),
                freq=metadata['frequency']
            )
            progress_callback(job_id, 20, "Preprocessing complete")

            # PHASE 3: Hyperparameter Optimization (20-80%)
            model_type = config.get('model_type', 'tsmixer')

            if config.get('optimize_hyperparameters', False):
                progress_callback(job_id, 22, "Starting hyperparameter optimization...")

                def optuna_progress(trial_num, total_trials):
                    progress = 20 + int((trial_num / total_trials) * 60)
                    progress_callback(job_id, progress, f"Optimization trial {trial_num}/{total_trials}")

                best_params = self.optimization_service.optimize(
                    model_type=model_type,
                    history=history,
                    series_mean=series_mean,
                    series_std=series_std,
                    forecast_horizon=config.get('forecast_horizon', Config.DEFAULT_FORECAST_HORIZON),
                    val_steps=config.get('val_steps', Config.DEFAULT_VAL_STEPS),
                    n_trials=config.get('n_trials', Config.DEFAULT_N_TRIALS),
                    optimization_mode=config.get('optimization_mode', 'complete'),
                    progress_callback=optuna_progress
                )
                progress_callback(job_id, 80, "Optimization complete")
            else:
                best_params = ModelFactory.get_default_config(model_type)
                best_params['forecast_horizon'] = config.get('forecast_horizon', Config.DEFAULT_FORECAST_HORIZON)
                progress_callback(job_id, 80, "Using default parameters")

            # PHASE 4: Final Training with Walk-Forward Validation (80-90%)
            progress_callback(job_id, 82, "Training final model...")
            model = ModelFactory.create(model_type, best_params)

            trained_model, validation_df, all_predictions = walk_forward_validation(
                model=model,
                history=history,
                val_steps=config.get('val_steps', Config.DEFAULT_VAL_STEPS),
                forecast_horizon=config.get('forecast_horizon', Config.DEFAULT_FORECAST_HORIZON)
            )
            progress_callback(job_id, 90, "Training complete")

            # PHASE 5: Calculate Metrics (90-95%)
            progress_callback(job_id, 92, "Calculating metrics...")
            rmse, mape = calculate_errors(validation_df, series_mean, series_std)

            # Denormalize predictions
            future_predictions = denormalize_predictions(
                all_predictions[len(validation_df):],
                series_mean,
                series_std
            )

            # Denormalize validation results for display
            validation_df_denorm = validation_df.copy()
            validation_df_denorm['actual'] = (validation_df_denorm['actual'] * series_std) + series_mean
            validation_df_denorm['preds'] = (validation_df_denorm['preds'] * series_std) + series_mean
            validation_df_denorm['date'] = validation_df_denorm['date'].dt.strftime('%Y-%m-%d')  # Convert Timestamp to string

            # PHASE 6: Save Model (95-100%)
            progress_callback(job_id, 97, "Saving model...")
            model_path = os.path.join(Config.MODEL_FOLDER, job_id, "model.pt")
            os.makedirs(os.path.dirname(model_path), exist_ok=True)
            trained_model.save_model(model_path)

            execution_time = time.time() - start_time
            progress_callback(job_id, 100, "Training pipeline complete")

            # Prepare results
            results = {
                'model_type': model_type,
                'best_hyperparameters': best_params,
                'validation_results': validation_df_denorm.to_dict('records'),  # Use denormalized version
                'future_predictions': future_predictions,
                'metrics': {
                    'rmse': float(rmse),
                    'mape': float(mape)
                },
                'normalization_params': {
                    'mean': float(series_mean),
                    'std': float(series_std)
                },
                'execution_time_seconds': int(execution_time),
                'model_path': model_path,
                'data_metadata': metadata
            }

            logger.info(f"Training completed - RMSE: {rmse:.2f}, MAPE: {mape:.2f}%")
            return results

        except Exception as e:
            logger.error(f"Training pipeline failed: {e}")
            raise