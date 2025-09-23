import requests
import json
from config.config import Config

class WebhookClient:
    def __init__(self):
        self.webhook_url = Config.WEBHOOK_URL
    
    def send_notification(self, payload):
        """Send notification via webhook"""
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