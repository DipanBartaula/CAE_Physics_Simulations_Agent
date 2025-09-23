from flask import Flask, request, jsonify
import json

class WebhookHandler:
    def __init__(self, simulation_runner):
        self.app = Flask(__name__)
        self.simulation_runner = simulation_runner
        self._setup_routes()
    
    def _setup_routes(self):
        @self.app.route('/simulate', methods=['POST'])
        def start_simulation():
            try:
                data = request.json
                user_request = data.get('request', '')
                user_id = data.get('user_id', 'anonymous')
                
                result = self.simulation_runner.run_simulation(user_request, user_id)
                return jsonify(result)
                
            except Exception as e:
                return jsonify({
                    "status": "error",
                    "message": str(e)
                }), 500
        
        @self.app.route('/status/<job_id>', methods=['GET'])
        def get_job_status(job_id):
            status = self.simulation_runner.job_scheduler.get_job_status(job_id)
            if status:
                return jsonify({"job_id": job_id, "status": status})
            else:
                return jsonify({"error": "Job not found"}), 404
        
        @self.app.route('/health', methods=['GET'])
        def health_check():
            return jsonify({"status": "healthy"})
    
    def run(self, port=5000, debug=True):
        self.app.run(host='0.0.0.0', port=port, debug=debug)
