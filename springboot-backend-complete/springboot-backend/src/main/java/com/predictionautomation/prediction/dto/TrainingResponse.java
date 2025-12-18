package com.predictionautomation.prediction.dto;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class TrainingResponse {
    private Long jobId;
    private String jobUuid;
    private String status;
    private String message;
    private String flaskTaskId;
}
