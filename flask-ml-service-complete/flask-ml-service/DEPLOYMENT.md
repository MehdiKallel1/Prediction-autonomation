# Deployment Guide

## Local Development

### Prerequisites
- Python 3.10+
- Redis server
- CUDA (optional, for GPU support)

### Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Start Redis:
```bash
redis-server
```

3. Start Flask API (Terminal 1):
```bash
python app.py
```

4. Start Celery worker (Terminal 2):
```bash
celery -A celery_worker.celery worker --loglevel=info
```

5. Test the API:
```bash
curl http://localhost:5000/api/ml/health
```

## Docker Deployment

### Build and Run

```bash
# Build images
docker-compose build

# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Environment Variables

Create `.env` file:
```
SPRING_BOOT_CALLBACK_URL=http://springboot:8080/api/ml/callback
SPRING_BOOT_API_KEY=your-secure-api-key
USE_GPU=False
```

## API Endpoints

### Health Check
```bash
GET /api/ml/health
```

### Available Models
```bash
GET /api/ml/models/available
```

### Upload Data
```bash
POST /api/ml/upload
Content-Type: multipart/form-data
Body: file=data.csv
```

### Train Model
```bash
POST /api/ml/train
Content-Type: application/json
Body: {
  "job_id": "unique-id",
  "file_path": "/path/to/data.csv",
  "model_type": "tsmixer",
  "config": {
    "target_column": "Quantité_vendue",
    "date_column": "Date",
    "forecast_horizon": 17,
    "val_steps": 8,
    "optimize_hyperparameters": false
  }
}
```

### Check Task Status
```bash
GET /api/ml/tasks/{task_id}/status
```

## Production Considerations

1. **Security**
   - Use secure API keys
   - Enable HTTPS
   - Implement rate limiting

2. **Scaling**
   - Multiple Celery workers
   - Load balancer for Flask
   - Redis cluster

3. **Monitoring**
   - Prometheus metrics
   - Log aggregation
   - Health checks

4. **GPU Support**
   - CUDA-enabled Docker image
   - GPU resource allocation
   - PyTorch GPU setup

