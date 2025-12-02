# test_job_system.py
import os
import time
import sys
from pathlib import Path

# Add the project root to the Python path
project_root = str(Path(__file__).parent.absolute())
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from core.job_scheduler import JobScheduler, JobStatus
from agents.job_executor import JobExecutor

class SimpleNotifier:
    def send_notification(self, user_id, title, message):
        print(f"\n[NOTIFICATION] {title}: {message}")
        return True

def main():
    # Configuration
    JULIA_SCRIPTS = [
        r"D:\physics_simulation_system\julia_templates\basic_physics.jl"
        # r"D:\physics_simulation_system\julia_templates\fluid_dynamics.jl",
        # r"D:\physics_simulation_system\julia_templates\quantum_mechanics.jl"
    ]
    
    # Initialize components
    print("Initializing job system...")
    scheduler = JobScheduler(max_concurrent_jobs=2)
    notifier = SimpleNotifier()
    executor = JobExecutor(scheduler, notifier)
    
    # Submit jobs to scheduler
    print("\n=== Submitting Jobs to Scheduler ===")
    job_ids = []
    for i, script_path in enumerate(JULIA_SCRIPTS, 1):
        script_path = Path(script_path)
        if not script_path.exists():
            print(f"Error: Script not found: {script_path}")
            continue
            
        job_id = scheduler.submit_job(
            user_id=f"user_{i}",
            simulation_type=f"sim_{script_path.stem}",
            julia_file_path=str(script_path),
            priority=i
        )
        job_ids.append(job_id)
        print(f"Submitted job {job_id} for {script_path.name} with priority {i}")
    
    # Monitor job progress
    print("\n=== Monitoring Jobs ===")
    print("Press Ctrl+C to stop monitoring\n")
    
    try:
        while True:
            active_jobs = 0
            print("\n" + "="*70)
            print(f"{'Job ID':<20} {'Status':<15} {'Type':<20} {'Priority':<10}")
            print("-"*70)
            
            # Check all jobs
            for job_id in job_ids:
                status = scheduler.get_job_status(job_id)
                job = None
                
                with scheduler.lock:
                    if job_id in scheduler.completed_jobs:
                        job = scheduler.completed_jobs[job_id]
                    elif job_id in scheduler.active_jobs:
                        job = scheduler.active_jobs[job_id]
                
                if job:
                    status_str = f"{status}"
                    if status not in [JobStatus.COMPLETED.value, JobStatus.FAILED.value, JobStatus.CANCELLED.value]:
                        active_jobs += 1
                    
                    # Get additional job details
                    details = []
                    if hasattr(job, 'start_time') and job.start_time:
                        details.append(f"Started: {time.ctime(job.start_time)}")
                    if hasattr(job, 'end_time') and job.end_time:
                        details.append(f"Ended: {time.ctime(job.end_time)}")
                    if hasattr(job, 'error_message') and job.error_message:
                        details.append(f"Error: {job.error_message[:50]}...")
                    
                    details_str = " | ".join(details)
                    print(f"{job_id:<20} {status_str:<15} {job.simulation_type:<20} {job.priority:<10}")
                    if details_str:
                        print(f"  {details_str}")
            
            if active_jobs == 0:
                print("\nAll jobs completed!")
                break
                
            print(f"\nActive jobs: {active_jobs} | Total jobs: {len(job_ids)}")
            time.sleep(2)
            
    except KeyboardInterrupt:
        print("\nMonitoring stopped by user")
    
    print("\n=== Test Complete ===")

if __name__ == "__main__":
    main()