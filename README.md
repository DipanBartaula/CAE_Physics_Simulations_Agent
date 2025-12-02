# Physics Simulation System

A system for running physics simulations using Julia and managing results with Google Drive integration.

## Prerequisites

1. Python 3.8 or higher
2. Julia installed on your system
3. Google Cloud Platform account with Drive API enabled
4. Azure OpenAI API access

## Setup Instructions

### 1. Clone the repository
```bash
git clone https://github.com/DipanBartaula/CAE_Physics_Simulations_Agent.git
cd physics_simulation_system
```

### 2. Create and activate virtual environment
```bash
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up configuration

#### 4.1 Create .env file
Create a `.env` file in the project root with the following content:
```env
# Azure OpenAI Configuration
AZURE_OPENAI_ENDPOINT=your_azure_endpoint
AZURE_OPENAI_API_KEY=your_api_key
AZURE_OPENAI_API_VERSION=2024-08-01-preview
AZURE_OPENAI_DEPLOYMENT=your_deployment_name

# Google Drive Configuration
GOOGLE_DRIVE_FOLDER_ID=your_folder_id
GOOGLE_SERVICE_ACCOUNT_FILE=service_account.json

# Julia Configuration
JULIA_EXECUTABLE=julia
```

#### 4.2 Set up Google Drive credentials
1. Create a Google Cloud Project
2. Enable Google Drive API
3. Create a Service Account
4. Download the service account key
5. Save it as `service_account.json` in the project root
6. Share your Google Drive folder with the service account email

### 5. Test the setup
```bash
python test_api.py
```
This will test:
- Environment variables
- Google Drive API connection
- Azure OpenAI API connection

### 6. Run the application

#### Start the server
```bash
python app.py
```

#### In a new terminal, test with the client
```bash
python client.py
```

## Project Structure

```
physics_simulation_system/
├── agents/               # Agent implementations
├── config/              # Configuration files
├── core/                # Core system components
├── julia_templates/     # Julia simulation templates
├── utils/              # Utility functions
├── work/               # Working directory for simulations
├── app.py              # Main application
├── client.py           # Test client
└── test_api.py         # API tests
```

## Usage

1. The system accepts simulation requests through HTTP endpoints
2. Simulations are executed using Julia
3. Results (including MP4 animations) are uploaded to Google Drive
4. Notifications are sent via webhooks

Example request:
```python
{
    "request": {
        "type": "basic_physics",
        "parameters": {
            "mass": 1.0,
            "velocity": 10.0,
            "time": 5.0
        }
    },
    "user_id": "test_user",
    "webhook_url": "https://your-webhook-url.com/notifications"
}
```

## Troubleshooting

1. If Python is not found, ensure it's added to your system PATH
2. If Julia commands fail, verify Julia is installed and accessible from command line
3. For Google Drive issues, check:
   - Service account permissions
   - Folder sharing settings
   - API enablement in Google Cloud Console
4. For webhook issues, ensure the URL is accessible and accepts POST requests

## Development

- Create a new branch for features: `git checkout -b feature_name`
- Run tests before committing: `python test_api.py`
- Update requirements.txt if adding dependencies: `pip freeze > requirements.txt`