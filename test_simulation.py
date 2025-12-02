import requests
import json
import time

def test_simulation(webhook_port=5001):
    """
    Test the simulation API with webhook notifications
    """
    BASE_URL = "http://localhost:5000"
    WEBHOOK_URL = f"http://localhost:{webhook_port}/webhook"
    
    print(f"Testing simulation with webhook URL: {WEBHOOK_URL}")
    
    try:
        # Start a new simulation
        print("\n1. Starting simulation...")
        response = requests.post(
            f"{BASE_URL}/simulate",
            json={
                "user_id": "test_user_1",
                "request": "Run a simple 2d projectile motion simulation, A simple one",
                "webhook_url": WEBHOOK_URL,
                "parameters": {
                    "initial_condition": [1.0, 0.0],
                    "time_span": 5.0,
                    "solver": "Tsit5"
                }
            },
            timeout=30
        )
        
        print(f"Response status: {response.status_code}")
        print(f"Response body: {response.text}")
        
        if response.status_code not in [200, 202]:
            print(f"Error: {response.text}")
            return
            
        try:
            job_data = response.json()
            job_id = job_data.get("job_id")
            if not job_id:
                print("Error: No job_id in response")
                print("Full response:", job_data)
                return
        except ValueError:
            print("Error: Invalid JSON response")
            print("Raw response:", response.text)
            return

        print(f"\n2. Started job: {job_id}")
        print("3. Waiting for simulation to complete (press Ctrl+C to exit)...")
        
        # Poll the webhook server for results
        max_wait = 300  # 5 minutes max
        start_time = time.time()
        
        while True:
            try:
                # You can add an endpoint to check results in webhook_server.py if needed
                print("Waiting for webhook notification...")
                time.sleep(5)
                
                # Check if we've timed out
                if time.time() - start_time > max_wait:
                    print("\nError: Timed out waiting for simulation to complete")
                    return
                    
            except KeyboardInterrupt:
                print("\nTest interrupted by user")
                return
                
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
    except Exception as e:
        print(f"An error occurred: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_simulation()