package com.predictionautomation.prediction.dto;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class FileUploadResponse {
    private Long datasetId;
    private String fileId;
    private String originalFilename;
    private Long fileSizeBytes;
    private String message;
}
