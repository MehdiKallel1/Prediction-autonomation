package com.predictionautomation.prediction.dto;

import jakarta.validation.constraints.*;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class TrainingRequest {

    @NotNull(message = "Dataset ID is required")
    private Long datasetId;

    @NotBlank(message = "Model type is required")
    @Pattern(regexp = "lstm|tcn|tsmixer", message = "Model type must be lstm, tcn, or tsmixer")
    private String modelType;

    @NotBlank(message = "Target column is required")
    private String targetColumn;

    @NotBlank(message = "Date column is required")
    private String dateColumn;

    @Min(value = 1, message = "Forecast horizon must be at least 1")
    @Max(value = 100, message = "Forecast horizon cannot exceed 100")
    private Integer forecastHorizon = 12;

    @Min(value = 1, message = "Validation steps must be at least 1")
    @Max(value = 50, message = "Validation steps cannot exceed 50")
    private Integer valSteps = 8;

    private Boolean optimizeHyperparameters = false;

    // NEW FIELD: Optimization mode (fast or complete)
    @Pattern(regexp = "fast|complete", message = "Optimization mode must be 'fast' or 'complete'")
    private String optimizationMode = "complete";  // Default to complete GridSearch

    @Min(value = 10, message = "Number of trials must be at least 10")
    @Max(value = 600, message = "Number of trials cannot exceed 200")
    private Integer nTrials = 50;  // Used only for fast mode

    @Min(value = 10, message = "Epochs must be at least 10")
    @Max(value = 200, message = "Epochs cannot exceed 200")
    private Integer nEpochs = 40;

    @Min(value = 8, message = "Batch size must be at least 8")
    @Max(value = 128, message = "Batch size cannot exceed 128")
    private Integer batchSize = 32;

    @DecimalMin(value = "0.0001", message = "Learning rate must be at least 0.0001")
    @DecimalMax(value = "0.1", message = "Learning rate cannot exceed 0.1")
    private Double learningRate = 0.001;
}