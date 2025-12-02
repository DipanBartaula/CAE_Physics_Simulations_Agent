from agents.simulation_planner import SimulationPlanner
from agents.code_generator import CodeGenerator
from core.job_scheduler import JobScheduler

class SimulationRunner:
    """Main class that orchestrates the simulation workflow"""
    
    def __init__(self, job_scheduler, webhook_url=None):
        """
        Initialize simulation runner with dependencies
        
        Args:
            job_scheduler: Shared job scheduler instance
            webhook_url: Optional webhook URL for notifications
        """
        self.planner = SimulationPlanner()
        self.code_generator = CodeGenerator()
        self.job_scheduler = job_scheduler
        self.webhook_url = webhook_url
    
    def run_simulation(self, user_request, user_id):
        """Complete simulation pipeline"""
        try:
            # Step 1: Plan simulation
            simulation_plan = self.planner.plan_simulation(user_request)
            
            # Step 2: Generate Julia code
            julia_file_path = self.code_generator.generate_julia_code(
                simulation_plan, user_request
            )
            
            # Step 3: Submit job to scheduler with all needed metadata

            print("Submitting job to scheduler")
            job_id = self.job_scheduler.submit_job(
                user_id=user_id,
                simulation_type="physics_simulation",
                julia_file_path=julia_file_path,
                metadata={
                    'simulation_plan': simulation_plan,
                    'user_request': user_request,
                    'webhook_url': self.webhook_url
                }
            )





            print("job submitted to scheduler",job_id)
            print(self.job_scheduler.job_queue)
            
            return {
                "job_id": job_id,
                "status": "queued",
                "message": "Job submitted to scheduler"
            }
            
        except Exception as e:
            return {
                "job_id": None,
                "status": "error",
                "message": f"Failed to start simulation: {str(e)}"
            }
    
    def get_job_status(self, job_id):
        """Get the current status of a job"""
        return self.job_scheduler.get_job_status(job_id)