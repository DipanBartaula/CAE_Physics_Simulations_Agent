from utils.google_drive_client import GoogleDriveClient
from utils.s3_client import S3Client
import os

class CloudStorageManager:
    def __init__(self):
        """Initialize storage manager with available clients"""
        self.s3_available = self._check_s3_credentials()
        self.google_drive_available = self._check_google_drive_credentials()
        
        if not (self.s3_available or self.google_drive_available):
            raise ValueError("Neither AWS S3 nor Google Drive credentials are available")
        
        # Initialize the preferred client
        if self.s3_available:
            try:
                self.client = S3Client()
                self.storage_type = 'S3'
            except Exception as e:
                print(f"Warning: Failed to initialize S3 client ({str(e)}). Falling back to Google Drive.")
                self.client = GoogleDriveClient()
                self.storage_type = 'GoogleDrive'
        else:
            self.client = GoogleDriveClient()
            self.storage_type = 'GoogleDrive'
            
    def _check_s3_credentials(self):
        """Check if AWS S3 credentials are available"""
        required_vars = ['AWS_ACCESS_KEY_ID', 'AWS_SECRET_ACCESS_KEY', 'AWS_S3_BUCKET']
        return all(os.getenv(var) for var in required_vars)
    
    def _check_google_drive_credentials(self):
        """Check if Google Drive credentials are available"""
        return os.path.exists('credentials.json') or os.path.exists('token.pickle')
    
    def upload_file(self, file_path, file_name, metadata=None):
        """Upload file using the configured storage client"""
        if metadata is None:
            metadata = {}
            
        # Add storage type to metadata
        metadata['storage_type'] = self.storage_type
        
        try:
            result = self.client.upload_file(file_path, file_name, metadata)
            return result
        except Exception as e:
            # If S3 fails, try falling back to Google Drive
            if self.storage_type == 'S3' and self.google_drive_available:
                print(f"Warning: S3 upload failed ({str(e)}). Falling back to Google Drive.")
                self.client = GoogleDriveClient()
                self.storage_type = 'GoogleDrive'
                metadata['storage_type'] = self.storage_type
                return self.client.upload_file(file_path, file_name, metadata)
            else:
                raise