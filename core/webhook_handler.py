# from flask import Flask, request, jsonify
# from core.simulation_runner import SimulationRunner
# from core.job_scheduler import JobScheduler
# import json
# import time
# import uuid
# from datetime import datetime
# class WebhookHandler:
#     def __init__(self, simulation_runner):
#         self.app = Flask(__name__)
#         self.simulation_runner = simulation_runner
#         self._setup_routes()
#         self.job_scheduler = JobScheduler()
    
#     def _setup_routes(self):
#         @self.app.route('/simulate', methods=['POST'])
#         def start_simulation():
#             try:
#                 data = request.json
#                 print(f"\n=== Received Request ===")
#                 print(f"Request data: {data}")
                
#                 # Extract parameters
#                 user_request = data.get('request')
#                 user_id = data.get('user_id', 'anonymous')
#                 webhook_url = data.get('webhook_url')
                
#                 if not user_request:
#                     return jsonify({"error": "No request provided"}), 400
                    
#                 # Create a unique job ID
#                 job_id = f"job_{int(time.time())}_{uuid.uuid4().hex[:8]}"
#                 print(f"Created job ID: {job_id}")
                
#                 # Create job data
#                 job_data = {
#                     'user_id': user_id,
#                     'simulation_type': 'quantum_mechanics',  # This should be determined from the request
#                     'julia_file_path': '',  # This should be set by the simulation runner
#                     'webhook_url': webhook_url,
#                     'priority': 1
#                 }
                
#                 # Add job to scheduler
#                 self.job_scheduler.add_job(job_id, job_data)
                
#                 # Start the simulation in a background thread
#                 from core.simulation_runner import SimulationRunner
#                 runner = SimulationRunner(webhook_url=webhook_url)
                
#                 # Start the simulation asynchronously
#                 thread = threading.Thread(
#                     target=runner.run_simulation,
#                     args=(user_request, user_id, job_id)
#                 )
#                 thread.daemon = True
#                 thread.start()
                
#                 return jsonify({
#                     "status": "success",
#                     "job_id": job_id,
#                     "message": f"Simulation started with job ID: {job_id}"
#                 })
                
#             except Exception as e:
#                 print(f"Error in start_simulation: {str(e)}")
#                 return jsonify({"error": str(e)}), 500

#         @self.app.route('/status/<job_id>', methods=['GET'])
#         def get_job_status(job_id):
#             try:
#                 status = self.job_scheduler.get_job_status(job_id)
#                 if status is not None:
#                     return jsonify({
#                         "job_id": job_id,
#                         "status": status
#                     })
#                 return jsonify({"error": "Job not found"}), 404
#             except Exception as e:
#                 return jsonify({"error": str(e)}), 500
        
#         @self.app.route('/health', methods=['GET'])
#         def health_check():
#             return jsonify({"status": "healthy"})
    
#     def run(self, port=5000, debug=True):
#         self.app.run(host='0.0.0.0', port=port, debug=debug)
from flask import Flask, request, jsonify
from core.simulation_runner import SimulationRunner
from core.job_scheduler import JobScheduler, JobStatus
import threading
import time
import uuid
from datetime import datetime

class WebhookHandler:
    def __init__(self, job_scheduler, simulation_runner=None):
        """
        Initialize WebhookHandler with shared dependencies
        
        Args:
            job_scheduler: Shared job scheduler instance
            simulation_runner: Optional SimulationRunner instance (will be created if not provided)
        """
        self.app = Flask(__name__)
        self.job_scheduler = job_scheduler
        self.simulation_runner = simulation_runner or SimulationRunner(job_scheduler)
        self._setup_routes()
    
    def _setup_routes(self):
       @self.app.route('/simulate', methods=['POST'])
       def start_simulation():
            try:
                data = request.json
                print(f"\n=== Received Request ===")
                print(f"Request data: {data}")
                
                # Extract parameters
                user_request = data.get('request')
                user_id = data.get('user_id', 'anonymous')
                webhook_url = data.get('webhook_url')
                
                if not user_request:
                    return jsonify({"error": "No request provided"}), 400
                    
                # Create a unique job ID
                job_id = f"job_{int(time.time())}_{uuid.uuid4().hex[:8]}"
                print(f"Created job ID: {job_id}")
                
                # Submit the job
                # job_id = self.job_scheduler.submit_job(
                #     user_id=user_id,
                #     simulation_type='quantum_mechanics',
                #     julia_file_path='',
                #     priority=1
                # )
                
                # Start the simulation in a background thread
                def run_simulation_async():
                    try:
                        self.simulation_runner.run_simulation(user_request, user_id)
                    except Exception as e:
                        print(f"Error in simulation thread: {str(e)}")
                
                thread = threading.Thread(
                    target=run_simulation_async, 
                    daemon=True,
                    name=f"Simulation-{job_id[:8]}"
                )
                thread.start()
                
                # Immediately return the job ID
                return jsonify({
                    "status": "accepted",
                    "job_id": job_id,
                    "message": "Simulation started successfully. Use the job_id to check status."
                }), 202
                
                
            except Exception as e:
                print(f"Error in start_simulation: {str(e)}")
                return jsonify({"error": str(e)}), 500
       @self.app.route('/status/<job_id>', methods=['GET'])
       def get_job_status(job_id):
            try:
                status = self.simulation_runner.get_job_status(job_id)
                if status is not None:
                    return jsonify({
                        "job_id": job_id,
                        "status": status
                    })
                return jsonify({"error": "Job not found"}), 404
            except Exception as e:
                return jsonify({"error": str(e)}), 500
        
       @self.app.route('/health', methods=['GET'])
       def health_check():
            return jsonify({"status": "healthy"})
    
    def run(self, port=5000, debug=True):
        self.app.run(host='0.0.0.0', port=port, debug=debug)