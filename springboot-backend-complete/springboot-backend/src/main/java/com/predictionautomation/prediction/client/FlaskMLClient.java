package com.predictionautomation.prediction.client;


import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;
import org.springframework.web.reactive.function.client.WebClient;
import reactor.core.publisher.Mono;

import java.util.HashMap;
import java.util.Map;

@Component
@Slf4j
public class FlaskMLClient {

    private final WebClient webClient;

    public FlaskMLClient(
            WebClient.Builder webClientBuilder,
            @Value("${flask.ml.base-url}") String flaskBaseUrl
    ) {
        this.webClient = webClientBuilder.baseUrl(flaskBaseUrl).build();
        log.info("Flask ML Client initialized with base URL: {}", flaskBaseUrl);
    }

    /**
     * Upload file to Flask
     */
    public Mono<Map<String, Object>> uploadFile(String filePath) {
        Map<String, Object> request = new HashMap<>();
        request.put("file_path", filePath);
        
        return webClient.post()
                .uri("/api/ml/upload")
                .contentType(MediaType.APPLICATION_JSON)
                .bodyValue(request)
                .retrieve()
                .bodyToMono(new org.springframework.core.ParameterizedTypeReference<Map<String, Object>>() {})
                .doOnSuccess(response -> log.info("File uploaded to Flask: {}", response))
                .doOnError(error -> log.error("Error uploading file to Flask: {}", error.getMessage()));
    }

    /**
     * Start training job on Flask
     */
    public Mono<Map<String, Object>> startTraining(
            String jobId,
            String filePath,
            String modelType,
            Map<String, Object> config
    ) {
        Map<String, Object> request = new HashMap<>();
        request.put("job_id", jobId);
        request.put("file_path", filePath);
        request.put("model_type", modelType);
        request.put("config", config);

        log.info("Sending training request to Flask: jobId={}, modelType={}", jobId, modelType);

        return webClient.post()
                .uri("/api/ml/train")
                .contentType(MediaType.APPLICATION_JSON)
                .bodyValue(request)
                .retrieve()
                .bodyToMono(new org.springframework.core.ParameterizedTypeReference<Map<String, Object>>() {})
                .doOnSuccess(response -> log.info("Training started on Flask: {}", response))
                .doOnError(error -> log.error("Error starting training on Flask: {}", error.getMessage()));
    }

    /**
     * Check task status on Flask
     */
    public Mono<Map<String, Object>> getTaskStatus(String taskId) {
        return webClient.get()
                .uri("/api/ml/tasks/{taskId}/status", taskId)
                .retrieve()
                .bodyToMono(new org.springframework.core.ParameterizedTypeReference<Map<String, Object>>() {})
                .doOnError(error -> log.error("Error getting task status from Flask: {}", error.getMessage()));
    }

    /**
     * Health check
     */
    public Mono<Map<String, Object>> healthCheck() {
        return webClient.get()
                .uri("/api/ml/health")
                .retrieve()
                .bodyToMono(new org.springframework.core.ParameterizedTypeReference<Map<String, Object>>() {});
    }

    /**
     * Get available models
     */
    public Mono<Map<String, Object>> getAvailableModels() {
        return webClient.get()
                .uri("/api/ml/models/available")
                .retrieve()
                .bodyToMono(new org.springframework.core.ParameterizedTypeReference<Map<String, Object>>() {});
    }
}
