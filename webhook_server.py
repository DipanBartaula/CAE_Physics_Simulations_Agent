from flask import Flask, request, jsonify
import json
import sys

class WebhookServer:
    def __init__(self, port=5001):
        self.app = Flask(__name__)
        self.port = port
        self.results = {}
        self._setup_routes()
        
    def _setup_routes(self):
        @self.app.route('/webhook', methods=['POST'])
        def webhook():
            data = request.json
            print(f"\n=== Received Webhook ===")
            print(f"Webhook data: {json.dumps(data, indent=2)}")
            
            # Store the result
            job_id = data.get('job_id')
            if job_id:
                self.results[job_id] = data
            
            return jsonify({"status": "received"}), 200

    def get_result(self, job_id):
        """Get the result for a specific job"""
        return self.results.get(job_id)

    def run(self):
        """Run the webhook server"""
        print(f"Starting webhook server on port {self.port}")
        self.app.run(port=self.port, debug=False, use_reloader=False)

def main():
    import argparse
    
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Run the webhook server')
    parser.add_argument('--port', type=int, default=5001, help='Port to run the server on')
    args = parser.parse_args()
    
    # Create and start the server
    server = WebhookServer(port=args.port)
    server.run()

if __name__ == "__main__":
    main()