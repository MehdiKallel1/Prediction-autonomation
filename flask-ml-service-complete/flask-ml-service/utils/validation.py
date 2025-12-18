import pandas as pd
import numpy as np
from typing import Tuple, List
from darts import TimeSeries
from utils.logger import setup_logger

logger = setup_logger(__name__)


def walk_forward_validation(model, 
                            history: TimeSeries, 
                            val_steps: int,
                            forecast_horizon: int) -> Tuple[object, pd.DataFrame, List[float]]:
    """
    Perform walk-forward validation on time series model
    
    This matches the exact implementation from your notebook:
    - Train incrementally as new data arrives
    - Predict at each validation step
    - Compare predictions vs actuals
    - Return trained model + validation results + future predictions
    
    Args:
        model: Darts model instance
        history: TimeSeries object with historical data
        val_steps: Number of validation steps (e.g., 8)
        forecast_horizon: Number of periods to forecast ahead (e.g., 17)
    
    Returns:
        Tuple of (trained_model, validation_dataframe, future_predictions)
    """
    try:
        logger.info(f"Starting walk-forward validation: val_steps={val_steps}, horizon={forecast_horizon}")
        
        # Split data
        initial_train_size = len(history) - val_steps
        training_data = history[:initial_train_size]
        test_steps = len(history) - initial_train_size
        test_data = history[-test_steps:]
        
        predictions = []
        history_df = history.pd_dataframe()
        
        # Walk-forward loop
        for i in range(initial_train_size, initial_train_size + val_steps):
            logger.debug(f"Training iteration {i - initial_train_size + 1}/{val_steps}")
            
            # Train model on current training data
            model.fit(training_data, verbose=False)
            
            # Update training data for next iteration
            training_data = history[:i + 1]
            
            # Get validation date and make prediction
            val_index = history_df.index[i]
            pred_value = model.predict(n=forecast_horizon).values()[0][0]
            
            predictions.append({
                "date": val_index,
                "preds": pred_value
            })
        
        # Create prediction DataFrame
        pred_df = pd.DataFrame(predictions)
        
        # Get actual validation values
        val_indexes = history_df.index[-val_steps:]
        val_values = history_df.iloc[-val_steps:].values.flatten()
        val_df = pd.DataFrame({
            "date": val_indexes,
            "actual": val_values
        })
        
        # Merge predictions with actuals
        pred_df["date"] = pd.to_datetime(pred_df["date"])
        val_df["date"] = pd.to_datetime(val_df["date"])
        final_df = pd.merge(pred_df, val_df, on="date", how="inner")
        
        # Make final future predictions (after training on all data)
        logger.info("Generating future predictions on full dataset")
        forecasts = model.predict(n=forecast_horizon).values().flatten()
        forecasts = list(forecasts[1:])  # Skip first prediction (matches notebook)
        
        # Combine validation predictions + future predictions
        preds = pred_df["preds"].values.tolist()
        all_predictions = preds + forecasts
        
        logger.info(f"Walk-forward validation complete: {len(final_df)} validation points, {len(forecasts)} future predictions")
        
        return model, final_df, all_predictions
    
    except Exception as e:
        logger.error(f"Walk-forward validation failed: {e}")
        raise


def one_shot_validation(model,
                       history: TimeSeries,
                       test_steps: int,
                       forecast_horizon: int) -> Tuple[object, pd.DataFrame, List[float]]:
    """
    Perform one-shot validation (train once, predict once)
    
    Alternative to walk-forward for faster validation
    
    Args:
        model: Darts model instance
        history: TimeSeries object
        test_steps: Number of test points
        forecast_horizon: Number of periods to forecast
    
    Returns:
        Tuple of (trained_model, validation_dataframe, predictions)
    """
    try:
        logger.info(f"Starting one-shot validation: test_steps={test_steps}")
        
        # Split data
        train_size = len(history) - test_steps
        training_data = history[:train_size]
        history_df = history.pd_dataframe()
        
        # Train model once
        model.fit(training_data, verbose=False)
        
        # Make predictions
        preds = model.predict(n=forecast_horizon, verbose=False).values().flatten()
        
        # Get test data
        test_indexes = history_df.index[-test_steps:]
        val_values = history_df.iloc[-test_steps:].values.flatten()
        
        # Create DataFrames
        pred_df = pd.DataFrame({
            "date": test_indexes,
            "preds": preds[:test_steps]
        })
        test_df = pd.DataFrame({
            "date": test_indexes,
            "actual": val_values
        })
        
        # Merge
        pred_df["date"] = pd.to_datetime(pred_df["date"])
        test_df["date"] = pd.to_datetime(test_df["date"])
        final_df = pd.merge(pred_df, test_df, on="date", how="inner")
        
        logger.info(f"One-shot validation complete")
        
        return model, final_df, preds.tolist()
    
    except Exception as e:
        logger.error(f"One-shot validation failed: {e}")
        raise


def calculate_errors(df: pd.DataFrame,
                     mean: float,
                     std: float) -> Tuple[float, float]:
    """
    Calculate RMSE and MAPE on normalized predictions
    
    This matches the exact implementation from your notebook
    
    Args:
        df: DataFrame with 'preds' and 'actual' columns (normalized)
        mean: Original series mean (for denormalization)
        std: Original series std (for denormalization)
    
    Returns:
        Tuple of (rmse, mape)
    """
    try:
        # Denormalize predictions
        df_copy = df.copy()
        df_copy["preds"] = (df_copy["preds"] * std) + mean
        preds = df_copy["preds"].values
        
        # Denormalize actuals
        df_copy["actual"] = (df_copy["actual"] * std) + mean
        true = df_copy["actual"].values
        
        # Calculate RMSE
        rmse = np.sqrt(np.mean((true - preds) ** 2))
        
        # Calculate MAPE
        mape = np.mean(np.abs((true - preds) / true)) * 100
        
        logger.info(f"Errors calculated - RMSE: {rmse:.2f}, MAPE: {mape:.2f}%")
        
        return rmse, mape
    
    except Exception as e:
        logger.error(f"Error calculation failed: {e}")
        raise


def denormalize_predictions(predictions: List[float],
                           mean: float,
                           std: float) -> List[float]:
    """
    Denormalize predictions back to original scale
    
    Args:
        predictions: List of normalized predictions
        mean: Original mean
        std: Original std
    
    Returns:
        List of denormalized predictions
    """
    return [(pred * std) + mean for pred in predictions]


def validate_prediction_quality(mape: float, rmse: float) -> dict:
    """
    Assess prediction quality based on metrics
    
    Args:
        mape: Mean Absolute Percentage Error
        rmse: Root Mean Squared Error
    
    Returns:
        Dictionary with quality assessment
    """
    # MAPE quality thresholds
    if mape < 10:
        quality = "Excellent"
    elif mape < 20:
        quality = "Good"
    elif mape < 30:
        quality = "Acceptable"
    else:
        quality = "Poor"
    
    return {
        "quality": quality,
        "mape": mape,
        "rmse": rmse,
        "interpretation": f"Model predictions are {quality.lower()} with {mape:.1f}% average error"
    }
