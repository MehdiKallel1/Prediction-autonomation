package com.predictionautomation.prediction.controller;

import com.predictionautomation.prediction.dto.FlaskCallbackRequest;
import com.predictionautomation.prediction.service.CallbackService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

@RestController
@RequestMapping("/api/ml")
@RequiredArgsConstructor
@Slf4j
public class CallbackController {

    private final CallbackService callbackService;

    @Value("${flask.ml.api-key:}")
    private String expectedApiKey;

    /**
     * Receive callback from Flask ML service
     */
    @PostMapping("/callback")
    public ResponseEntity<Map<String, String>> handleCallback(
            @RequestHeader(value = "X-API-Key", required = false) String apiKey,
            @RequestBody FlaskCallbackRequest callback
    ) {
        log.info("Callback received: jobId={}, status={}", 
                callback.getJobId(), callback.getStatus());

        // Validate API key if configured
        if (expectedApiKey != null && !expectedApiKey.isEmpty()) {
            if (apiKey == null || !apiKey.equals(expectedApiKey)) {
                log.warn("Invalid API key in callback request");
                return ResponseEntity.status(HttpStatus.UNAUTHORIZED)
                        .body(Map.of("error", "Invalid API key"));
            }
        }

        // Validate callback data
        if (!callbackService.isValidCallback(callback)) {
            log.warn("Invalid callback data received");
            return ResponseEntity.badRequest()
                    .body(Map.of("error", "Invalid callback data"));
        }

        try {
            callbackService.handleCallback(callback);
            return ResponseEntity.ok(Map.of("message", "Callback processed successfully"));

        } catch (Exception e) {
            log.error("Error processing callback: {}", e.getMessage(), e);
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                    .body(Map.of("error", "Failed to process callback: " + e.getMessage()));
        }
    }

    /**
     * Health check endpoint
     */
    @GetMapping("/health")
    public ResponseEntity<Map<String, String>> health() {
        return ResponseEntity.ok(Map.of(
                "status", "healthy",
                "service", "springboot-backend",
                "version", "1.0.0"
        ));
    }

    /**
     * Get available models
     */
    @GetMapping("/models/available")
    public ResponseEntity<Map<String, Object>> getAvailableModels() {
        log.info("Get available models request");
        
        return ResponseEntity.ok(Map.of(
                "models", new String[]{"lstm", "tcn", "tsmixer"},
                "descriptions", Map.of(
                        "lstm", "Long Short-Term Memory - Good all-around performance",
                        "tcn", "Temporal Convolutional Network - Fast training",
                        "tsmixer", "Temporal Fusion Transformer - Best accuracy, slower"
                )
        ));
    }
}