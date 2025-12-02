import os
from dotenv import load_dotenv
from utils.google_drive_client import GoogleDriveClient
from utils.s3_client import S3Client
from utils.cloud_storage_manager import CloudStorageManager
from utils.mongodb_client import MongoDBClient
import json
import requests
from config.config import Config
import sys
import boto3
from botocore.exceptions import ClientError
from datetime import datetime
from pymongo.errors import ConnectionFailure, OperationFailure

def test_env_variables():
    """Test if required environment variables are set"""
    print("\n1. Testing Environment Variables...")
    
    required_vars = [
        'GOOGLE_DRIVE_FOLDER_ID',
        'GOOGLE_SERVICE_ACCOUNT_FILE',
        'AZURE_OPENAI_API_KEY',
        'AZURE_OPENAI_ENDPOINT',
        'AWS_ACCESS_KEY_ID',
        'AWS_SECRET_ACCESS_KEY',
        'AWS_S3_BUCKET',
        'MONGODB_URI',
        'MONGODB_DATABASE'
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print("❌ Missing required environment variables:")
        for var in missing_vars:
            print(f"   - {var}")
        return False
    
    print("✅ All required environment variables are set")
    return True

def test_google_drive_api():
    """Test Google Drive API connectivity"""
    print("\n2. Testing Google Drive API Connection...")
    
    try:
        # Create a test file with meaningful content
        test_file_path = "test_file.txt"
        test_content = f"""Physics Simulation System Test File
Created: {datetime.now().isoformat()}
Purpose: API Connection Test
Content: This is a test file to verify Google Drive API connectivity
Status: If you can read this, the upload was successful!
"""
        
        print("   Creating test file...")
        with open(test_file_path, "w") as f:
            f.write(test_content)
        
        # Initialize Google Drive client
        print("   Initializing Google Drive client...")
        drive_client = GoogleDriveClient()
        
        # Add test metadata
        test_metadata = {
            'test_id': f'test_{datetime.now().strftime("%Y%m%d_%H%M%S")}',
            'purpose': 'api_connection_test',
            'file_type': 'txt',
            'test_type': 'automated'
        }
        
        # Try to upload the test file
        print("   Uploading test file to Google Drive...")
        result = drive_client.upload_file(
            test_file_path, 
            f"test_file_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            metadata=test_metadata
        )
        
        if not result:
            print("❌ Failed to upload test file - no result returned")
            return False
            
        if not isinstance(result, dict):
            print(f"❌ Upload result is not a dictionary: {result}")
            return False
            
        if 'file_id' not in result:
            print("❌ Failed to upload test file - no file ID in response")
            print(f"   Response received: {result}")
            return False
            
        file_id = result['file_id']
        
        # Validate file_id is a string
        if not isinstance(file_id, str):
            print(f"❌ File ID is not a string: {file_id}")
            print(f"   Full response: {result}")
            return False
            
        print(f"   File uploaded successfully with ID: {file_id}")
        print(f"   Web link: {result.get('web_link', 'Not available')}")
        
        # Try to get a shareable link
        print("   Creating shareable link...")
        # Extract file ID from result if needed
        if isinstance(file_id, dict):
            print("   Warning: file_id is a dictionary, extracting ID...")
            actual_file_id = file_id.get('file_id')
            if not actual_file_id:
                print("❌ Could not extract file ID from result")
                print(f"   Received: {file_id}")
                return False
            file_id = actual_file_id
            print(f"   Extracted file ID: {file_id}")
        
        try:
            link = drive_client.get_shareable_link(file_id)
            if not link:
                print("❌ Failed to get shareable link")
                return False
            
            print(f"   Shareable link created: {link}")
            print(f"   File ID used: {file_id}")
        except Exception as e:
            print(f"❌ Failed to create shareable link: {str(e)}")
            print(f"   File ID attempted: {file_id}")
            return False
        
        # Clean up
        print("   Cleaning up test file...")
        os.remove(test_file_path)
        print("✅ Google Drive API is working properly")
        return True
        
    except Exception as e:
        print(f"❌ Google Drive API test failed: {str(e)}")
        return False

def test_aws_s3():
    """Test AWS S3 connectivity and operations"""
    print("\n3. Testing AWS S3 Connection...")
    
    try:
        # Initialize S3 client
        s3_client = S3Client()
        
        # Create a test file
        test_file_path = "test_file.txt"
        with open(test_file_path, "w") as f:
            f.write("This is a test file for S3")
            
        # Test metadata
        test_metadata = {
            'test_id': '123',
            'purpose': 'unit_test',
            'environment': 'testing'
        }
        
        # Try to upload the test file
        result = s3_client.upload_file(
            test_file_path,
            "test_file.txt",
            metadata=test_metadata
        )
        
        if not result or 'file_id' not in result:
            print("❌ Failed to upload test file to S3")
            return False
            
        if not result.get('web_link'):
            print("❌ Failed to generate presigned URL")
            return False
            
        # Clean up
        try:
            s3_client.delete_file("test_file.txt")
        except Exception as e:
            print(f"Warning: Failed to delete test file from S3: {str(e)}")
            
        os.remove(test_file_path)
        print("✅ AWS S3 is working properly")
        return True
        
    except Exception as e:
        print(f"❌ AWS S3 test failed: {str(e)}")
        if "Could not connect to the endpoint URL" in str(e):
            print("   Hint: Check your AWS region configuration")
        elif "InvalidAccessKeyId" in str(e):
            print("   Hint: Check your AWS access key ID")
        elif "SignatureDoesNotMatch" in str(e):
            print("   Hint: Check your AWS secret access key")
        return False

def test_mongodb_connection():
    """Test MongoDB connection and operations"""
    print("\n4. Testing MongoDB Connection...")
    
    try:
        # Initialize MongoDB client
        mongo_client = MongoDBClient()
        
        # Test data
        test_webhook_url = "https://test.webhook.url/123"
        test_credentials = {
            "token": "test_token",
            "refresh_token": "test_refresh_token",
            "token_uri": "https://test.token.uri",
            "client_id": "test_client_id",
            "client_secret": "test_client_secret",
            "expiry": datetime.utcnow().isoformat()
        }
        
        # Test simulation metadata
        test_simulation = {
            "user_id": "test_user",
            "simulation_type": "test_simulation",
            "parameters": {
                "param1": "value1",
                "param2": "value2"
            },
            "status": "pending"
        }
        
        # Test token storage
        print("   Testing token storage...")
        mongo_client.save_token(test_webhook_url, test_credentials)
        loaded_token = mongo_client.load_token(test_webhook_url)
        if not loaded_token or loaded_token.get('token') != test_credentials['token']:
            print("❌ Token storage test failed")
            return False
            
        # Test simulation metadata storage
        print("   Testing simulation metadata storage...")
        simulation_id = mongo_client.save_simulation_metadata(test_simulation)
        if not simulation_id:
            print("❌ Simulation metadata storage test failed")
            return False
            
        # Test simulation update
        test_results = {
            "status": "completed",
            "output_file": "test_output.mp4",
            "metrics": {
                "execution_time": 10.5,
                "memory_usage": "256MB"
            }
        }
        mongo_client.update_simulation_result(simulation_id, test_results)
        
        # Clean up test data
        try:
            mongo_client.tokens_collection.delete_one({'webhook_url': test_webhook_url})
            mongo_client.simulations_collection.delete_one({'_id': simulation_id})
        except Exception as e:
            print(f"Warning: Failed to clean up test data: {str(e)}")
        
        print("✅ MongoDB connection and operations are working properly")
        return True
        
    except ConnectionFailure as e:
        print(f"❌ MongoDB connection failed: {str(e)}")
        print("   Hint: Check your MongoDB URI and make sure the server is running")
        return False
    except OperationFailure as e:
        print(f"❌ MongoDB operation failed: {str(e)}")
        print("   Hint: Check your MongoDB credentials and database permissions")
        return False
    except Exception as e:
        print(f"❌ MongoDB test failed: {str(e)}")
        return False

def test_cloud_storage_manager():
    """Test Cloud Storage Manager with both storage options"""
    print("\n5. Testing Cloud Storage Manager...")
    
    try:
        # Initialize storage manager
        storage_manager = CloudStorageManager()
        
        # Create a test file
        test_file_path = "test_file.txt"
        with open(test_file_path, "w") as f:
            f.write("This is a test file for cloud storage")
            
        # Test metadata
        test_metadata = {
            'test_id': '456',
            'purpose': 'integration_test',
            'environment': 'testing'
        }
        
        # Try to upload the test file
        result = storage_manager.upload_file(
            test_file_path,
            "test_file.txt",
            metadata=test_metadata
        )
        
        if not result or 'file_id' not in result:
            print("❌ Failed to upload test file through storage manager")
            return False
            
        if not result.get('web_link'):
            print("❌ Failed to get file access link")
            return False
            
        # Check which storage was used
        storage_type = result.get('properties', {}).get('storage_type')
        print(f"   Using storage type: {storage_type}")
        
        # Clean up
        os.remove(test_file_path)
        print("✅ Cloud Storage Manager is working properly")
        return True
        
    except Exception as e:
        print(f"❌ Cloud Storage Manager test failed: {str(e)}")
        return False

def test_azure_openai_api():
    """Test Azure OpenAI API connectivity"""
    print("\n5. Testing Azure OpenAI API Connection...")
    
    try:
        headers = {
            'api-key': Config.AZURE_OPENAI_API_KEY,
            'Content-Type': 'application/json'
        }
        
        # Simple test request
        data = {
            "messages": [
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "Say 'test successful'"}
            ],
            "max_tokens": 10
        }
        
        response = requests.post(
            f"{Config.AZURE_OPENAI_ENDPOINT}openai/deployments/{Config.AZURE_OPENAI_DEPLOYMENT}/chat/completions?api-version={Config.AZURE_OPENAI_API_VERSION}",
            headers=headers,
            json=data
        )
        
        if response.status_code == 200:
            print("✅ Azure OpenAI API is working properly")
            return True
        else:
            print(f"❌ Azure OpenAI API test failed with status code: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Azure OpenAI API test failed: {str(e)}")
        return False

def run_all_tests():
    """Run all API tests"""
    print("Starting API Tests...")
    
    tests = [
        test_env_variables,
        test_mongodb_connection,
        test_google_drive_api,
        test_aws_s3,
        test_cloud_storage_manager,
        test_azure_openai_api
    ]
    
    results = []
    for test in tests:
        results.append(test())
    
    print("\nTest Summary:")
    print("-" * 50)
    if all(results):
        print("✅ All tests passed successfully!")
        return True
    else:
        print("❌ Some tests failed. Please check the logs above.")
        return False

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)