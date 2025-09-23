import autogen
from config.agents_config import get_llm_config, JOB_EXECUTOR_PROMPT
import subprocess
import threading
import time
from datetime import datetime

class JobExecutor:
    def __init__(self, job_scheduler, notification_agent):
        self.llm_config = get_llm_config()
        self.job_scheduler = job_scheduler
        self.notification_agent = notification_agent
        self.agent = autogen.AssistantAgent(
            name="JobExecutor",
            system_message=JOB_EXECUTOR_PROMPT,
            llm_config=self.llm_config,
        )
    
    def execute_simulation(self, julia_file_path, job_id, user_id):
        """Execute Julia simulation asynchronously"""
        def run_simulation():
            try:
                self.job_scheduler.update_job_status(job_id, "RUNNING")
                
                # Execute Julia script
                process = subprocess.Popen(
                    ['julia', julia_file_path],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True
                )
                
                stdout, stderr = process.communicate()
                
                if process.returncode == 0:
                    self.job_scheduler.update_job_status(job_id, "COMPLETED")
                    # Notify file manager to upload results
                    self._handle_success(job_id, user_id, stdout)
                else:
                    self.job_scheduler.update_job_status(job_id, "FAILED")
                    self._handle_error(job_id, user_id, stderr)
                    
            except Exception as e:
                self.job_scheduler.update_job_status(job_id, "FAILED")
                self._handle_error(job_id, user_id, str(e))
        
        # Start simulation in separate thread
        thread = threading.Thread(target=run_simulation)
        thread.start()
        
        return f"Simulation job {job_id} started successfully"
    
    def _handle_success(self, job_id, user_id, output):
        """Handle successful simulation completion"""
        from agents.file_manager import FileManager
        
        file_manager = FileManager()
        # Upload results and get download link
        download_link = file_manager.upload_results(job_id)
        
        # Send notification
        self.notification_agent.send_completion_notification(
            user_id, job_id, download_link, "SUCCESS"
        )
    
    def _handle_error(self, job_id, user_id, error_msg):
        """Handle simulation failure"""
        self.notification_agent.send_completion_notification(
            user_id, job_id, None, "FAILED", error_msg
        )
