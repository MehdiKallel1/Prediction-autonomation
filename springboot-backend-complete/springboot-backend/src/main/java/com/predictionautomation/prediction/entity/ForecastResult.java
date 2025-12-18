package com.predictionautomation.prediction.entity;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

@Entity
@Table(name = "forecast_results")
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class ForecastResult {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @OneToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "job_id", nullable = false, unique = true)
    private ForecastJob job;

    // Metrics
    @Column(name = "rmse")
    private Double rmse;

    @Column(name = "mape")
    private Double mape;

    // Predictions (stored as JSON)
    @Column(name = "future_predictions", columnDefinition = "TEXT")
    private String futurePredictions; // JSON array of predictions

    @Column(name = "validation_results", columnDefinition = "TEXT")
    private String validationResults; // JSON array of validation data

    // Model details
    @Column(name = "model_path")
    private String modelPath; // Path to saved .pt model file

    @Column(name = "best_hyperparameters", columnDefinition = "TEXT")
    private String bestHyperparameters; // JSON of hyperparameters used

    @Column(name = "normalization_mean")
    private Double normalizationMean;

    @Column(name = "normalization_std")
    private Double normalizationStd;

    // Metadata
    @Column(name = "created_at", nullable = false)
    private LocalDateTime createdAt;

    @PrePersist
    protected void onCreate() {
        createdAt = LocalDateTime.now();
    }
}
