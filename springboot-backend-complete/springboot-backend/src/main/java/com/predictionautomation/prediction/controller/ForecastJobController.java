package com.predictionautomation.prediction.controller;

import com.predictionautomation.prediction.dto.JobStatusResponse;
import com.predictionautomation.prediction.dto.TrainingRequest;
import com.predictionautomation.prediction.dto.TrainingResponse;
import com.predictionautomation.prediction.entity.ForecastJob;
import com.predictionautomation.prediction.service.ForecastJobService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.stream.Collectors;

@RestController
@RequestMapping("/api/forecast-jobs")
@RequiredArgsConstructor
@Slf4j
public class ForecastJobController {

    private final ForecastJobService jobService;

    /**
     * Create and start training job
     */
    @PostMapping
    public ResponseEntity<TrainingResponse> createJob(@Valid @RequestBody TrainingRequest request) {
        log.info("Create job request: datasetId={}, model={}", 
                request.getDatasetId(), request.getModelType());

        try {
            ForecastJob job = jobService.createJob(request);

            TrainingResponse response = TrainingResponse.builder()
                    .jobId(job.getId())
                    .jobUuid(job.getJobId())
                    .status(job.getStatus().name())
                    .message("Training job created and queued successfully")
                    .flaskTaskId(job.getFlaskTaskId())
                    .build();

            return ResponseEntity.status(HttpStatus.CREATED).body(response);

        } catch (Exception e) {
            log.error("Failed to create job: {}", e.getMessage(), e);
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                    .body(TrainingResponse.builder()
                            .message("Failed to create job: " + e.getMessage())
                            .build());
        }
    }

    /**
     * Get job status with results
     */
    @GetMapping("/{id}/status")
    public ResponseEntity<JobStatusResponse> getJobStatus(@PathVariable Long id) {
        log.info("Get job status request: id={}", id);

        ForecastJob job = jobService.getJobById(id);
        
        JobStatusResponse.JobStatusResponseBuilder responseBuilder = JobStatusResponse.builder()
                .jobId(job.getId())
                .jobUuid(job.getJobId())
                .datasetId(job.getDataset().getId())                          // ADD THIS
                .datasetFilename(job.getDataset().getOriginalFilename()) 
                .modelType(job.getModelType())
                .status(job.getStatus().name())
                .progress(job.getProgress())
                .statusMessage(job.getStatusMessage())
                .createdAt(job.getCreatedAt())
                .startedAt(job.getStartedAt())
                .completedAt(job.getCompletedAt())
                .executionTimeSeconds(job.getExecutionTimeSeconds())
                .errorMessage(job.getErrorMessage())
                // ADD DATASET INFO
                .datasetId(job.getDataset().getId())
                .datasetFilename(job.getDataset().getOriginalFilename());

        // Add result data if completed
        if (job.getStatus() == ForecastJob.JobStatus.COMPLETED) {
            jobService.getJobResult(job.getId()).ifPresent(result -> {
                JobStatusResponse.ResultData resultData = JobStatusResponse.ResultData.builder()
                        .rmse(result.getRmse())
                        .mape(result.getMape())
                        .futurePredictions(result.getFuturePredictions())
                        .validationResults(result.getValidationResults())
                        .bestHyperparameters(result.getBestHyperparameters())
                        .build();
                responseBuilder.result(resultData);
            });
        }

        return ResponseEntity.ok(responseBuilder.build());
    }

    /**
     * Get all jobs
     */
    @GetMapping
    public ResponseEntity<List<JobStatusResponse>> getAllJobs() {
        log.info("Get all jobs request");

        List<ForecastJob> jobs = jobService.getAllJobs();
        
        List<JobStatusResponse> responses = jobs.stream()
                .map(job -> JobStatusResponse.builder()
                        .jobId(job.getId())
                        .jobUuid(job.getJobId())
                        .datasetId(job.getDataset().getId())                          // ADD THIS
                        .datasetFilename(job.getDataset().getOriginalFilename())   
                        .modelType(job.getModelType())
                        .status(job.getStatus().name())
                        .progress(job.getProgress())
                        .statusMessage(job.getStatusMessage())
                        .createdAt(job.getCreatedAt())
                        .startedAt(job.getStartedAt())
                        .completedAt(job.getCompletedAt())
                        .executionTimeSeconds(job.getExecutionTimeSeconds())
                        // ADD DATASET INFO HERE TOO!
                        .datasetId(job.getDataset().getId())
                        .datasetFilename(job.getDataset().getOriginalFilename())
                        .build())
                .collect(Collectors.toList());

        return ResponseEntity.ok(responses);
    }

    /**
     * Get jobs by dataset
     */
    @GetMapping("/dataset/{datasetId}")
    public ResponseEntity<List<JobStatusResponse>> getJobsByDataset(@PathVariable Long datasetId) {
        log.info("Get jobs by dataset request: datasetId={}", datasetId);

        List<ForecastJob> jobs = jobService.getJobsByDataset(datasetId);
        
        List<JobStatusResponse> responses = jobs.stream()
                .map(job -> JobStatusResponse.builder()
                        .jobId(job.getId())
                        .jobUuid(job.getJobId())
                        .datasetId(job.getDataset().getId())                          // ADD THIS
                        .datasetFilename(job.getDataset().getOriginalFilename())  
                        .modelType(job.getModelType())
                        .status(job.getStatus().name())
                        .progress(job.getProgress())
                        .statusMessage(job.getStatusMessage())
                        .createdAt(job.getCreatedAt())
                        // ADD DATASET INFO
                        .datasetId(job.getDataset().getId())
                        .datasetFilename(job.getDataset().getOriginalFilename())
                        .build())
                .collect(Collectors.toList());

        return ResponseEntity.ok(responses);
    }

    /**
     * Cancel job
     */
    @DeleteMapping("/{id}")
    public ResponseEntity<Void> cancelJob(@PathVariable Long id) {
        log.info("Cancel job request: id={}", id);
        
        try {
            jobService.cancelJob(id);
            return ResponseEntity.noContent().build();
        } catch (IllegalStateException e) {
            log.warn("Cannot cancel job: {}", e.getMessage());
            return ResponseEntity.status(HttpStatus.CONFLICT).build();
        }
    }
}