package com.predictionautomation.prediction.service;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.predictionautomation.prediction.client.FlaskMLClient;
import com.predictionautomation.prediction.dto.TrainingRequest;
import com.predictionautomation.prediction.entity.Dataset;
import com.predictionautomation.prediction.entity.ForecastJob;
import com.predictionautomation.prediction.entity.ForecastResult;
import com.predictionautomation.prediction.exception.ResourceNotFoundException;
import com.predictionautomation.prediction.repository.ForecastJobRepository;
import com.predictionautomation.prediction.repository.ForecastResultRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.*;

@Service
@RequiredArgsConstructor
@Slf4j
public class ForecastJobService {

    private final ForecastJobRepository jobRepository;
    private final ForecastResultRepository resultRepository;
    private final DatasetService datasetService;
    private final FlaskMLClient flaskMLClient;
    private final ObjectMapper objectMapper;

    /**
     * Create and start a new training job
     */
    @Transactional
    public ForecastJob createJob(TrainingRequest request) {
        log.info("Creating forecast job: datasetId={}, modelType={}", 
                request.getDatasetId(), request.getModelType());

        // Validate dataset exists
        Dataset dataset = datasetService.getDatasetById(request.getDatasetId());

        // Create job entity
        ForecastJob job = ForecastJob.builder()
                .jobId(UUID.randomUUID().toString())
                .dataset(dataset)
                .modelType(request.getModelType())
                .status(ForecastJob.JobStatus.PENDING)
                .forecastHorizon(request.getForecastHorizon())
                .valSteps(request.getValSteps())
                .optimizeHyperparameters(request.getOptimizeHyperparameters())
                .nEpochs(request.getNEpochs())
                .batchSize(request.getBatchSize())
                .learningRate(request.getLearningRate())
                .progress(0)
                .statusMessage("Job created, preparing to send to Flask...")
                .build();

        ForecastJob savedJob = jobRepository.save(job);
        log.info("Job created in database: id={}, jobId={}", savedJob.getId(), savedJob.getJobId());

        // Send to Flask asynchronously
        sendToFlask(savedJob, request);

        return savedJob;
    }

    /**
     * Send job to Flask ML service
     */
    private void sendToFlask(ForecastJob job, TrainingRequest request) {
        try {
            // Prepare Flask config
            Map<String, Object> config = new HashMap<>();
            config.put("target_column", request.getTargetColumn());
            config.put("date_column", request.getDateColumn());
            config.put("forecast_horizon", request.getForecastHorizon());
            config.put("val_steps", request.getValSteps());
            config.put("optimize_hyperparameters", request.getOptimizeHyperparameters());
            config.put("optimization_mode", request.getOptimizationMode());  // ADD THIS LINE
            config.put("n_trials", request.getNTrials());  // Add number of trials for optimization
            config.put("n_epochs", request.getNEpochs());
            config.put("batch_size", request.getBatchSize());
            config.put("learning_rate", request.getLearningRate());

            // Convert Windows path to Docker path for Flask
            String dockerPath = convertToDockerPath(job.getDataset().getStoredFilePath());
            log.info("Converted path for Flask: {} -> {}", job.getDataset().getStoredFilePath(), dockerPath);

            // Call Flask
            flaskMLClient.startTraining(
                    job.getJobId(),
                    dockerPath,
                    job.getModelType(),
                    config
            ).subscribe(
                    response -> {
                        // Update job with Flask task ID
                        String taskId = (String) response.get("task_id");
                        updateJobQueued(job.getJobId(), taskId);
                        log.info("Job sent to Flask: jobId={}, taskId={}", job.getJobId(), taskId);
                    },
                    error -> {
                        // Handle error
                        updateJobFailed(job.getJobId(), "Failed to send to Flask: " + error.getMessage());
                        log.error("Failed to send job to Flask: jobId={}", job.getJobId(), error);
                    }
            );

        } catch (Exception e) {
            updateJobFailed(job.getJobId(), "Error sending to Flask: " + e.getMessage());
            log.error("Error sending job to Flask: jobId={}", job.getJobId(), e);
        }
    }

    /**
     * Update job status to QUEUED
     */
    @Transactional
    public void updateJobQueued(String jobId, String flaskTaskId) {
        ForecastJob job = getJobByJobId(jobId);
        job.setStatus(ForecastJob.JobStatus.QUEUED);
        job.setFlaskTaskId(flaskTaskId);
        job.setStatusMessage("Job queued in Flask, waiting for Celery worker...");
        jobRepository.save(job);
        log.info("Job queued: jobId={}, taskId={}", jobId, flaskTaskId);
    }

    /**
     * Update job progress
     */
    @Transactional
    public void updateJobProgress(String jobId, int progress, String message) {
        ForecastJob job = getJobByJobId(jobId);
        
        if (job.getStatus() != ForecastJob.JobStatus.RUNNING) {
            job.setStatus(ForecastJob.JobStatus.RUNNING);
            job.setStartedAt(LocalDateTime.now());
        }
        
        job.setProgress(progress);
        job.setStatusMessage(message);
        jobRepository.save(job);
        
        log.debug("Job progress updated: jobId={}, progress={}%, message={}", 
                jobId, progress, message);
    }

    /**
     * Mark job as completed and save results
     */
    @Transactional
    public void completeJob(String jobId, Map<String, Object> resultData) {
        log.info("Completing job: jobId={}", jobId);
        
        ForecastJob job = getJobByJobId(jobId);
        
        // Update job status
        job.setStatus(ForecastJob.JobStatus.COMPLETED);
        job.setProgress(100);
        job.setStatusMessage("Training completed successfully");
        job.setCompletedAt(LocalDateTime.now());
        
        if (job.getStartedAt() != null) {
            long seconds = java.time.Duration.between(job.getStartedAt(), job.getCompletedAt()).getSeconds();
            job.setExecutionTimeSeconds((int) seconds);
        }
        
        jobRepository.save(job);

        // Save results
        try {
            ForecastResult result = ForecastResult.builder()
                    .job(job)
                    .rmse(getDoubleValue(resultData, "metrics", "rmse"))
                    .mape(getDoubleValue(resultData, "metrics", "mape"))
                    .futurePredictions(objectMapper.writeValueAsString(resultData.get("future_predictions")))
                    .validationResults(objectMapper.writeValueAsString(resultData.get("validation_results")))
                    .bestHyperparameters(objectMapper.writeValueAsString(resultData.get("best_hyperparameters")))
                    .modelPath((String) resultData.get("model_path"))
                    .normalizationMean(getDoubleValue(resultData, "normalization_params", "mean"))
                    .normalizationStd(getDoubleValue(resultData, "normalization_params", "std"))
                    .build();

            resultRepository.save(result);
            log.info("Results saved for job: jobId={}", jobId);

        } catch (Exception e) {
            log.error("Error saving results for job: jobId={}", jobId, e);
            job.setStatusMessage("Training completed but failed to save results: " + e.getMessage());
            jobRepository.save(job);
        }
    }

    /**
     * Mark job as failed
     */
    @Transactional
    public void updateJobFailed(String jobId, String errorMessage) {
        ForecastJob job = getJobByJobId(jobId);
        job.setStatus(ForecastJob.JobStatus.FAILED);
        job.setErrorMessage(errorMessage);
        job.setStatusMessage("Training failed");
        job.setCompletedAt(LocalDateTime.now());
        jobRepository.save(job);
        log.error("Job failed: jobId={}, error={}", jobId, errorMessage);
    }

    /**
     * Cancel job
     */
    @Transactional
    public void cancelJob(Long id) {
        ForecastJob job = getJobById(id);
        
        if (job.getStatus() == ForecastJob.JobStatus.COMPLETED || 
            job.getStatus() == ForecastJob.JobStatus.FAILED) {
            throw new IllegalStateException("Cannot cancel job in status: " + job.getStatus());
        }
        
        job.setStatus(ForecastJob.JobStatus.CANCELLED);
        job.setStatusMessage("Job cancelled by user");
        job.setCompletedAt(LocalDateTime.now());
        jobRepository.save(job);
        
        log.info("Job cancelled: id={}, jobId={}", id, job.getJobId());
    }

    /**
     * Get job by ID
     */
    public ForecastJob getJobById(Long id) {
        return jobRepository.findByIdWithDataset(id)
                .orElseThrow(() -> new ResourceNotFoundException("Job not found with id: " + id));
    }
    /**
     * Get job by job UUID
     */
    public ForecastJob getJobByJobId(String jobId) {
        return jobRepository.findByJobId(jobId)
                .orElseThrow(() -> new ResourceNotFoundException("Job not found with jobId: " + jobId));
    }

    /**
     * Get all jobs
     */
    public List<ForecastJob> getAllJobs() {
        return jobRepository.findAllByOrderByCreatedAtDesc();
    }

    /**
     * Get jobs by status
     */
    public List<ForecastJob> getJobsByStatus(ForecastJob.JobStatus status) {
        return jobRepository.findByStatus(status);
    }

    /**
     * Get jobs by dataset
     */
    public List<ForecastJob> getJobsByDataset(Long datasetId) {
        return jobRepository.findByDatasetId(datasetId);
    }

    /**
     * Get result for job
     */
    public Optional<ForecastResult> getJobResult(Long jobId) {
        return resultRepository.findByJobId(jobId);
    }

    /**
     * Helper method to extract double value from nested map
     */
    private Double getDoubleValue(Map<String, Object> data, String... keys) {
        try {
            Object value = data;
            for (String key : keys) {
                if (value instanceof Map) {
                    value = ((Map<?, ?>) value).get(key);
                } else {
                    return null;
                }
            }
            
            if (value instanceof Number) {
                return ((Number) value).doubleValue();
            }
            return null;
        } catch (Exception e) {
            log.warn("Could not extract value for keys: {}", Arrays.toString(keys));
            return null;
        }
    }

    private String convertToDockerPath(String windowsPath) {
        // Find the storage directory in the path
        String normalized = windowsPath.replace("\\", "/");
        int storageIndex = normalized.indexOf("/storage/");
        
        if (storageIndex != -1) {
            // Extract everything after "storage/"
            String relativePath = normalized.substring(storageIndex + "/storage/".length());
            // Return Docker mount path
            return "/app/springboot-storage/" + relativePath;
        }
        
        // If path doesn't contain /storage/, log warning and return as-is
        log.warn("Could not convert path to Docker format: {}", windowsPath);
        return windowsPath;
    }
}