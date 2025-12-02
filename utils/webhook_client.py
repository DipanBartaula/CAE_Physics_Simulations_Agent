import requests
import json
from config.config import Config

class WebhookClient:
    def __init__(self, webhook_url=None):
        self.webhook_url = webhook_url
    
    def send_notification(self, payload):
        """Send notification via webhook"""
        if not self.webhook_url:
            print("No webhook URL provided")
            return False
            
        try:
            headers = {
                'Content-Type': 'application/json'
            }
            
            response = requests.post(
                self.webhook_url,
                data=json.dumps(payload),
                headers=headers,
                timeout=30
            )
            
            response.raise_for_status()
            return True
            
        except requests.exceptions.RequestException as e:
            print(f"Webhook notification failed: {e}")
            return False