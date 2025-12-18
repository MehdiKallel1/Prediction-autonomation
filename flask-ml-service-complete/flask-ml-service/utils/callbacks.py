import requests
import time
from typing import Optional, Dict, Any
from config import Config
from utils.logger import setup_logger

logger = setup_logger(__name__)


class SpringBootCallback:
    """Handle callbacks to Spring Boot backend"""
    
    def __init__(self, callback_url: Optional[str] = None):
        """
        Initialize callback handler
        
        Args:
            callback_url: Override default callback URL
        """
        self.callback_url = callback_url or Config.SPRING_BOOT_CALLBACK_URL
        self.api_key = Config.SPRING_BOOT_API_KEY
        self.max_retries = 3
        self.retry_delay = 2  # seconds
    
    def send_callback(self, 
                     job_id: str,
                     status: str,
                     progress: int = 0,
                     message: Optional[str] = None,
                     results: Optional[Dict[str, Any]] = None,
                     error: Optional[str] = None) -> bool:
        """
        Send callback to Spring Boot
        
        Args:
            job_id: Job identifier
            status: Job status (RUNNING, COMPLETED, FAILED)
            progress: Progress percentage (0-100)
            message: Status message
            results: Results dictionary (for COMPLETED status)
            error: Error message (for FAILED status)
        
        Returns:
            True if successful, False otherwise
        """
        payload = {
            "job_id": job_id,
            "status": status,
            "progress": progress,
            "timestamp": time.time()
        }
        
        if message:
            payload["message"] = message
        
        if results:
            payload["results"] = results
        
        if error:
            payload["error"] = error
        
        headers = {
            "Content-Type": "application/json",
            "X-API-Key": self.api_key
        }
        
        # Retry logic
        for attempt in range(self.max_retries):
            try:
                response = requests.post(
                    self.callback_url,
                    json=payload,
                    headers=headers,
                    timeout=10
                )
                
                if response.status_code == 200:
                    logger.info(f"Callback sent successfully for job {job_id}: {status}")
                    return True
                else:
                    logger.warning(f"Callback returned status {response.status_code}: {response.text}")
            
            except requests.exceptions.RequestException as e:
                logger.error(f"Callback attempt {attempt + 1} failed: {e}")
                
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
        
        logger.error(f"Failed to send callback after {self.max_retries} attempts")
        return False
    
    def send_progress(self, job_id: str, progress: int, message: str = ""):
        """
        Send progress update
        
        Args:
            job_id: Job identifier
            progress: Progress percentage
            message: Progress message
        """
        self.send_callback(
            job_id=job_id,
            status="RUNNING",
            progress=progress,
            message=message
        )
    
    def send_completion(self, job_id: str, results: Dict[str, Any]):
        """
        Send completion notification with results
        
        Args:
            job_id: Job identifier
            results: Results dictionary
        """
        self.send_callback(
            job_id=job_id,
            status="COMPLETED",
            progress=100,
            message="Training completed successfully",
            results=results
        )
    
    def send_failure(self, job_id: str, error: str):
        """
        Send failure notification
        
        Args:
            job_id: Job identifier
            error: Error message
        """
        self.send_callback(
            job_id=job_id,
            status="FAILED",
            progress=0,
            error=error
        )


# Singleton instance
callback_handler = SpringBootCallback()


# Convenience functions
def send_progress(job_id: str, progress: int, message: str = ""):
    """Send progress update to Spring Boot"""
    callback_handler.send_progress(job_id, progress, message)


def send_completion(job_id: str, results: Dict[str, Any]):
    """Send completion notification to Spring Boot"""
    callback_handler.send_completion(job_id, results)


def send_failure(job_id: str, error: str):
    """Send failure notification to Spring Boot"""
    callback_handler.send_failure(job_id, error)
