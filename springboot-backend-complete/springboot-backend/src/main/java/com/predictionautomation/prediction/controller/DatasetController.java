package com.predictionautomation.prediction.controller;

import com.predictionautomation.prediction.dto.FileUploadResponse;
import com.predictionautomation.prediction.entity.Dataset;
import com.predictionautomation.prediction.service.DatasetService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.util.List;

@RestController
@RequestMapping("/api/datasets")
@RequiredArgsConstructor
@Slf4j
public class DatasetController {

    private final DatasetService datasetService;

    /**
     * Upload CSV file
     */
    @PostMapping("/upload")
    public ResponseEntity<FileUploadResponse> uploadFile(
            @RequestParam("file") MultipartFile file,
            @RequestParam("targetColumn") String targetColumn,
            @RequestParam("dateColumn") String dateColumn
    ) {
        log.info("Upload request received: file={}, target={}, date={}", 
                file.getOriginalFilename(), targetColumn, dateColumn);

        try {
            Dataset dataset = datasetService.saveDataset(file, targetColumn, dateColumn);

            FileUploadResponse response = FileUploadResponse.builder()
                    .datasetId(dataset.getId())
                    .fileId(dataset.getFileId())
                    .originalFilename(dataset.getOriginalFilename())
                    .fileSizeBytes(dataset.getFileSizeBytes())
                    .message("File uploaded successfully")
                    .build();

            return ResponseEntity.ok(response);

        } catch (IllegalArgumentException e) {
            log.error("Validation error: {}", e.getMessage());
            return ResponseEntity.badRequest()
                    .body(FileUploadResponse.builder()
                            .message("Validation error: " + e.getMessage())
                            .build());
        } catch (Exception e) {
            log.error("Upload failed: {}", e.getMessage(), e);
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                    .body(FileUploadResponse.builder()
                            .message("Upload failed: " + e.getMessage())
                            .build());
        }
    }

    /**
     * Get dataset by ID
     */
    @GetMapping("/{id}")
    public ResponseEntity<Dataset> getDataset(@PathVariable Long id) {
        log.info("Get dataset request: id={}", id);
        Dataset dataset = datasetService.getDatasetById(id);
        return ResponseEntity.ok(dataset);
    }

    /**
     * Get all datasets
     */
    @GetMapping
    public ResponseEntity<List<Dataset>> getAllDatasets() {
        log.info("Get all datasets request");
        List<Dataset> datasets = datasetService.getAllDatasets();
        return ResponseEntity.ok(datasets);
    }

    /**
     * Delete dataset
     */
    @DeleteMapping("/{id}")
    public ResponseEntity<Void> deleteDataset(@PathVariable Long id) {
        log.info("Delete dataset request: id={}", id);
        datasetService.deleteDataset(id);
        return ResponseEntity.noContent().build();
    }
}
