package com.predictionautomation.prediction.entity;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

@Entity
@Table(name = "forecast_jobs")
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class ForecastJob {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, unique = true)
    private String jobId; // UUID from Flask

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "dataset_id", nullable = false)
    private Dataset dataset;

    @Column(nullable = false)
    private String modelType; // lstm, tcn, tsmixer

    @Enumerated(EnumType.STRING)
    @Column(nullable = false)
    private JobStatus status; // PENDING, QUEUED, RUNNING, COMPLETED, FAILED, CANCELLED

    @Column(name = "flask_task_id")
    private String flaskTaskId; // Celery task ID

    @Column(name = "progress")
    private Integer progress; // 0-100

    @Column(name = "status_message", columnDefinition = "TEXT")
    private String statusMessage;

    @Column(name = "forecast_horizon")
    private Integer forecastHorizon;

    @Column(name = "val_steps")
    private Integer valSteps;

    @Column(name = "optimize_hyperparameters")
    private Boolean optimizeHyperparameters;

    @Column(name = "n_epochs")
    private Integer nEpochs;

    @Column(name = "batch_size")
    private Integer batchSize;

    @Column(name = "learning_rate")
    private Double learningRate;

    @Column(name = "created_at", nullable = false)
    private LocalDateTime createdAt;

    @Column(name = "started_at")
    private LocalDateTime startedAt;

    @Column(name = "completed_at")
    private LocalDateTime completedAt;

    @Column(name = "execution_time_seconds")
    private Integer executionTimeSeconds;

    @Column(name = "error_message", columnDefinition = "TEXT")
    private String errorMessage;

    @Column(name = "created_by")
    private String createdBy; // For future authentication

    @PrePersist
    protected void onCreate() {
        createdAt = LocalDateTime.now();
        if (status == null) {
            status = JobStatus.PENDING;
        }
        if (progress == null) {
            progress = 0;
        }
    }

    public enum JobStatus {
        PENDING,    // Created, not yet sent to Flask
        QUEUED,     // Sent to Flask, waiting for Celery
        RUNNING,    // Celery worker is processing
        COMPLETED,  // Training finished successfully
        FAILED,     // Training failed with error
        CANCELLED   // User cancelled the job
    }
}
