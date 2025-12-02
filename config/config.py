import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Azure OpenAI Configuration
    AZURE_OPENAI_ENDPOINT = "https://misumi-eastus-2480-openai-test.openai.azure.com/"
    AZURE_OPENAI_API_KEY = "f79ea912919d4b86a65a5c9d4f2baf4d"
    AZURE_OPENAI_API_VERSION = "2024-08-01-preview"
    AZURE_OPENAI_DEPLOYMENT = "GPT-4o-0806"
    
    # Google Drive Configuration
    GOOGLE_DRIVE_FOLDER_ID = os.getenv('GOOGLE_DRIVE_FOLDER_ID', '')
    GOOGLE_SERVICE_ACCOUNT_FILE = os.getenv('GOOGLE_SERVICE_ACCOUNT_FILE', 'service_account.json')
    
    # Webhook Configuration
    WEBHOOK_URL = os.getenv('WEBHOOK_URL', 'https://your-webhook-url.com/notify')
    
    # Julia Configuration
    JULIA_EXECUTABLE = os.getenv('JULIA_EXECUTABLE', 'julia')
    
    # Job Scheduler Configuration
    MAX_CONCURRENT_JOBS = 3
    JOB_TIMEOUT = 3600  # 1 hour
    
    # Flask Configuration
    FLASK_PORT = int(os.getenv('FLASK_PORT', 5000))
    FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    
    # Working Directory Configuration
    WORK_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work')
    
    # MongoDB Configuration - Simple local setup without authentication
    MONGODB_URI = 'mongodb://localhost:27017'
    MONGODB_DB_NAME = 'physics_simulations'
