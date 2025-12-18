package com.predictionautomation.prediction.dto;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class JobStatusResponse {
    private Long jobId;
    private String jobUuid;
    private String datasetFilename;        // ← ADD THIS
    private Long datasetId;    
    private String modelType;
    private String status;
    private Integer progress;
    private String statusMessage;
    private LocalDateTime createdAt;
    private LocalDateTime startedAt;
    private LocalDateTime completedAt;
    private Integer executionTimeSeconds;
    private String errorMessage;
    
    // Result data (if completed)
    private ResultData result;

    @Data
    @Builder
    @NoArgsConstructor
    @AllArgsConstructor
    public static class ResultData {
        private Double rmse;
        private Double mape;
        private String futurePredictions; // JSON
        private String validationResults; // JSON
        private String bestHyperparameters; // JSON
    }
}
