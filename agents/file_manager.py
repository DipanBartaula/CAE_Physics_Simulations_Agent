import autogen
from utils.google_drive_client import GoogleDriveClient
import os
import glob
import zipfile
import tempfile

class FileManager:
    def __init__(self):
        self.drive_client = GoogleDriveClient()
    
    def upload_results(self, job_id):
        """Upload simulation results to Google Drive"""
        try:
            # Find all result files (assuming they're in current directory)
            result_files = []
            patterns = ['*.png', '*.csv', '*.txt', '*.pdf', '*.jld2']
            
            for pattern in patterns:
                result_files.extend(glob.glob(pattern))
            
            if not result_files:
                raise Exception("No result files found")
            
            # Create zip archive
            zip_path = self._create_results_zip(job_id, result_files)
            
            # Upload to Google Drive
            file_id = self.drive_client.upload_file(
                zip_path, 
                f"simulation_results_{job_id}.zip"
            )
            
            # Get shareable link
            download_link = self.drive_client.get_shareable_link(file_id)
            
            # Clean up temporary files
            os.unlink(zip_path)
            for file in result_files:
                try:
                    os.unlink(file)
                except:
                    pass
            
            return download_link
            
        except Exception as e:
            raise Exception(f"Failed to upload results: {str(e)}")
    
    def _create_results_zip(self, job_id, files):
        """Create zip archive of result files"""
        zip_path = f"results_{job_id}.zip"
        
        with zipfile.ZipFile(zip_path, 'w') as zipf:
            for file in files:
                zipf.write(file, os.path.basename(file))
        
        return zip_path
