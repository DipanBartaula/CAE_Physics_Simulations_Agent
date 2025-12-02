from core.simulation_runner import SimulationRunner
from core.webhook_handler import WebhookHandler
from agents.notification_agent import NotificationAgent
from utils.logger import setup_logger
import subprocess
import time
import sys

def start_webhook_server(port=5001):
    """Start the webhook server as a separate process"""
    import sys
    import os
    webhook_script = os.path.join(os.path.dirname(__file__), 'webhook_server.py')
    return subprocess.Popen([sys.executable, webhook_script, '--port', str(port)])

def main():
    # Setup logging
    logger = setup_logger()
    logger.info("Starting Physics Simulation System...")
    print(sys.version)
    
    # Start webhook server as a separate process
    webhook_port = 5001
    webhook_process = start_webhook_server(webhook_port)
    webhook_url = f"http://localhost:{webhook_port}/webhook"
    
    # Give the webhook server a moment to start
    time.sleep(1)
    
    # Create notification agent with webhook URL
    notification_agent = NotificationAgent(webhook_url=webhook_url)
    
    # Initialize job scheduler with notification agent
    from core.job_scheduler import JobScheduler
    job_scheduler = JobScheduler(notification_agent=notification_agent)
    print("Starting job scheduler with notification agent")
    job_scheduler.start()

    # Initialize simulation runner with the job scheduler
    simulation_runner = SimulationRunner(job_scheduler=job_scheduler, webhook_url=webhook_url)
    
    # Print initial job scheduler status
    print("Job scheduler started successfully")
    print(f"Max concurrent jobs: {job_scheduler.max_concurrent_jobs}")
    print(f"Notification agent: {notification_agent is not None}")
    
    # Setup webhook handler with the same job scheduler and simulation runner
    webhook_handler = WebhookHandler(job_scheduler=job_scheduler, simulation_runner=simulation_runner)
    
    logger.info("System ready! Starting web server...")
    logger.info(f"Webhook server running at {webhook_url}")
    
    try:
        # Start the main web server
        webhook_handler.run(port=5000, debug=False)
    except KeyboardInterrupt:
        logger.info("Shutting down...")
    finally:
        # Clean up the webhook server process
        webhook_process.terminate()
        webhook_process.wait()

if __name__ == "__main__":
    main()