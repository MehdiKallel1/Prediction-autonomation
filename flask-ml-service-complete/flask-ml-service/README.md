# Flask ML Microservice - Time Series Forecasting

Production-ready Flask microservice for time series forecasting using TSMixer, TCN, and LSTM models.

## Features
- Asynchronous training with Celery
- Hyperparameter optimization with Optuna
- Walk-forward validation
- GPU support
- REST API for Spring Boot integration

## Tech Stack
- Flask
- Celery + Redis
- Darts (time series library)
- PyTorch + PyTorch Lightning
- Optuna
- Pandas, NumPy

## Setup
```bash
pip install -r requirements.txt
```

## Run
```bash
# Start Flask app
python app.py

# Start Celery worker (separate terminal)
celery -A celery_worker.celery worker --loglevel=info
```
