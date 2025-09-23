from utils.webhook_client import WebhookClient
import json

class NotificationAgent:
    def __init__(self):
        self.webhook_client = WebhookClient()
    
    def send_completion_notification(self, user_id, job_id, download_link=None, 
                                   status="SUCCESS", error_message=None):
        """Send notification via webhook when simulation completes"""
        payload = {
            "user_id": user_id,
            "job_id": job_id,
            "status": status,
            "timestamp": self._get_timestamp(),
            "message": self._generate_message(status, job_id, download_link, error_message)
        }
        
        if download_link:
            payload["download_link"] = download_link
        
        if error_message:
            payload["error"] = error_message
        
        return self.webhook_client.send_notification(payload)
    
    def _generate_message(self, status, job_id, download_link, error_message):
        """Generate notification message based on status"""
        if status == "SUCCESS":
            return f"Simulation job {job_id} completed successfully! Download your results: {download_link}"
        elif status == "FAILED":
            return f"Simulation job {job_id} failed. Error: {error_message}"
        else:
            return f"Simulation job {job_id} status: {status}"
    
    def _get_timestamp(self):
        from datetime import datetime
        return datetime.now().isoformat()
