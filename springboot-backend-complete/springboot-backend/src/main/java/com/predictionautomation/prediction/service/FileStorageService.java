package com.predictionautomation.prediction.service;

import lombok.extern.slf4j.Slf4j;
import org.apache.commons.io.FilenameUtils;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardCopyOption;
import java.util.UUID;

@Service
@Slf4j
public class FileStorageService {

    private final Path uploadDirectory;

    public FileStorageService(@Value("${app.upload.dir}") String uploadDir) {
        this.uploadDirectory = Paths.get(uploadDir).toAbsolutePath().normalize();
        try {
            Files.createDirectories(this.uploadDirectory);
            log.info("Upload directory created/verified: {}", this.uploadDirectory);
        } catch (IOException e) {
            throw new RuntimeException("Could not create upload directory", e);
        }
    }

    /**
     * Store uploaded file and return file metadata
     */
    public FileMetadata storeFile(MultipartFile file) {
        if (file.isEmpty()) {
            throw new IllegalArgumentException("Cannot store empty file");
        }

        String originalFilename = file.getOriginalFilename();
        if (originalFilename == null || originalFilename.isEmpty()) {
            throw new IllegalArgumentException("File must have a name");
        }

        // Validate file extension
        String extension = FilenameUtils.getExtension(originalFilename);
        if (!isValidFileType(extension)) {
            throw new IllegalArgumentException("Invalid file type. Only CSV and XLSX allowed");
        }

        try {
            // Generate unique file ID
            String fileId = UUID.randomUUID().toString();
            
            // Create subdirectory for this upload
            Path fileDirectory = this.uploadDirectory.resolve(fileId);
            Files.createDirectories(fileDirectory);

            // Generate unique filename
            String storedFilename = "data_" + fileId + "." + extension;
            Path targetLocation = fileDirectory.resolve(storedFilename);

            // Copy file
            Files.copy(file.getInputStream(), targetLocation, StandardCopyOption.REPLACE_EXISTING);

            log.info("File stored successfully: fileId={}, path={}", fileId, targetLocation);

            return FileMetadata.builder()
                    .fileId(fileId)
                    .originalFilename(originalFilename)
                    .storedFilePath(targetLocation.toString())
                    .fileSizeBytes(file.getSize())
                    .build();

        } catch (IOException e) {
            log.error("Failed to store file: {}", e.getMessage());
            throw new RuntimeException("Failed to store file", e);
        }
    }

    /**
     * Delete file by fileId
     */
    public void deleteFile(String fileId) {
        try {
            Path fileDirectory = this.uploadDirectory.resolve(fileId);
            if (Files.exists(fileDirectory)) {
                Files.walk(fileDirectory)
                        .sorted((a, b) -> -a.compareTo(b)) // Delete files before directories
                        .forEach(path -> {
                            try {
                                Files.delete(path);
                            } catch (IOException e) {
                                log.error("Failed to delete: {}", path, e);
                            }
                        });
                log.info("File deleted: fileId={}", fileId);
            }
        } catch (IOException e) {
            log.error("Failed to delete file: fileId={}", fileId, e);
            throw new RuntimeException("Failed to delete file", e);
        }
    }

    /**
     * Check if file exists
     */
    public boolean fileExists(String fileId) {
        Path fileDirectory = this.uploadDirectory.resolve(fileId);
        return Files.exists(fileDirectory);
    }

    /**
     * Get file path for fileId
     */
    public String getFilePath(String fileId) {
        Path fileDirectory = this.uploadDirectory.resolve(fileId);
        try {
            return Files.list(fileDirectory)
                    .filter(path -> path.getFileName().toString().startsWith("data_"))
                    .findFirst()
                    .map(Path::toString)
                    .orElseThrow(() -> new RuntimeException("File not found"));
        } catch (IOException e) {
            throw new RuntimeException("Error accessing file", e);
        }
    }

    private boolean isValidFileType(String extension) {
        return "csv".equalsIgnoreCase(extension) || 
               "xlsx".equalsIgnoreCase(extension);
    }

    @lombok.Data
    @lombok.Builder
    public static class FileMetadata {
        private String fileId;
        private String originalFilename;
        private String storedFilePath;
        private Long fileSizeBytes;
    }
}
