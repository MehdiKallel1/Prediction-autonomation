import optuna
from itertools import product
from typing import Dict, Any, Callable, Optional
from darts import TimeSeries
from models.model_factory import ModelFactory
from utils.validation import walk_forward_validation, calculate_errors
from utils.logger import setup_logger
from config import Config

logger = setup_logger(__name__)


class OptimizationService:
    """Hyperparameter optimization using Optuna (Fast) or GridSearch (Complete)"""

    def optimize(self,
                 model_type: str,
                 history: TimeSeries,
                 series_mean: float,
                 series_std: float,
                 forecast_horizon: int,
                 val_steps: int,
                 n_trials: int = 50,
                 optimization_mode: str = 'complete',
                 progress_callback: Optional[Callable[[int, int], None]] = None) -> Dict[str, Any]:
        """
        Optimize hyperparameters using Fast (Optuna) or Complete (GridSearch) mode
        """
        # Route to appropriate optimization method
        if optimization_mode == 'fast':
            logger.info(f"🚀 FAST OPTIMIZATION MODE for {model_type.upper()}")
            logger.info(f"Random sampling: {n_trials} trials")
            return self._optimize_fast(model_type, history, series_mean, series_std,
                                      forecast_horizon, val_steps, n_trials, progress_callback)
        else:
            logger.info(f"🎯 COMPLETE OPTIMIZATION MODE for {model_type.upper()}")
            logger.info(f"Exhaustive GridSearch: Testing ALL combinations")
            return self._optimize_complete(model_type, history, series_mean, series_std,
                                          forecast_horizon, val_steps, progress_callback)

    def _optimize_fast(self,
                      model_type: str,
                      history: TimeSeries,
                      series_mean: float,
                      series_std: float,
                      forecast_horizon: int,
                      val_steps: int,
                      n_trials: int,
                      progress_callback: Optional[Callable[[int, int], None]] = None) -> Dict[str, Any]:
        """Fast optimization using Optuna random sampling"""
        
        model = ModelFactory.create(model_type, {})
        hp_space = model.get_hyperparameter_space()

        def objective(trial: optuna.Trial) -> float:
            config = {}
            for param_name, param_values in hp_space.items():
                if param_name != 'forecast_horizon':
                    config[param_name] = trial.suggest_categorical(param_name, param_values)

            config['forecast_horizon'] = forecast_horizon

            try:
                model = ModelFactory.create(model_type, config)
                trained_model, val_df, _ = walk_forward_validation(
                    model=model,
                    history=history,
                    val_steps=val_steps,
                    forecast_horizon=forecast_horizon
                )

                _, mape = calculate_errors(val_df, series_mean, series_std)
                logger.debug(f"Trial {trial.number}: MAPE = {mape:.2f}%")
                return mape

            except Exception as e:
                logger.warning(f"Trial {trial.number} failed: {e}")
                return float('inf')

        study = optuna.create_study(direction='minimize', study_name=f"{model_type}_fast_optimization")

        if progress_callback:
            def trial_callback(study, trial):
                progress_callback(trial.number + 1, n_trials)
            study.optimize(objective, n_trials=n_trials, callbacks=[trial_callback])
        else:
            study.optimize(objective, n_trials=n_trials)

        best_params = study.best_params
        best_params['forecast_horizon'] = forecast_horizon

        logger.info(f"Fast optimization complete - Best MAPE: {study.best_value:.2f}%")
        logger.info(f"Best parameters: {best_params}")

        return best_params

    def _optimize_complete(self,
                          model_type: str,
                          history: TimeSeries,
                          series_mean: float,
                          series_std: float,
                          forecast_horizon: int,
                          val_steps: int,
                          progress_callback: Optional[Callable[[int, int], None]] = None) -> Dict[str, Any]:
        """Complete optimization using exhaustive GridSearch"""
        
        model = ModelFactory.create(model_type, {})
        hp_space = model.get_hyperparameter_space()
        
        if 'forecast_horizon' in hp_space:
            del hp_space['forecast_horizon']
        
        param_names = list(hp_space.keys())
        param_values = list(hp_space.values())
        total_combinations = 1
        for values in param_values:
            total_combinations *= len(values)
        
        logger.info(f"="*60)
        logger.info(f"EXHAUSTIVE GRID SEARCH for {model_type.upper()}")
        logger.info(f"Testing ALL {total_combinations} parameter combinations")
        logger.info(f"="*60)
        
        all_combinations = list(product(*param_values))
        
        best_score = float('inf')
        best_params = None
        trial_number = 0
        
        for combination in all_combinations:
            trial_number += 1
            
            config = dict(zip(param_names, combination))
            config['forecast_horizon'] = forecast_horizon
            
            if trial_number % 10 == 0 or trial_number == 1:
                progress_pct = (trial_number / total_combinations) * 100
                logger.info(f"Trial {trial_number}/{total_combinations} ({progress_pct:.1f}%)")
            
            if progress_callback:
                progress_callback(trial_number, total_combinations)
            
            try:
                model = ModelFactory.create(model_type, config)
                trained_model, val_df, _ = walk_forward_validation(
                    model=model,
                    history=history,
                    val_steps=val_steps,
                    forecast_horizon=forecast_horizon
                )
                
                _, mape = calculate_errors(val_df, series_mean, series_std)
                
                if mape < best_score:
                    best_score = mape
                    best_params = config.copy()
                    logger.info(f"🎯 NEW BEST at trial {trial_number}: MAPE = {mape:.2f}%")
                
                logger.debug(f"Trial {trial_number}: MAPE = {mape:.2f}%")
            
            except Exception as e:
                logger.warning(f"Trial {trial_number} failed: {e}")
                continue
        
        if best_params is None:
            logger.error("All trials failed! Using defaults")
            best_params = {k: v[0] for k, v in hp_space.items()}
            best_params['forecast_horizon'] = forecast_horizon
        
        logger.info(f"="*60)
        logger.info(f"GRID SEARCH COMPLETE - Best MAPE: {best_score:.2f}%")
        logger.info(f"="*60)
        
        return best_params