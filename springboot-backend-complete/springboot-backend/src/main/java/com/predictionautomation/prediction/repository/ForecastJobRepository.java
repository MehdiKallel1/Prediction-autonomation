package com.predictionautomation.prediction.repository;

import com.predictionautomation.prediction.entity.ForecastJob;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.stereotype.Repository;

import java.util.List;
import java.util.Optional;

@Repository
public interface ForecastJobRepository extends JpaRepository<ForecastJob, Long> {
    
    Optional<ForecastJob> findByJobId(String jobId);
    
    Optional<ForecastJob> findByFlaskTaskId(String flaskTaskId);
    
    List<ForecastJob> findByStatus(ForecastJob.JobStatus status);
    
    List<ForecastJob> findByDatasetId(Long datasetId);
    
    // REPLACE THIS METHOD:
    @Query("SELECT j FROM ForecastJob j LEFT JOIN FETCH j.dataset ORDER BY j.createdAt DESC")
    List<ForecastJob> findAllByOrderByCreatedAtDesc();
    
    // ADD THIS METHOD:
    @Query("SELECT j FROM ForecastJob j LEFT JOIN FETCH j.dataset WHERE j.id = :id")
    Optional<ForecastJob> findByIdWithDataset(Long id);
}