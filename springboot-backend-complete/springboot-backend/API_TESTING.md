# API Testing Guide

Complete guide for testing the Spring Boot backend API.

## Prerequisites

1. **MSSQL Database** running on localhost:1433
2. **Flask ML Service** running on localhost:5000
3. **Spring Boot** running on localhost:8080

## Setup Database

\`\`\`sql
-- Create database
CREATE DATABASE prediction_db;
GO

USE prediction_db;
GO

-- Tables will be auto-created by Hibernate
\`\`\`

## Test Endpoints

### 1. Health Check

\`\`\`bash
curl http://localhost:8080/api/ml/health
\`\`\`

**Expected Response**:
\`\`\`json
{
  "status": "healthy",
  "service": "springboot-backend",
  "version": "1.0.0"
}
\`\`\`

---

### 2. Upload Dataset

\`\`\`bash
curl -X POST http://localhost:8080/api/datasets/upload \\
  -F "file=@monthly_data.csv" \\
  -F "targetColumn=Quantité_vendue" \\
  -F "dateColumn=Date"
\`\`\`

**Expected Response**:
\`\`\`json
{
  "datasetId": 1,
  "fileId": "abc-123-uuid",
  "originalFilename": "monthly_data.csv",
  "fileSizeBytes": 2048,
  "message": "File uploaded successfully"
}
\`\`\`

**Save the `datasetId` for next step!**

---

### 3. Create Training Job

\`\`\`bash
curl -X POST http://localhost:8080/api/forecast-jobs \\
  -H "Content-Type: application/json" \\
  -d '{
    "datasetId": 1,
    "modelType": "lstm",
    "targetColumn": "Quantité_vendue",
    "dateColumn": "Date",
    "forecastHorizon": 12,
    "valSteps": 8,
    "optimizeHyperparameters": false,
    "nEpochs": 40,
    "batchSize": 32,
    "learningRate": 0.001
  }'
\`\`\`

**Expected Response**:
\`\`\`json
{
  "jobId": 1,
  "jobUuid": "def-456-uuid",
  "status": "PENDING",
  "message": "Training job created and queued successfully",
  "flaskTaskId": null
}
\`\`\`

**Save the `jobId` for monitoring!**

---

### 4. Monitor Job Status

\`\`\`bash
# Poll every 10 seconds
curl http://localhost:8080/api/forecast-jobs/1/status
\`\`\`

**Response (In Progress)**:
\`\`\`json
{
  "jobId": 1,
  "jobUuid": "def-456-uuid",
  "modelType": "lstm",
  "status": "RUNNING",
  "progress": 45,
  "statusMessage": "Training model...",
  "createdAt": "2024-12-09T10:00:00",
  "startedAt": "2024-12-09T10:00:30",
  "completedAt": null,
  "executionTimeSeconds": null,
  "errorMessage": null,
  "result": null
}
\`\`\`

**Response (Completed)**:
\`\`\`json
{
  "jobId": 1,
  "jobUuid": "def-456-uuid",
  "modelType": "lstm",
  "status": "COMPLETED",
  "progress": 100,
  "statusMessage": "Training completed successfully",
  "createdAt": "2024-12-09T10:00:00",
  "startedAt": "2024-12-09T10:00:30",
  "completedAt": "2024-12-09T10:01:15",
  "executionTimeSeconds": 45,
  "errorMessage": null,
  "result": {
    "rmse": 96.65,
    "mape": 3.75,
    "futurePredictions": "[2042.86, 2043.20, ...]",
    "validationResults": "[{...}, {...}]",
    "bestHyperparameters": "{...}"
  }
}
\`\`\`

---

### 5. Get All Jobs

\`\`\`bash
curl http://localhost:8080/api/forecast-jobs
\`\`\`

---

### 6. Get Jobs by Dataset

\`\`\`bash
curl http://localhost:8080/api/forecast-jobs/dataset/1
\`\`\`

---

### 7. Get All Datasets

\`\`\`bash
curl http://localhost:8080/api/datasets
\`\`\`

---

### 8. Get Dataset by ID

\`\`\`bash
curl http://localhost:8080/api/datasets/1
\`\`\`

---

### 9. Delete Job (Cancel)

\`\`\`bash
curl -X DELETE http://localhost:8080/api/forecast-jobs/1
\`\`\`

---

### 10. Delete Dataset

\`\`\`bash
curl -X DELETE http://localhost:8080/api/datasets/1
\`\`\`

---

## Complete Workflow Test

\`\`\`bash
#!/bin/bash

echo "=== Spring Boot Backend Test ==="

# 1. Health Check
echo "
1. Testing health endpoint..."
curl -s http://localhost:8080/api/ml/health | jq .

# 2. Upload File
echo "
2. Uploading dataset..."
UPLOAD_RESPONSE=\$(curl -s -X POST http://localhost:8080/api/datasets/upload \\
  -F "file=@monthly_data.csv" \\
  -F "targetColumn=Quantité_vendue" \\
  -F "dateColumn=Date")

echo \$UPLOAD_RESPONSE | jq .
DATASET_ID=\$(echo \$UPLOAD_RESPONSE | jq -r '.datasetId')
echo "Dataset ID: \$DATASET_ID"

# 3. Create Training Job
echo "
3. Creating training job..."
JOB_RESPONSE=\$(curl -s -X POST http://localhost:8080/api/forecast-jobs \\
  -H "Content-Type: application/json" \\
  -d "{
    \"datasetId\": \$DATASET_ID,
    \"modelType\": \"lstm\",
    \"targetColumn\": \"Quantité_vendue\",
    \"dateColumn\": \"Date\",
    \"forecastHorizon\": 12,
    \"valSteps\": 8,
    \"optimizeHyperparameters\": false
  }")

echo \$JOB_RESPONSE | jq .
JOB_ID=\$(echo \$JOB_RESPONSE | jq -r '.jobId')
echo "Job ID: \$JOB_ID"

# 4. Monitor Progress
echo "
4. Monitoring job progress..."
for i in {1..30}; do
  STATUS_RESPONSE=\$(curl -s http://localhost:8080/api/forecast-jobs/\$JOB_ID/status)
  STATUS=\$(echo \$STATUS_RESPONSE | jq -r '.status')
  PROGRESS=\$(echo \$STATUS_RESPONSE | jq -r '.progress')
  
  echo "  Status: \$STATUS, Progress: \$PROGRESS%"
  
  if [ "\$STATUS" == "COMPLETED" ] || [ "\$STATUS" == "FAILED" ]; then
    echo "
Final Result:"
    echo \$STATUS_RESPONSE | jq .
    break
  fi
  
  sleep 10
done

echo "
=== Test Complete ==="
\`\`\`

---

## Testing Flask Callback (Manual)

To test the callback endpoint directly:

\`\`\`bash
curl -X POST http://localhost:8080/api/ml/callback \\
  -H "Content-Type: application/json" \\
  -H "X-API-Key: your-api-key-change-in-production" \\
  -d '{
    "jobId": "def-456-uuid",
    "status": "RUNNING",
    "progress": 50,
    "message": "Training in progress..."
  }'
\`\`\`

---

## Troubleshooting

### Issue: Connection refused (Flask)

**Solution**: Ensure Flask service is running:
\`\`\`bash
cd flask-ml-service
docker-compose ps
\`\`\`

### Issue: Database connection failed

**Solution**: Check MSSQL is running and credentials are correct:
\`\`\`bash
# Test connection
sqlcmd -S localhost,1433 -U sa -P YourPassword123
\`\`\`

### Issue: File upload fails

**Solution**: Check storage directory exists:
\`\`\`bash
mkdir -p storage/uploads
\`\`\`

---

## Postman Collection

Import this collection for easier testing:

\`\`\`json
{
  "info": {
    "name": "Spring Boot ML Backend",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "item": [
    {
      "name": "Health Check",
      "request": {
        "method": "GET",
        "url": "http://localhost:8080/api/ml/health"
      }
    },
    {
      "name": "Upload Dataset",
      "request": {
        "method": "POST",
        "url": "http://localhost:8080/api/datasets/upload",
        "body": {
          "mode": "formdata",
          "formdata": [
            {"key": "file", "type": "file"},
            {"key": "targetColumn", "value": "Quantité_vendue"},
            {"key": "dateColumn", "value": "Date"}
          ]
        }
      }
    },
    {
      "name": "Create Training Job",
      "request": {
        "method": "POST",
        "url": "http://localhost:8080/api/forecast-jobs",
        "header": [{"key": "Content-Type", "value": "application/json"}],
        "body": {
          "mode": "raw",
          "raw": "{\\"datasetId\\": 1, \\"modelType\\": \\"lstm\\", ...}"
        }
      }
    }
  ]
}
\`\`\`

---

## Performance Notes

- **File Upload**: < 1 second for files up to 50MB
- **Job Creation**: < 2 seconds
- **Training (LSTM)**: 30-60 seconds
- **Training (with optimization)**: 30-45 minutes

---

**For production testing**, update URLs and use proper authentication!
