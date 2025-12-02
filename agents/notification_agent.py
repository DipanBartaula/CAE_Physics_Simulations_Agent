from utils.webhook_client import WebhookClient
import json
from typing import Optional

class NotificationAgent:
    def __init__(self, webhook_url=None):
        self.webhook_client = WebhookClient(webhook_url)
    
    def send_notification(self, user_id: str, title: str, message: str, 
                         notification_type: str = "INFO", data: Optional[dict] = None) -> dict:
        """
        Send a general notification
        
        Args:
            user_id: ID of the user to notify
            title: Notification title
            message: Notification message
            notification_type: Type of notification (e.g., INFO, WARNING, ERROR)
            data: Additional data to include in the notification
            
        Returns:
            Response from the webhook client
        """
        payload = {
            "user_id": user_id,
            "title": title,
            "message": message,
            "type": notification_type,
            "timestamp": self._get_timestamp()
        }
        
        if data:
            payload.update(data)
            
        return self.webhook_client.send_notification(payload)
    
    def send_completion_notification(self, user_id: str, job_id: str, download_link: str = None, 
                                   status: str = "SUCCESS", error_message: str = None) -> dict:
        """
        Send a job completion notification
        
        Args:
            user_id: ID of the user who submitted the job
            job_id: ID of the job
            download_link: Link to download results (for successful jobs)
            status: Job status (SUCCESS, FAILED, etc.)
            error_message: Error message if the job failed
            
        Returns:
            Response from the webhook client
        """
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
        
        return self.send_notification(
            user_id=user_id,
            title=f"Job {status.title()}",
            message=payload["message"],
            notification_type=status,
            data={"job_id": job_id, "download_link": download_link}
        )
    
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
