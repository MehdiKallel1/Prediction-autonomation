package com.predictionautomation.prediction.service;

import com.predictionautomation.prediction.entity.Dataset;
import com.predictionautomation.prediction.exception.ResourceNotFoundException;
import com.predictionautomation.prediction.repository.DatasetRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.apache.commons.io.FilenameUtils;
import java.time.YearMonth;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.multipart.MultipartFile;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.time.format.DateTimeParseException;
import java.util.ArrayList;
import java.util.List;

@Service
@RequiredArgsConstructor
@Slf4j
public class DatasetService {

    private final DatasetRepository datasetRepository;
    private final FileStorageService fileStorageService;

    /**
     * Save dataset with file upload and metadata extraction
     */
    @Transactional
    public Dataset saveDataset(
            MultipartFile file,
            String targetColumn,
            String dateColumn
    ) {
        log.info("Saving dataset: file={}, target={}, date={}", 
                file.getOriginalFilename(), targetColumn, dateColumn);

        // Store file
        FileStorageService.FileMetadata fileMetadata = fileStorageService.storeFile(file);

        // Analyze CSV to extract metadata
        DatasetMetadata metadata = analyzeCSV(fileMetadata.getStoredFilePath(), targetColumn, dateColumn);

        // Create dataset entity
        Dataset dataset = Dataset.builder()
                .fileId(fileMetadata.getFileId())
                .originalFilename(fileMetadata.getOriginalFilename())
                .storedFilePath(fileMetadata.getStoredFilePath())
                .fileSizeBytes(fileMetadata.getFileSizeBytes())
                .rowCount(metadata.getRowCount())
                .targetColumn(targetColumn)
                .dateColumn(dateColumn)
                .frequency(metadata.getFrequency())
                .dateRangeStart(metadata.getDateRangeStart())
                .dateRangeEnd(metadata.getDateRangeEnd())
                .build();

        Dataset savedDataset = datasetRepository.save(dataset);
        log.info("Dataset saved successfully: id={}, fileId={}", 
                savedDataset.getId(), savedDataset.getFileId());

        return savedDataset;
    }

    /**
     * Get dataset by ID
     */
    public Dataset getDatasetById(Long id) {
        return datasetRepository.findById(id)
                .orElseThrow(() -> new ResourceNotFoundException("Dataset not found with id: " + id));
    }

    /**
     * Get dataset by file ID
     */
    public Dataset getDatasetByFileId(String fileId) {
        return datasetRepository.findByFileId(fileId)
                .orElseThrow(() -> new ResourceNotFoundException("Dataset not found with fileId: " + fileId));
    }

    /**
     * Get all datasets
     */
    public List<Dataset> getAllDatasets() {
        return datasetRepository.findAll();
    }

    /**
     * Delete dataset and associated file
     */
    @Transactional
    public void deleteDataset(Long id) {
        Dataset dataset = getDatasetById(id);
        
        // Delete file
        fileStorageService.deleteFile(dataset.getFileId());
        
        // Delete database record
        datasetRepository.delete(dataset);
        
        log.info("Dataset deleted: id={}, fileId={}", id, dataset.getFileId());
    }

    /**
     * Check if dataset exists
     */
    public boolean existsById(Long id) {
        return datasetRepository.existsById(id);
    }

    /**
     * Analyze CSV file to extract metadata
     */
    private DatasetMetadata analyzeCSV(String filePath, String targetColumn, String dateColumn) {
        log.info("Analyzing CSV file: {}", filePath);

        // Try multiple encodings
        String[] encodings = {"UTF-8", "ISO-8859-1", "Windows-1252"};
        Exception lastException = null;
        
        for (String encoding : encodings) {
            try {
                return analyzeCSVWithEncoding(filePath, targetColumn, dateColumn, encoding);
            } catch (Exception e) {
                log.debug("Failed with encoding {}: {}", encoding, e.getMessage());
                lastException = e;
            }
        }
        
        // If all encodings failed, throw the last exception
        log.error("Failed to analyze CSV with all encodings");
        throw new RuntimeException("Failed to analyze CSV file: " + lastException.getMessage(), lastException);
    }
    
    /**
     * Analyze CSV with specific encoding
     */
    private DatasetMetadata analyzeCSVWithEncoding(String filePath, String targetColumn, String dateColumn, String encoding) throws Exception {
        log.debug("Trying to analyze CSV with encoding: {}", encoding);
        
        try (BufferedReader reader = new BufferedReader(
                new InputStreamReader(new java.io.FileInputStream(filePath), encoding))) {

            // Read header
            String headerLine = reader.readLine();
            if (headerLine == null) {
                throw new IllegalArgumentException("CSV file is empty");
            }

            // Handle different delimiters and clean header
            String delimiter = headerLine.contains(";") ? ";" : ",";
            String[] headers = headerLine.split(delimiter);
            
            // Clean headers (remove BOM, quotes, trim)
            for (int i = 0; i < headers.length; i++) {
                headers[i] = headers[i].trim()
                    .replace("\uFEFF", "") // Remove UTF-8 BOM
                    .replace("\ufeff", "") // Remove UTF-16 BOM
                    .replace("\"", "")      // Remove quotes
                    .trim();
            }

            log.debug("CSV Headers found (encoding {}): {}", encoding, String.join(", ", headers));

            int targetColIndex = findColumnIndex(headers, targetColumn);
            int dateColIndex = findColumnIndex(headers, dateColumn);

            if (targetColIndex == -1) {
                log.error("Target column '{}' not found. Available columns: {}", 
                    targetColumn, String.join(", ", headers));
                throw new IllegalArgumentException("Target column not found: " + targetColumn + 
                    ". Available: " + String.join(", ", headers));
            }
            if (dateColIndex == -1) {
                log.error("Date column '{}' not found. Available columns: {}", 
                    dateColumn, String.join(", ", headers));
                throw new IllegalArgumentException("Date column not found: " + dateColumn + 
                    ". Available: " + String.join(", ", headers));
            }

            log.debug("Found target column at index: {}, date column at index: {}", 
                targetColIndex, dateColIndex);

            // Read data rows
            List<LocalDateTime> dates = new ArrayList<>();
            int rowCount = 0;
            int lineNumber = 1;
            String line;

            while ((line = reader.readLine()) != null) {
                lineNumber++;
                if (line.trim().isEmpty()) {
                    continue; // Skip empty lines
                }
                
                String[] values = line.split(delimiter);
                if (values.length > dateColIndex && values.length > targetColIndex) {
                    String dateStr = values[dateColIndex].trim().replace("\"", "");
                    LocalDateTime date = parseDate(dateStr);
                    if (date != null) {
                        dates.add(date);
                        rowCount++;
                    } else {
                        log.warn("Could not parse date at line {}: {}", lineNumber, dateStr);
                    }
                }
            }

            if (dates.isEmpty()) {
                throw new IllegalArgumentException("No valid date values found in file");
            }

            log.info("Successfully analyzed CSV with encoding {}: {} rows, {} dates parsed", 
                encoding, rowCount, dates.size());

            // Determine frequency
            String frequency = determineFrequency(dates);

            return DatasetMetadata.builder()
                    .rowCount(rowCount)
                    .frequency(frequency)
                    .dateRangeStart(dates.get(0))
                    .dateRangeEnd(dates.get(dates.size() - 1))
                    .build();
        }
    }

    /**
     * Find column index by name (case-insensitive)
     */
    private int findColumnIndex(String[] headers, String columnName) {
        for (int i = 0; i < headers.length; i++) {
            if (headers[i].trim().equalsIgnoreCase(columnName)) {
                return i;
            }
        }
        return -1;
    }

    /**
     * Parse date string with multiple formats
     */
    private LocalDateTime parseDate(String dateStr) {
        if (dateStr == null || dateStr.trim().isEmpty()) {
            return null;
        }
        
        dateStr = dateStr.trim();
        
        // FIRST: Try year-month formats (yyyy-MM or yyyy/MM)
        // These need special handling - we'll set day to 1
        String[] yearMonthPatterns = {
                "yyyy-MM",            // 2023-08
                "yyyy/MM"             // 2023/08
        };
        
        for (String pattern : yearMonthPatterns) {
            try {
                DateTimeFormatter formatter = DateTimeFormatter.ofPattern(pattern);
                YearMonth yearMonth = YearMonth.parse(dateStr, formatter);
                // Convert YearMonth to LocalDateTime (first day of month at midnight)
                return yearMonth.atDay(1).atStartOfDay();
            } catch (DateTimeParseException e) {
                // Try next pattern
            }
        }
        
        // THEN: Try full date formats
        String[] patterns = {
                "M/d/yyyy",           // 1/1/2020 (single digits)
                "MM/dd/yyyy",         // 01/01/2020 (double digits)
                "d/M/yyyy",           // 1/1/2020 (day first)
                "dd/MM/yyyy",         // 01/01/2020 (day first)
                "yyyy-MM-dd",         // 2020-01-01
                "yyyy/MM/dd",         // 2020/01/01
                "M-d-yyyy",           // 1-1-2020
                "MM-dd-yyyy",         // 01-01-2020
                "d-M-yyyy",           // 1-1-2020 (day first)
                "dd-MM-yyyy"          // 01-01-2020 (day first)
        };
        
        for (String pattern : patterns) {
            try {
                DateTimeFormatter formatter = DateTimeFormatter.ofPattern(pattern);
                return LocalDateTime.parse(dateStr + " 00:00:00", 
                        DateTimeFormatter.ofPattern(pattern + " HH:mm:ss"));
            } catch (DateTimeParseException e) {
                // Try next pattern
            }
        }
        
        // Try with time included
        String[] patternsWithTime = {
                "M/d/yyyy HH:mm:ss",
                "MM/dd/yyyy HH:mm:ss",
                "yyyy-MM-dd HH:mm:ss",
                "yyyy/MM/dd HH:mm:ss",
                "yyyy-MM-dd'T'HH:mm:ss"
        };
        
        for (String pattern : patternsWithTime) {
            try {
                DateTimeFormatter formatter = DateTimeFormatter.ofPattern(pattern);
                return LocalDateTime.parse(dateStr, formatter);
            } catch (DateTimeParseException e) {
                // Try next pattern
            }
        }
        
        log.warn("Could not parse date with any known format: '{}'", dateStr);
        return null;
    }
        
    /**
     * Determine frequency from date intervals
     */
    private String determineFrequency(List<LocalDateTime> dates) {
        if (dates.size() < 2) {
            return "UNKNOWN";
        }

        long avgDaysDiff = 0;
        for (int i = 1; i < Math.min(dates.size(), 10); i++) {
            long days = java.time.Duration.between(dates.get(i - 1), dates.get(i)).toDays();
            avgDaysDiff += days;
        }
        avgDaysDiff /= Math.min(dates.size() - 1, 9);

        if (avgDaysDiff <= 1) {
            return "D"; // Daily
        } else if (avgDaysDiff >= 6 && avgDaysDiff <= 8) {
            return "W"; // Weekly
        } else if (avgDaysDiff >= 28 && avgDaysDiff <= 31) {
            return "MS"; // Month Start
        } else if (avgDaysDiff >= 365) {
            return "Y"; // Yearly
        }

        return "UNKNOWN";
    }

    @lombok.Data
    @lombok.Builder
    private static class DatasetMetadata {
        private Integer rowCount;
        private String frequency;
        private LocalDateTime dateRangeStart;
        private LocalDateTime dateRangeEnd;
    }
}
