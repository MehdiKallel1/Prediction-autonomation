package com.predictionautomation.prediction.entity;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

@Entity
@Table(name = "datasets")
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class Dataset {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, unique = true)
    private String fileId; // UUID for file identification

    @Column(nullable = false)
    private String originalFilename;

    @Column(nullable = false)
    private String storedFilePath; // Local path or Azure Blob URL

    @Column(nullable = false)
    private Long fileSizeBytes;

    @Column(nullable = false)
    private Integer rowCount;

    @Column(name = "target_column")
    private String targetColumn;

    @Column(name = "date_column")
    private String dateColumn;

    @Column(name = "frequency")
    private String frequency; // MS (Month Start), D (Daily), W (Weekly)

    @Column(name = "date_range_start")
    private LocalDateTime dateRangeStart;

    @Column(name = "date_range_end")
    private LocalDateTime dateRangeEnd;

    @Column(name = "uploaded_at", nullable = false)
    private LocalDateTime uploadedAt;

    @Column(name = "created_by")
    private String createdBy; // For future authentication

    @PrePersist
    protected void onCreate() {
        uploadedAt = LocalDateTime.now();
    }
}
