from datetime import datetime
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
import os
import pickle

class GoogleDriveClient:
    def __init__(self):
        self.SCOPES = ['https://www.googleapis.com/auth/drive.file']
        self.service = self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Google Drive API using OAuth"""
        creds = None
        # The file token.pickle stores the user's access and refresh tokens
        if os.path.exists('token.pickle'):
            with open('token.pickle', 'rb') as token:
                creds = pickle.load(token)
                
        # If there are no (valid) credentials available, let the user log in.
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    'credentials.json', self.SCOPES)
                creds = flow.run_local_server(port=0)
            # Save the credentials for the next run
            with open('token.pickle', 'wb') as token:
                pickle.dump(creds, token)
        
        return build('drive', 'v3', credentials=creds)
    
    def upload_file(self, file_path, file_name, metadata=None):
        """Upload file to Google Drive with metadata"""
        from config.config import Config
        
        try:
            folder_id = Config.GOOGLE_DRIVE_FOLDER_ID
            
            # Prepare metadata
            file_metadata = {
                'name': file_name,
                'parents': [folder_id] if folder_id else [],
                'properties': metadata or {},  # Custom metadata
                'description': f"Physics simulation result - {datetime.now().isoformat()}"
            }
            
            media = MediaFileUpload(file_path, resumable=True)
            
            file = self.service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id,webViewLink,properties'
            ).execute()
            
            print(f"File uploaded successfully with ID: {file.get('id')}")
            result = {
                'file_id': file.get('id'),
                'web_link': file.get('webViewLink'),
                'properties': file.get('properties')
            }
            return result
            
        except Exception as e:
            print(f"Error uploading to Google Drive: {str(e)}")
            raise
    
    def get_shareable_link(self, file_id):
        """Get shareable link for uploaded file"""
        if not file_id or not isinstance(file_id, str):
            raise ValueError(f"Invalid file ID: {file_id}")
            
        try:
            # Make file publicly accessible
            self.service.permissions().create(
                fileId=file_id,
                body={'role': 'reader', 'type': 'anyone'},
                supportsAllDrives=True  # Required for shared drives
            ).execute()
            
            # Get the shareable link
            file = self.service.files().get(
                fileId=file_id,
                fields='webViewLink',
                supportsAllDrives=True  # Required for shared drives
            ).execute()
            
            if not file or 'webViewLink' not in file:
                raise ValueError(f"Failed to get web link for file: {file_id}")
                
            return file.get('webViewLink')
            
        except Exception as e:
            print(f"Error creating shareable link for file {file_id}: {str(e)}")
            raise