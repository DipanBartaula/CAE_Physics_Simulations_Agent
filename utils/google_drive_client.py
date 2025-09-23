from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
import os

class GoogleDriveClient:
    def __init__(self):
        self.service = self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Google Drive API"""
        # You'll need to provide service account credentials
        credentials = Credentials.from_service_account_file(
            'service_account.json',  # Download from Google Cloud Console
            scopes=['https://www.googleapis.com/auth/drive.file']
        )
        return build('drive', 'v3', credentials=credentials)
    
    def upload_file(self, file_path, file_name):
        """Upload file to Google Drive"""
        file_metadata = {'name': file_name}
        media = MediaFileUpload(file_path, resumable=True)
        
        file = self.service.files().create(
            body=file_metadata,
            media_body=media,
            fields='id'
        ).execute()
        
        return file.get('id')
    
    def get_shareable_link(self, file_id):
        """Get shareable link for uploaded file"""
        # Make file publicly accessible
        self.service.permissions().create(
            fileId=file_id,
            body={'role': 'reader', 'type': 'anyone'}
        ).execute()
        
        # Get the shareable link
        file = self.service.files().get(fileId=file_id, fields='webViewLink').execute()
        return file.get('webViewLink')