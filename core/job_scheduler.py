import threading
import time
import uuid
from datetime import datetime
from enum import Enum

class JobStatus(Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"

class Job:
    def __init__(self, job_id, user_id, simulation_type, julia_file_path, priority=1):
        self.job_id = job_id
        self.user_id = user_id
        self.simulation_type = simulation_type
        self.julia_file_path = julia_file_path
        self.priority = priority
        self.status = JobStatus.PENDING
        self.created_at = datetime.now()
        self.started_at = None
        self.completed_at = None
        self.error_message = None

class JobScheduler:
    def __init__(self, max_concurrent_jobs=3):
        self.max_concurrent_jobs = max_concurrent_jobs
        self.job_queue = []
        self.active_jobs = {}
        self.completed_jobs = {}
        self.lock = threading.Lock()
        self.running = True
        
        # Start scheduler thread
        self.scheduler_thread = threading.Thread(target=self._scheduler_loop)
        self.scheduler_thread.daemon = True
        self.scheduler_thread.start()
    
    def submit_job(self, user_id, simulation_type, julia_file_path, priority=1):
        """Submit a new simulation job"""
        job_id = str(uuid.uuid4())
        job = Job(job_id, user_id, simulation_type, julia_file_path, priority)
        
        with self.lock:
            self.job_queue.append(job)
            # Sort by priority (higher priority first)
            self.job_queue.sort(key=lambda x: x.priority, reverse=True)
        
        return job_id
    
    def update_job_status(self, job_id, status, error_message=None):
        """Update job status"""
        with self.lock:
            if job_id in self.active_jobs:
                job = self.active_jobs[job_id]
                job.status = JobStatus(status)
                
                if status == "RUNNING" and job.started_at is None:
                    job.started_at = datetime.now()
                
                if status in ["COMPLETED", "FAILED", "CANCELLED"]:
                    job.completed_at = datetime.now()
                    if error_message:
                        job.error_message = error_message
                    
                    # Move to completed jobs
                    self.completed_jobs[job_id] = self.active_jobs.pop(job_id)
    
    def get_job_status(self, job_id):
        """Get current status of a job"""
        with self.lock:
            if job_id in self.active_jobs:
                return self.active_jobs[job_id].status.value
            elif job_id in self.completed_jobs:
                return self.completed_jobs[job_id].status.value
            else:
                # Check queue
                for job in self.job_queue:
                    if job.job_id == job_id:
                        return job.status.value
        return None
    
    def _scheduler_loop(self):
        """Main scheduler loop"""
        while self.running:
            try:
                self._process_queue()
                time.sleep(1)  # Check every second
            except Exception as e:
                print(f"Scheduler error: {e}")
    
    def _process_queue(self):
        """Process job queue"""
        with self.lock:
            # Check if we can start new jobs
            available_slots = self.max_concurrent_jobs - len(self.active_jobs)
            
            if available_slots > 0 and self.job_queue:
                # Start next job
                job = self.job_queue.pop(0)
                self.active_jobs[job.job_id] = job
                
                # Job will be executed by JobExecutor
                return job
        return None
