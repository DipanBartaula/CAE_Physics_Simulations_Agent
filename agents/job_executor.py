# agents/job_executor.py
import os
import json
import traceback
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional
from utils.julia_script_runner import JuliaScriptRunner

class JobExecutor:
    def __init__(self, job_scheduler, notification_agent=None):
        self.job_scheduler = job_scheduler
        self.notification_agent = notification_agent
        self.project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.julia_runner = JuliaScriptRunner()
        
    def _prepare_script(self, script_path: str, job_work_dir: str) -> str:
        """Prepare the script for execution by copying it to the working directory"""
        print(f"[DEBUG] Preparing script from: {script_path}")
        print(f"[DEBUG] Destination directory: {job_work_dir}")
        
        try:
            # Check if source file exists
            if not os.path.exists(script_path):
                raise FileNotFoundError(f"Source file does not exist: {script_path}")
                
            script_name = os.path.basename(script_path)
            work_script_path = os.path.join(job_work_dir, script_name)
            
            # Ensure the directory exists
            print(f"[DEBUG] Creating directory: {job_work_dir}")
            os.makedirs(job_work_dir, exist_ok=True)
            print(f"[DEBUG] Directory created/verified: {os.path.exists(job_work_dir)}")
            
            # Copy the script
            print("[DEBUG] Attempting to copy script...")
            with open(script_path, 'r', encoding='utf-8') as src:
                content = src.read()
                print(f"[DEBUG] Read {len(content)} characters from source file")
                with open(work_script_path, 'w', encoding='utf-8') as dst:
                    dst.write(content)
                    print(f"[DEBUG] Wrote to destination: {work_script_path}")

            # Verify the copy was successful
            if not os.path.exists(work_script_path):
                raise RuntimeError(f"Failed to create script at {work_script_path}")
                
            print(f"[DEBUG] Script prepared at: {work_script_path}")
            return work_script_path


        except Exception as e:
            error_msg = f"Failed to prepare script: {str(e)}"
            if self.notification_agent:
                self.notification_agent.send_completion_notification(
                    user_id="system",
                    job_id="unknown",
                    status="FAILED",
                    error_message=error_msg
                )
            raise RuntimeError(error_msg) from e

    def execute_simulation(self, julia_file_path: str, job_id: str, 
                         user_id: str = None, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Execute Julia simulation using the standardized script runner
        
        Args:
            julia_file_path: Path to the Julia script to execute
            job_id: Unique identifier for the job
            user_id: ID of the user who submitted the job
            metadata: Additional metadata for the job
            
        Returns:
            Dictionary with job status and results
        """
        if user_id is None:
            user_id = "unknown_user"
        def run_simulation():
            try:
                # Create job-specific working directory
                from config.config import Config
                job_work_dir = os.path.join(Config.WORK_DIR, f"job_{job_id}")
                
                # Prepare the script in the working directory
                work_script_path = self._prepare_script(julia_file_path, job_work_dir)
                

                print("Script prepared inside run_simulation")
                # Verify the script file exists and has content
                if not os.path.exists(work_script_path):
                    raise FileNotFoundError(f"Script file not found: {work_script_path}")
                
                # Extract parameters from metadata
                parameters = metadata.get('parameters', {}) if metadata else {}
                
                # Run the script using the standardized runner
                result = self.julia_runner.run_script(work_script_path, parameters)
                
                # Handle the result
                # if result['success']:
                #     self.job_scheduler.update_job_status(
                #         job_id, 
                #         "COMPLETED",
                #         details={
                #             'output': result.get('stdout', ''),
                #             'run_directory': result.get('run_directory', ''),
                #             'execution_time': result.get('execution_time', 0)
                #         }
                #     )
                #     if self.notification_agent:
                #         self.notification_agent.send_completion_notification(
                #             user_id=user_id,
                #             job_id=job_id,
                #             status="SUCCESS",
                #             download_link=result.get('output_path', '')
                #         )
                # else:
                #     error_msg = result.get('stderr', 'Unknown error')
                #     self.job_scheduler.update_job_status(
                #         job_id, 
                #         "FAILED", 
                #         error_msg=error_msg,
                #         details={
                #             'error': result.get('error'),
                #             'stdout': result.get('stdout'),
                #             'stderr': error_msg,
                #             'run_directory': result.get('run_directory')
                    # )
            
            except Exception as exception:
                error_msg = f"Unexpected error: {str(exception)}"
                self.job_scheduler.update_job_status(
                    job_id, 
                    "FAILED", 
                    error_message=error_msg,
                    details={
                        'error': str(exception),
                        'traceback': traceback.format_exc()
                    }
                )
                if self.notification_agent:
                    self.notification_agent.send_notification(
                        user_id,
                        "Simulation Error",
                        f"Job {job_id} encountered an error: {error_msg}"
                    )
        
        # Start the simulation in a new thread
        import threading
        thread = threading.Thread(
            target=run_simulation,
            name=f"Job-{job_id[:8]}",
            daemon=True
        )
        thread.start()
        
        return {
            "status": "started", 
            "job_id": job_id,
            "message": "Simulation job has been queued and will be executed shortly."
        }