from typing import Dict, Any
from models.tsmixer_forecaster import TSMixerForecaster
from models.tcn_forecaster import TCNForecaster
from models.lstm_forecaster import LSTMForecaster
from models.base_model import BaseForecaster
from utils.logger import setup_logger

logger = setup_logger(__name__)


class ModelFactory:
    """Factory for creating model instances"""

    MODEL_REGISTRY = {
        'tsmixer': TSMixerForecaster,
        'tcn': TCNForecaster,
        'lstm': LSTMForecaster
    }

    @staticmethod
    def create(model_type: str, config: Dict[str, Any]) -> BaseForecaster:
        """
        Create model instance

        Args:
            model_type: Type of model ('tsmixer', 'tcn', 'lstm')
            config: Model configuration dictionary

        Returns:
            Model instance

        Raises:
            ValueError: If model type is unknown
        """
        model_type_lower = model_type.lower()

        if model_type_lower not in ModelFactory.MODEL_REGISTRY:
            available = ', '.join(ModelFactory.MODEL_REGISTRY.keys())
            raise ValueError(f"Unknown model type: {model_type}. Available: {available}")

        model_class = ModelFactory.MODEL_REGISTRY[model_type_lower]
        logger.info(f"Creating {model_class.__name__} with config: {config}")

        return model_class(config)

    @staticmethod
    def get_available_models():
        """Get list of available model types"""
        return list(ModelFactory.MODEL_REGISTRY.keys())

    @staticmethod
    def get_default_config(model_type: str) -> Dict[str, Any]:
        """Get default configuration for a model type"""
        from config import Config

        base_config = {
            'input_chunk_length': Config.DEFAULT_INPUT_CHUNK_LENGTH,
            'forecast_horizon': Config.DEFAULT_FORECAST_HORIZON,
            'n_epochs': Config.DEFAULT_N_EPOCHS,
            'batch_size': Config.DEFAULT_BATCH_SIZE,
            'learning_rate': 0.001,
            'dropout': 0.2,
            'use_gpu': Config.USE_GPU,
            'gpu_device': Config.GPU_DEVICE
        }

        # Model-specific defaults
        if model_type.lower() == 'tsmixer':
            base_config.update({
                'num_blocks': 8,
                'hidden_size': 32,
                'ff_size': 128
            })
        elif model_type.lower() == 'tcn':
            base_config.update({
                'kernel_size': 3,
                'num_filters': 16,
                'num_layers': 4
            })
        elif model_type.lower() == 'lstm':
            base_config.update({
                'hidden_dim': 64,
                'n_rnn_layers': 2
            })

        return base_config
