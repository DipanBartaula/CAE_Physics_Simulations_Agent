# core/job_scheduler.py
import threading
import time
import traceback
import uuid
from datetime import datetime
from enum import Enum
from typing import Optional, Dict, List
import queue

class JobStatus(Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"

class Job:
    def __init__(self, job_id: str, user_id: str, simulation_type: str, 
                 julia_file_path: str, priority: int = 1, metadata: dict = None):
        self.job_id = job_id
        self.user_id = user_id
        self.simulation_type = simulation_type
        self.julia_file_path = julia_file_path
        self.priority = priority
        self.metadata = metadata or {}
        self.status = JobStatus.PENDING
        self.created_at = datetime.now()
        self.started_at: Optional[datetime] = None
        self.completed_at: Optional[datetime] = None
        self.error_message: Optional[str] = None
        self.details: Optional[Dict] = None

class JobScheduler:
    def __init__(self, max_concurrent_jobs: int = 3, notification_agent=None):
        self.max_concurrent_jobs = max_concurrent_jobs
        self.notification_agent = notification_agent
        self.job_queue = queue.PriorityQueue()
        self.active_jobs: Dict[str, threading.Thread] = {}
        self.job_status: Dict[str, Job] = {}
        self.completed_jobs: Dict[str, Job] = {}
        self.lock = threading.Lock()
        self.running = False
        self.scheduler_thread: Optional[threading.Thread] = None

    def start(self) -> None:
        """Start the scheduler in a background thread"""
        if not self.running:
            self.running = True
            self.scheduler_thread = threading.Thread(
                target=self._scheduler_loop,
                daemon=True,
                name="JobScheduler"
            )
            self.scheduler_thread.start()

    def stop(self) -> None:
        """Stop the scheduler and clean up"""
        self.running = False
        if self.scheduler_thread:
            self.scheduler_thread.join(timeout=5.0)

    def submit_job(self, user_id: str, simulation_type: str, 
              julia_file_path: str, metadata: dict = None,
              priority: int = 1) -> str:
        """Submit a new job to the scheduler"""

        print("submitting job")
        job_id = str(uuid.uuid4())
        job = Job(
            job_id=job_id,
            user_id=user_id,
            simulation_type=simulation_type,
            julia_file_path=julia_file_path,
            priority=priority,
            metadata=metadata
        )
        print(job.julia_file_path)
        print(job.priority)
        print(job.user_id)
        print(job.simulation_type)
        print(job.metadata)
        with self.lock:
            self.job_status[job_id] = job
        
        # Add to priority queue (negative for max-heap behavior)
        self.job_queue.put((-priority, job_id))

        print("Added to job_queue")
        print(self.job_queue)
        
        # Notify if needed
        if self.notification_agent:
            self.notification_agent.send_notification(
                user_id,
                "Job Submitted",
                f"Job {job_id} has been queued with priority {priority}"
            )
    
        return job_id

    def _scheduler_loop(self) -> None:
        """Main scheduler loop that processes jobs"""
        while self.running:
            try:
                # Check if we can start more jobs
                with self.lock:
                    available_slots = self.max_concurrent_jobs - len(self.active_jobs)
                
                # Start new jobs if we have capacity
                while available_slots > 0 and not self.job_queue.empty():
                    _, job_id = self.job_queue.get()
                    
                    with self.lock:
                        if job_id not in self.job_status:
                            continue
                            
                        job = self.job_status[job_id]
                        
                        # Skip if job is already running or completed
                        if job.status != JobStatus.PENDING:
                            continue
                            
                        # Update job status
                        job.status = JobStatus.RUNNING
                        job.started_at = datetime.now()
                        
                        # Create and start executor thread
                        executor = threading.Thread(
                            target=self._execute_job,
                            args=(job,),
                            daemon=True,
                            name=f"JobExecutor-{job_id[:8]}"
                        )
                        
                        self.active_jobs[job_id] = executor
                        executor.start()
                        available_slots -= 1
                
                # Clean up completed jobs
                self._cleanup_completed_jobs()
                
                # Sleep to prevent busy waiting
                time.sleep(0.1)
                
            except Exception as e:
                print(f"Error in scheduler loop: {e}")
                time.sleep(1)  # Prevent tight loop on error

    def _execute_job(self, job: Job) -> None:
        """Execute a job in a separate thread"""
        try:
            # Update job status to RUNNING
            self.update_job_status(
                job.job_id,
                JobStatus.RUNNING.value,
                details={'started_at': datetime.now().isoformat()}
            )
            print("Job status updated")
            # Import JobExecutor here to avoid circular imports
            from agents.job_executor import JobExecutor
            executor = JobExecutor(self, self.notification_agent)
            
            # Execute the job
            executor.execute_simulation(
                julia_file_path=job.julia_file_path,
                job_id=job.job_id,
                user_id=job.user_id,
                metadata={
                    'simulation_type': job.simulation_type,
                    'priority': job.priority
                }
            )
            
        except Exception as e:
            error_msg = str(e)
            self.update_job_status(
                job.job_id,
                JobStatus.FAILED.value,
                error_message=error_msg,
                details={
                    'error': error_msg,
                    'traceback': traceback.format_exc()
                }
            )
            print("Job status updated")
            if self.notification_agent:
                self.notification_agent.send_notification(
                    job.user_id,
                    "Job Execution Error",
                    f"Failed to execute job {job.job_id}: {error_msg}"
                )   

    def _cleanup_completed_jobs(self) -> None:
        """Move completed jobs from active to completed"""
        with self.lock:
            completed_job_ids = [
                job_id for job_id, thread in list(self.active_jobs.items())
                if not thread.is_alive()
            ]
            
            for job_id in completed_job_ids:
                if job_id in self.job_status:
                    job = self.job_status[job_id]
                    if job.status in [JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED]:
                        self.completed_jobs[job_id] = job
                        del self.active_jobs[job_id]
                        del self.job_status[job_id]

    def get_job_status(self, job_id: str) -> Optional[str]:
        """Get the status of a job"""
        with self.lock:
            if job_id in self.job_status:
                return self.job_status[job_id].status.value
            elif job_id in self.completed_jobs:
                return self.completed_jobs[job_id].status.value
            return None

    def update_job_status(self, job_id: str, status: str, 
                         error_message: str = None, details: Dict = None) -> None:
        """Update the status of a job"""
        with self.lock:
            if job_id in self.job_status:
                job = self.job_status[job_id]
                job.status = JobStatus(status)
                
                if status == JobStatus.RUNNING.value and not job.started_at:
                    job.started_at = datetime.now()
                    
                if status in [JobStatus.COMPLETED.value, JobStatus.FAILED.value, JobStatus.CANCELLED.value]:
                    job.completed_at = datetime.now()
                
                if error_message:
                    job.error_message = error_message
                    
                if details is not None:
                    job.details = details

    def get_active_jobs(self) -> List[Dict]:
        """Get list of active jobs"""
        with self.lock:
            return [{
                'job_id': job.job_id,
                'user_id': job.user_id,
                'simulation_type': job.simulation_type,
                'status': job.status.value,
                'started_at': job.started_at.isoformat() if job.started_at else None,
                'priority': job.priority
            } for job in self.job_status.values()]

    def get_completed_jobs(self, limit: int = 100) -> List[Dict]:
        """Get list of completed jobs"""
        with self.lock:
            return [{
                'job_id': job.job_id,
                'user_id': job.user_id,
                'simulation_type': job.simulation_type,
                'status': job.status.value,
                'started_at': job.started_at.isoformat() if job.started_at else None,
                'completed_at': job.completed_at.isoformat() if job.completed_at else None,
                'error_message': job.error_message
            } for job in list(self.completed_jobs.values())[-limit:]]