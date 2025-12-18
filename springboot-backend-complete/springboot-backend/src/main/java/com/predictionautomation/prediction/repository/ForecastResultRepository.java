package com.predictionautomation.prediction.repository;

import com.predictionautomation.prediction.entity.ForecastResult;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.Optional;

@Repository
public interface ForecastResultRepository extends JpaRepository<ForecastResult, Long> {
    
    Optional<ForecastResult> findByJobId(Long jobId);
    
    boolean existsByJobId(Long jobId);
}
