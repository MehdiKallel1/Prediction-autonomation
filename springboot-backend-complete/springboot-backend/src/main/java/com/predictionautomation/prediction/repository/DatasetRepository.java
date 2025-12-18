package com.predictionautomation.prediction.repository;

import com.predictionautomation.prediction.entity.Dataset;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.Optional;

@Repository
public interface DatasetRepository extends JpaRepository<Dataset, Long> {
    
    Optional<Dataset> findByFileId(String fileId);
    
    boolean existsByFileId(String fileId);
}
