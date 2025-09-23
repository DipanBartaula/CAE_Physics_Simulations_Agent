from agents.simulation_planner import SimulationPlanner
from agents.code_generator import CodeGenerator
from agents.job_executor import JobExecutor
from agents.notification_agent import NotificationAgent
from core.job_scheduler import JobScheduler

class SimulationRunner:
    def __init__(self):
        self.job_scheduler = JobScheduler()
        self.notification_agent = NotificationAgent()
        
        self.planner = SimulationPlanner()
        self.code_generator = CodeGenerator()
        self.job_executor = JobExecutor(self.job_scheduler, self.notification_agent)
    
    def run_simulation(self, user_request, user_id):
        """Complete simulation pipeline"""
        try:
            # Step 1: Plan simulation
            print("Planning simulation...")
            simulation_plan = self.planner.plan_simulation(user_request)
            
            # Step 2: Generate Julia code
            print("Generating Julia code...")
            julia_file_path = self.code_generator.generate_julia_code(
                simulation_plan, user_request
            )
            
            # Step 3: Submit job to scheduler
            print("Submitting job to scheduler...")
            job_id = self.job_scheduler.submit_job(
                user_id, "physics_simulation", julia_file_path
            )
            
            # Step 4: Execute job
            print("Starting job execution...")
            execution_result = self.job_executor.execute_simulation(
                julia_file_path, job_id, user_id
            )
            
            return {
                "job_id": job_id,
                "status": "submitted",
                "message": execution_result
            }
            
        except Exception as e:
            return {
                "job_id": None,
                "status": "error",
                "message": f"Failed to start simulation: {str(e)}"
            }