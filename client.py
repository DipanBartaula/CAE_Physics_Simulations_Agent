import requests
import json
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_simulation_endpoint(simulation_request, webhook_url="http://localhost:5000/webhook"):
    """
    Test the simulation API endpoint
    """
    # API endpoint
    url = "http://localhost:5000/simulate"
    
    # Request payload
    payload = {
        "request": simulation_request,
        "user_id": "test_user",
        "webhook_url": webhook_url
    }
    
    print(f"\nSending request to {url}")
    print(f"Payload: {json.dumps(payload, indent=2)}")
    
    try:
        # Send POST request
        response = requests.post(url, json=payload)
        
        # Check if request was successful
        response.raise_for_status()
        
        # Parse response
        result = response.json()
        print("\nResponse received:")
        print(json.dumps(result, indent=2))
        
        # If job was created successfully, check its status
        if result.get('job_id'):
            check_job_status(result['job_id'])
            
        return result
        
    except requests.exceptions.RequestException as e:
        print(f"\n❌ Error: {str(e)}")
        if hasattr(e.response, 'text'):
            print(f"Response: {e.response.text}")
        return None

def check_job_status(job_id):
    """
    Check the status of a submitted job
    """
    url = f"http://localhost:5000/status/{job_id}"
    
    print(f"\nChecking job status at {url}")
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        
        result = response.json()
        print(f"Job Status: {json.dumps(result, indent=2)}")
        return result
        
    except requests.exceptions.RequestException as e:
        print(f"\n❌ Error checking job status: {str(e)}")
        return None

def test_health_endpoint():
    """
    Test the health check endpoint
    """
    url = "http://localhost:5000/health"
    
    print(f"\nChecking health endpoint at {url}")
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        
        result = response.json()
        print(f"Health Status: {json.dumps(result, indent=2)}")
        return result
        
    except requests.exceptions.RequestException as e:
        print(f"\n❌ Error checking health: {str(e)}")
        return None

if __name__ == "__main__":
    # Test health endpoint
    test_health_endpoint()
    
    # Test simulation with a simple request
    sample_request = {
        "type": "basic_physics",
        "parameters": {
            "mass": 1.0,
            "velocity": 10.0,
            "time": 5.0
        }
    }
    
    # Replace this URL with your actual webhook endpoint
    # This is where you'll receive notifications about:
    # - Simulation start
    # - Simulation completion
    # - Error notifications
    # - Download links for results
    YOUR_WEBHOOK_URL = "https://your-service.com/webhook"  # Change this to your actual webhook URL
    
    test_simulation_endpoint(
        simulation_request=sample_request,
        webhook_url=YOUR_WEBHOOK_URL
    )