from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from darts import TimeSeries
from utils.logger import setup_logger

logger = setup_logger(__name__)


class BaseForecaster(ABC):
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.model = None
        self.is_trained = False
        self.model_type = self.__class__.__name__
    
    @abstractmethod
    def build_model(self) -> Any:
        pass
    
    @abstractmethod
    def get_hyperparameter_space(self) -> Dict[str, list]:
        pass
    
    def fit(self, history: TimeSeries, verbose: bool = False):
        if self.model is None:
            logger.info(f'Building {self.model_type} model')
            self.model = self.build_model()
        
        logger.info(f'Training {self.model_type}')
        self.model.fit(history, verbose=verbose)
        self.is_trained = True
        
        logger.info(f'{self.model_type} training complete')
        return self
    
    def predict(self, n: int, verbose: bool = False) -> TimeSeries:
        if not self.is_trained or self.model is None:
            raise ValueError(f'{self.model_type} must be trained before making predictions')
        
        predictions = self.model.predict(n=n, verbose=verbose)
        logger.debug(f'Generated {len(predictions)} predictions')
        return predictions
    
    def save_model(self, path: str):
        if self.model is None:
            raise ValueError('No model to save')
        
        self.model.save(path)
        logger.info(f'Model saved to {path}')
    
    @classmethod
    def load_model(cls, path: str, config: Optional[Dict] = None):
        raise NotImplementedError('Subclasses must implement load_model')
    
    def get_config(self) -> Dict[str, Any]:
        return self.config.copy()
    
    def __repr__(self) -> str:
        return f'{self.model_type}(trained={self.is_trained}, config={self.config})'