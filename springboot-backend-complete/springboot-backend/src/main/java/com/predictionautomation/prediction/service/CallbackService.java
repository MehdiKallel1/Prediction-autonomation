package com.predictionautomation.prediction.service;

import com.predictionautomation.prediction.dto.FlaskCallbackRequest;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

import java.util.Map;

@Service
@RequiredArgsConstructor
@Slf4j
public class CallbackService {

    private final ForecastJobService jobService;

    /**
     * Handle callback from Flask ML service
     */
    public void handleCallback(FlaskCallbackRequest callback) {
        String jobId = callback.getJobId();
        String status = callback.getStatus();
        
        log.info("Received callback from Flask: jobId={}, status={}, progress={}", 
                jobId, status, callback.getProgress());

        try {
            switch (status.toUpperCase()) {
                case "RUNNING":
                    handleRunningCallback(callback);
                    break;
                    
                case "COMPLETED":
                    handleCompletedCallback(callback);
                    break;
                    
                case "FAILED":
                    handleFailedCallback(callback);
                    break;
                    
                default:
                    log.warn("Unknown callback status: {}", status);
            }
        } catch (Exception e) {
            log.error("Error handling callback for jobId={}: {}", jobId, e.getMessage(), e);
        }
    }

    /**
     * Handle RUNNING status callback
     */
    private void handleRunningCallback(FlaskCallbackRequest callback) {
        String jobId = callback.getJobId();
        Integer progress = callback.getProgress() != null ? callback.getProgress() : 0;
        String message = callback.getMessage() != null ? callback.getMessage() : "Training in progress...";
        
        jobService.updateJobProgress(jobId, progress, message);
        log.debug("Updated job progress: jobId={}, progress={}%", jobId, progress);
    }

    /**
     * Handle COMPLETED status callback
     */
    private void handleCompletedCallback(FlaskCallbackRequest callback) {
        String jobId = callback.getJobId();
        Object result = callback.getResult();
        
        if (result == null) {
            log.error("Received COMPLETED callback without result data: jobId={}", jobId);
            jobService.updateJobFailed(jobId, "Completed but no result data received");
            return;
        }
        
        if (!(result instanceof Map)) {
            log.error("Invalid result data type: jobId={}, type={}", 
                    jobId, result.getClass().getName());
            jobService.updateJobFailed(jobId, "Invalid result data format");
            return;
        }
        
        @SuppressWarnings("unchecked")
        Map<String, Object> resultData = (Map<String, Object>) result;
        
        jobService.completeJob(jobId, resultData);
        log.info("Job completed successfully: jobId={}", jobId);
    }

    /**
     * Handle FAILED status callback
     */
    private void handleFailedCallback(FlaskCallbackRequest callback) {
        String jobId = callback.getJobId();
        String errorMessage = callback.getMessage() != null 
                ? callback.getMessage() 
                : "Training failed without error message";
        
        jobService.updateJobFailed(jobId, errorMessage);
        log.error("Job failed: jobId={}, error={}", jobId, errorMessage);
    }

    /**
     * Validate callback data
     */
    public boolean isValidCallback(FlaskCallbackRequest callback) {
        if (callback == null) {
            log.warn("Received null callback");
            return false;
        }
        
        if (callback.getJobId() == null || callback.getJobId().isEmpty()) {
            log.warn("Received callback without jobId");
            return false;
        }
        
        if (callback.getStatus() == null || callback.getStatus().isEmpty()) {
            log.warn("Received callback without status: jobId={}", callback.getJobId());
            return false;
        }
        
        return true;
    }
}
