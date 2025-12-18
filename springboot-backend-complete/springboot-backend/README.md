# Spring Boot Backend for Prediction Automation

## 🎯 Project Overview

Spring Boot backend that orchestrates ML forecasting jobs between Angular frontend and Flask ML service.

## 🏗️ Architecture

\`\`\`
Angular (Port 4200)
       ↓
Spring Boot (Port 8080)
  ├── File Upload & Storage
  ├── Job Management (MSSQL)
  ├── Flask API Integration
  └── Results Management
       ↓
Flask ML Service (Port 5000)
\`\`\`

## 📊 Database Schema

### Tables

#### 1. **datasets**
Stores uploaded CSV file metadata

| Column | Type | Description |
|--------|------|-------------|
| id | BIGINT (PK) | Auto-increment ID |
| file_id | VARCHAR(255) UNIQUE | UUID for file |
| original_filename | VARCHAR(255) | Original file name |
| stored_file_path | VARCHAR(500) | Local/Azure path |
| file_size_bytes | BIGINT | File size |
| row_count | INT | Number of rows |
| target_column | VARCHAR(100) | Target column name |
| date_column | VARCHAR(100) | Date column name |
| frequency | VARCHAR(10) | MS/D/W |
| date_range_start | DATETIME | First date |
| date_range_end | DATETIME | Last date |
| uploaded_at | DATETIME | Upload timestamp |
| created_by | VARCHAR(100) | User (future) |

#### 2. **forecast_jobs**
Tracks ML training jobs

| Column | Type | Description |
|--------|------|-------------|
| id | BIGINT (PK) | Auto-increment ID |
| job_id | VARCHAR(255) UNIQUE | UUID |
| dataset_id | BIGINT (FK) | Reference to datasets |
| model_type | VARCHAR(50) | lstm/tcn/tsmixer |
| status | VARCHAR(20) | Job status enum |
| flask_task_id | VARCHAR(255) | Celery task ID |
| progress | INT | 0-100 |
| status_message | TEXT | Current status msg |
| forecast_horizon | INT | Forecast periods |
| val_steps | INT | Validation steps |
| optimize_hyperparameters | BIT | Enable optimization |
| n_epochs | INT | Training epochs |
| batch_size | INT | Batch size |
| learning_rate | DECIMAL(10,8) | Learning rate |
| created_at | DATETIME | Job creation |
| started_at | DATETIME | Training start |
| completed_at | DATETIME | Training end |
| execution_time_seconds | INT | Duration |
| error_message | TEXT | Error if failed |
| created_by | VARCHAR(100) | User (future) |

**Status Enum**: PENDING, QUEUED, RUNNING, COMPLETED, FAILED, CANCELLED

#### 3. **forecast_results**
Stores predictions and metrics

| Column | Type | Description |
|--------|------|-------------|
| id | BIGINT (PK) | Auto-increment ID |
| job_id | BIGINT (FK) UNIQUE | Reference to forecast_jobs |
| rmse | DECIMAL(15,6) | RMSE metric |
| mape | DECIMAL(15,6) | MAPE metric |
| future_predictions | TEXT | JSON array of predictions |
| validation_results | TEXT | JSON validation data |
| model_path | VARCHAR(500) | Path to .pt file |
| best_hyperparameters | TEXT | JSON hyperparameters |
| normalization_mean | DECIMAL(15,6) | Mean for denormalization |
| normalization_std | DECIMAL(15,6) | Std for denormalization |
| created_at | DATETIME | Result creation |

## 📁 Project Structure

\`\`\`
springboot-backend/
├── src/main/java/com/predictionautomation/prediction/
│   ├── PredictionApplication.java       # Main application
│   ├── entity/
│   │   ├── Dataset.java                 # ✅ Created
│   │   ├── ForecastJob.java             # ✅ Created  
│   │   └── ForecastResult.java          # ✅ Created
│   ├── repository/
│   │   ├── DatasetRepository.java       # ✅ Created
│   │   ├── ForecastJobRepository.java   # ✅ Created
│   │   └── ForecastResultRepository.java # ✅ Created
│   ├── service/
│   │   ├── FileStorageService.java      # ✅ Created
│   │   ├── DatasetService.java          # ⏳ TODO
│   │   ├── ForecastJobService.java      # ⏳ TODO
│   │   └── CallbackService.java         # ⏳ TODO
│   ├── controller/
│   │   ├── DatasetController.java       # ⏳ TODO
│   │   ├── ForecastJobController.java   # ⏳ TODO
│   │   └── CallbackController.java      # ⏳ TODO
│   ├── dto/
│   │   ├── FileUploadResponse.java      # ✅ Created
│   │   ├── TrainingRequest.java         # ✅ Created
│   │   ├── TrainingResponse.java        # ✅ Created
│   │   ├── JobStatusResponse.java       # ✅ Created
│   │   └── FlaskCallbackRequest.java    # ✅ Created
│   ├── client/
│   │   └── FlaskMLClient.java           # ✅ Created
│   ├── config/
│   │   ├── WebClientConfig.java         # ⏳ TODO
│   │   ├── ModelMapperConfig.java       # ⏳ TODO
│   │   └── CorsConfig.java              # ⏳ TODO
│   └── exception/
│       ├── GlobalExceptionHandler.java  # ⏳ TODO
│       ├── ResourceNotFoundException.java # ⏳ TODO
│       └── FileStorageException.java    # ⏳ TODO
├── src/main/resources/
│   ├── application.properties           # ⏳ TODO
│   └── application-dev.properties       # ⏳ TODO
└── pom.xml                              # ✅ Updated
\`\`\`

## 🚀 Quick Start

### Prerequisites
- Java 17
- Maven 3.8+
- MSSQL Server
- Flask ML Service running on localhost:5000

### Configuration

Create \`application.properties\`:

\`\`\`properties
# Server
server.port=8080

# Database (MSSQL)
spring.datasource.url=jdbc:sqlserver://localhost:1433;databaseName=prediction_db;encrypt=true;trustServerCertificate=true
spring.datasource.username=sa
spring.datasource.password=YourPassword123
spring.datasource.driver-class-name=com.microsoft.sqlserver.jdbc.SQLServerDriver

# JPA/Hibernate
spring.jpa.hibernate.ddl-auto=update
spring.jpa.show-sql=true
spring.jpa.properties.hibernate.dialect=org.hibernate.dialect.SQLServerDialect
spring.jpa.properties.hibernate.format_sql=true

# File Upload
spring.servlet.multipart.max-file-size=50MB
spring.servlet.multipart.max-request-size=50MB
app.upload.dir=./storage/uploads

# Flask ML Service
flask.ml.base-url=http://localhost:5000
flask.ml.api-key=your-api-key-here

# Logging
logging.level.com.predictionautomation=DEBUG
logging.level.org.springframework.web=INFO
\`\`\`

### Run

\`\`\`bash
# Build
mvn clean install

# Run
mvn spring-boot:run

# Or run JAR
java -jar target/prediction-0.0.1-SNAPSHOT.jar
\`\`\`

## 📝 API Endpoints

### Dataset Management

#### Upload File
\`\`\`
POST /api/datasets/upload
Content-Type: multipart/form-data

Body:
- file: CSV or XLSX file
- targetColumn: Target column name
- dateColumn: Date column name

Response:
{
  "datasetId": 1,
  "fileId": "abc-123-uuid",
  "originalFilename": "sales_data.csv",
  "fileSizeBytes": 12345,
  "message": "File uploaded successfully"
}
\`\`\`

#### Get Dataset Info
\`\`\`
GET /api/datasets/{id}

Response:
{
  "id": 1,
  "fileId": "abc-123-uuid",
  "originalFilename": "sales_data.csv",
  "rowCount": 50,
  "targetColumn": "Quantité_vendue",
  "dateColumn": "Date",
  "frequency": "MS",
  "uploadedAt": "2024-12-09T10:30:00"
}
\`\`\`

### Training Job Management

#### Start Training
\`\`\`
POST /api/forecast-jobs
Content-Type: application/json

Body:
{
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
}

Response:
{
  "jobId": 1,
  "jobUuid": "def-456-uuid",
  "status": "QUEUED",
  "message": "Training job created and queued",
  "flaskTaskId": "celery-task-id-123"
}
\`\`\`

#### Get Job Status
\`\`\`
GET /api/forecast-jobs/{id}/status

Response:
{
  "jobId": 1,
  "jobUuid": "def-456-uuid",
  "modelType": "lstm",
  "status": "RUNNING",
  "progress": 45,
  "statusMessage": "Training model...",
  "createdAt": "2024-12-09T10:35:00",
  "startedAt": "2024-12-09T10:35:30",
  "result": null  // Populated when COMPLETED
}
\`\`\`

#### List All Jobs
\`\`\`
GET /api/forecast-jobs

Response:
[
  {
    "jobId": 1,
    "jobUuid": "def-456-uuid",
    "modelType": "lstm",
    "status": "COMPLETED",
    "progress": 100,
    ...
  }
]
\`\`\`

### Flask Callback (Internal)

#### Receive Callback from Flask
\`\`\`
POST /api/ml/callback
Content-Type: application/json
X-API-Key: your-api-key

Body:
{
  "jobId": "def-456-uuid",
  "status": "RUNNING",
  "progress": 45,
  "message": "Training model...",
  "result": null  // Full result when COMPLETED
}
\`\`\`

## 🔄 Data Flow

### Training Workflow

1. **User uploads CSV**
   - POST /api/datasets/upload
   - File stored locally
   - Dataset record created in DB

2. **User starts training**
   - POST /api/forecast-jobs
   - Job record created (status: PENDING)
   - Spring Boot calls Flask: POST /api/ml/train
   - Flask returns task_id
   - Job updated (status: QUEUED)

3. **Training in progress**
   - Flask sends callbacks to Spring Boot
   - POST /api/ml/callback (progress updates)
   - Job updated with progress

4. **Training completes**
   - Flask sends final callback with results
   - ForecastResult record created
   - Job updated (status: COMPLETED)

5. **User views results**
   - GET /api/forecast-jobs/{id}/status
   - Returns job + results

## 📊 Database Setup

### MSSQL Setup

\`\`\`sql
-- Create database
CREATE DATABASE prediction_db;
GO

USE prediction_db;
GO

-- Tables will be auto-created by Hibernate with ddl-auto=update
\`\`\`

### Manual Table Creation (Optional)

\`\`\`sql
CREATE TABLE datasets (
    id BIGINT IDENTITY(1,1) PRIMARY KEY,
    file_id NVARCHAR(255) UNIQUE NOT NULL,
    original_filename NVARCHAR(255) NOT NULL,
    stored_file_path NVARCHAR(500) NOT NULL,
    file_size_bytes BIGINT NOT NULL,
    row_count INT,
    target_column NVARCHAR(100),
    date_column NVARCHAR(100),
    frequency NVARCHAR(10),
    date_range_start DATETIME2,
    date_range_end DATETIME2,
    uploaded_at DATETIME2 NOT NULL,
    created_by NVARCHAR(100)
);

CREATE TABLE forecast_jobs (
    id BIGINT IDENTITY(1,1) PRIMARY KEY,
    job_id NVARCHAR(255) UNIQUE NOT NULL,
    dataset_id BIGINT NOT NULL FOREIGN KEY REFERENCES datasets(id),
    model_type NVARCHAR(50) NOT NULL,
    status NVARCHAR(20) NOT NULL,
    flask_task_id NVARCHAR(255),
    progress INT,
    status_message NVARCHAR(MAX),
    forecast_horizon INT,
    val_steps INT,
    optimize_hyperparameters BIT,
    n_epochs INT,
    batch_size INT,
    learning_rate DECIMAL(10,8),
    created_at DATETIME2 NOT NULL,
    started_at DATETIME2,
    completed_at DATETIME2,
    execution_time_seconds INT,
    error_message NVARCHAR(MAX),
    created_by NVARCHAR(100)
);

CREATE TABLE forecast_results (
    id BIGINT IDENTITY(1,1) PRIMARY KEY,
    job_id BIGINT UNIQUE NOT NULL FOREIGN KEY REFERENCES forecast_jobs(id),
    rmse DECIMAL(15,6),
    mape DECIMAL(15,6),
    future_predictions NVARCHAR(MAX),
    validation_results NVARCHAR(MAX),
    model_path NVARCHAR(500),
    best_hyperparameters NVARCHAR(MAX),
    normalization_mean DECIMAL(15,6),
    normalization_std DECIMAL(15,6),
    created_at DATETIME2 NOT NULL
);
\`\`\`

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| \`SERVER_PORT\` | Spring Boot port | 8080 |
| \`DB_URL\` | MSSQL URL | localhost:1433 |
| \`DB_USERNAME\` | Database user | sa |
| \`DB_PASSWORD\` | Database password | - |
| \`FLASK_ML_URL\` | Flask service URL | http://localhost:5000 |
| \`FLASK_API_KEY\` | API key for Flask callbacks | - |
| \`UPLOAD_DIR\` | File storage path | ./storage/uploads |

## 🚨 TODO: Remaining Implementation

The following files still need to be created:

### Services (3 files)
1. **DatasetService.java** - Business logic for dataset management
2. **ForecastJobService.java** - Business logic for training jobs
3. **CallbackService.java** - Handle Flask callbacks

### Controllers (3 files)
1. **DatasetController.java** - Dataset REST endpoints
2. **ForecastJobController.java** - Training job REST endpoints
3. **CallbackController.java** - Callback endpoint for Flask

### Configuration (3 files)
1. **WebClientConfig.java** - WebClient bean configuration
2. **ModelMapperConfig.java** - ModelMapper bean
3. **CorsConfig.java** - CORS configuration for Angular

### Exception Handling (3 files)
1. **GlobalExceptionHandler.java** - @RestControllerAdvice
2. **ResourceNotFoundException.java** - Custom exception
3. **FileStorageException.java** - File operation exception

### Resources (2 files)
1. **application.properties** - Main configuration
2. **application-dev.properties** - Development config

**Total remaining: 14 files**

## 📚 Next Steps

1. Complete remaining service implementations
2. Create REST controllers
3. Add exception handling
4. Configure application properties
5. Test integration with Flask
6. Add unit tests
7. Create Docker deployment
8. Integrate with Angular frontend

## 🤝 Integration with Flask

Flask callback configuration in \`.env\`:

\`\`\`env
SPRING_BOOT_CALLBACK_URL=http://host.docker.internal:8080/api/ml/callback
SPRING_BOOT_API_KEY=your-api-key-here
\`\`\`

## 📞 Support

- Documentation: See Flask ML Service docs
- Issues: [GitHub Issues]
- Contact: [Email]

---

**Status**: 🚧 In Development - Core entities and repositories complete, services and controllers pending
