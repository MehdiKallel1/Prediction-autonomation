package com.predictionautomation.prediction.dto;

import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class FlaskCallbackRequest {
    @JsonProperty("job_id")  // Flask sends job_id (snake_case)
    private String jobId;
    
    private String status; // RUNNING, COMPLETED, FAILED
    private Integer progress;
    private String message;
    
    @JsonProperty("results")  // Flask sends results (plural)
    private Object result; // Full result object when completed
}