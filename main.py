from core.simulation_runner import SimulationRunner
from core.webhook_handler import WebhookHandler
from utils.logger import setup_logger
import os

def main():
    # Setup logging
    logger = setup_logger()
    logger.info("Starting Physics Simulation System...")
    
    # Initialize simulation runner
    simulation_runner = SimulationRunner()
    
    # Setup webhook handler (Flask app)
    webhook_handler = WebhookHandler(simulation_runner)
    
    logger.info("System ready! Starting web server...")
    
    # Start the Flask application
    webhook_handler.run(port=5000, debug=True)

if __name__ == "__main__":
    main()