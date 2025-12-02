import autogen
from utils.cloud_storage_manager import CloudStorageManager
import os
import glob
import zipfile
import tempfile
import shutil
from datetime import datetime

class FileManager:
    def __init__(self):
        self.storage_client = CloudStorageManager()
    
    def upload_results(self, job_id, metadata=None, code_generator=None):
        """
        Upload simulation results to Google Drive with metadata
        
        Args:
            job_id: ID of the job
            metadata: Additional metadata for the upload
            code_generator: Optional CodeGenerator instance for cleaning up temporary files
            
        Returns:
            str: Download link for the uploaded results
        """
        if metadata is None:
            metadata = {}
            
        download_link = None
        zip_path = None
        original_dir = os.getcwd()
        job_work_dir = None
        
        try:
            # Get the job-specific working directory
            from config.config import Config
            job_work_dir = os.path.join(Config.WORK_DIR, f"job_{job_id}")
            
            # Find all result files in the job directory
            result_files = []
            patterns = ['*.mp4', '*.png', '*.csv', '*.txt', '*.pdf', '*.jld2']
            
            # Change to job working directory
            os.chdir(job_work_dir)
            
            for pattern in patterns:
                result_files.extend(glob.glob(pattern))
            
            if not result_files:
                raise Exception("No result files found")
            
            # Create zip archive
            zip_path = self._create_results_zip(job_id, result_files)
            
            # Prepare metadata
            metadata.update({
                'job_id': job_id,
                'upload_timestamp': str(datetime.now().isoformat()),
                'file_count': len(result_files),
                'file_types': list(set(os.path.splitext(f)[1] for f in result_files))
            })
            
            # Upload to configured storage
            upload_result = self.storage_client.upload_file(
                zip_path, 
                f"simulation_results_{job_id}.zip",
                metadata=metadata
            )
            
            # Get shareable link
            download_link = upload_result['web_link']
            
            # Clean up the zip file
            if zip_path and os.path.exists(zip_path):
                os.unlink(zip_path)
            
            # Clean up individual result files
            for file in result_files:
                try:
                    if os.path.exists(file):
                        os.unlink(file)
                except Exception as e:
                    print(f"Warning: Could not delete {file}: {e}")
            
            return download_link
            
        except Exception as e:
            # If there was an error, keep the files for debugging
            print(f"Error during upload: {str(e)}")
            if zip_path and os.path.exists(zip_path):
                print(f"Temporary zip file kept at: {zip_path}")
            raise Exception(f"Failed to upload results: {str(e)}")
            
        finally:
            # Always clean up the work directory and temp files
            try:
                # Change back to original directory before cleanup
                os.chdir(original_dir)
                
                # Clean up work directory if it exists
                if job_work_dir and os.path.exists(job_work_dir):
                    shutil.rmtree(job_work_dir, ignore_errors=True) 
                
                # Clean up temporary files from code generator if provided
                if code_generator and hasattr(code_generator, 'cleanup_temp_files'):
                    code_generator.cleanup_temp_files()
                    
            except Exception as e:
                print(f"Warning: Error during cleanup: {e}")
    
    def _create_results_zip(self, job_id, files):
        """Create zip archive of result files"""
        zip_path = f"results_{job_id}.zip"
        
        with zipfile.ZipFile(zip_path, 'w') as zipf:
            for file in files:
                zipf.write(file, os.path.basename(file))
        
        return zip_path
