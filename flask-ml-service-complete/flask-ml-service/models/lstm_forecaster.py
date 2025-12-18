import torch
from darts.models.forecasting.rnn_model import RNNModel
from models.base_model import BaseForecaster
from config import Config
from utils.logger import setup_logger

logger = setup_logger(__name__)


class LSTMForecaster(BaseForecaster):
    '''LSTM model forecaster'''
    
    def build_model(self):
        # Configure GPU if available
        pl_trainer_kwargs = {}
        if torch.cuda.is_available() and Config.USE_GPU:
            pl_trainer_kwargs = {
                'accelerator': 'gpu',
                'devices': [Config.GPU_DEVICE]
            }
            logger.info(f'Using GPU device: {Config.GPU_DEVICE}')
        else:
            logger.info('Using CPU for LSTM training')
        
        model = RNNModel(
            model='LSTM',
            input_chunk_length=self.config.get('input_chunk_length', Config.DEFAULT_INPUT_CHUNK_LENGTH),
            output_chunk_length=self.config.get('forecast_horizon', Config.DEFAULT_FORECAST_HORIZON),
            hidden_dim=self.config.get('hidden_dim', 64),
            n_rnn_layers=self.config.get('n_rnn_layers', 2),
            dropout=self.config.get('dropout', 0.2),
            batch_size=self.config.get('batch_size', Config.DEFAULT_BATCH_SIZE),
            n_epochs=self.config.get('n_epochs', Config.DEFAULT_N_EPOCHS),
            optimizer_kwargs={
                'lr': self.config.get('learning_rate', 0.001)
            },
            pl_trainer_kwargs=pl_trainer_kwargs,  # GPU configuration
            random_state=42
        )
        return model
    
    def get_hyperparameter_space(self):
        """Return comprehensive hyperparameter search space"""
        return {
            'input_chunk_length': [24, 36, 48],      # 3 options
            'hidden_dim': [32, 64, 128],             # 3 options
            'n_rnn_layers': [2, 3],                  # 2 options
            'dropout': [0.1, 0.2, 0.3],              # 3 options
            'learning_rate': [1e-3, 5e-3, 1e-2],     # 3 options
            'n_epochs': [40, 60],                    # 2 options
            'batch_size': [32, 64]                   # 2 options
        }







""""

from darts.models.forecasting.rnn_model import RNNModel
from models.base_model import BaseForecaster
from config import Config
from utils.logger import setup_logger

logger = setup_logger(__name__)


class LSTMForecaster(BaseForecaster):
    '''LSTM model forecaster'''
    
    def build_model(self):
        model = RNNModel(
            model='LSTM',
            input_chunk_length=self.config.get('input_chunk_length', Config.DEFAULT_INPUT_CHUNK_LENGTH),
            output_chunk_length=self.config.get('forecast_horizon', Config.DEFAULT_FORECAST_HORIZON),
            hidden_dim=self.config.get('hidden_dim', 64),
            n_rnn_layers=self.config.get('n_rnn_layers', 2),
            dropout=self.config.get('dropout', 0.2),
            batch_size=self.config.get('batch_size', Config.DEFAULT_BATCH_SIZE),
            n_epochs=self.config.get('n_epochs', Config.DEFAULT_N_EPOCHS),
            optimizer_kwargs={
                'lr': self.config.get('learning_rate', 0.001)
            },
            random_state=42
        )
        return model
    
    def get_hyperparameter_space(self):
        return {
            'input_chunk_length': [24, 36],
            'hidden_dim': [16, 32, 64],
            'n_rnn_layers': [2],
            'dropout': [0.2, 0.25],
            'learning_rate': [1e-3, 5e-3, 1e-2],
            'n_epochs': [40],
            'batch_size': [32]
        }
        """