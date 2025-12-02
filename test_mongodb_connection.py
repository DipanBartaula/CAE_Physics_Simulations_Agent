from dotenv import load_dotenv
from pymongo import MongoClient
import os

def test_mongodb_connection():
    """Test MongoDB connection and basic operations"""
    print("Testing MongoDB Connection...")
    
    try:
        # Load environment variables
        load_dotenv()
        
        # Get MongoDB configuration from environment
        mongodb_uri = os.getenv('MONGODB_URI', 'mongodb://localhost:27017')
        database_name = os.getenv('MONGODB_DATABASE', 'physics_simulations')
        
        # Create MongoDB client
        print(f"\nConnecting to MongoDB at: {mongodb_uri}")
        client = MongoClient(mongodb_uri)
        
        # Test connection by listing database names
        print("\nAvailable databases:")
        for db_name in client.list_database_names():
            print(f"  - {db_name}")
            
        # Get our database
        db = client[database_name]
        print(f"\nUsing database: {database_name}")
        
        # List collections in our database
        print("\nCollections in database:")
        for collection in db.list_collection_names():
            print(f"  - {collection}")
            
        # Try to insert a test document
        test_collection = db['connection_test']
        result = test_collection.insert_one({
            "test": "MongoDB Connection Test",
            "status": "success"
        })
        
        print(f"\nInserted test document with ID: {result.inserted_id}")
        
        # Retrieve the test document
        doc = test_collection.find_one({"test": "MongoDB Connection Test"})
        print(f"Retrieved test document: {doc}")
        
        # Clean up by removing the test document
        test_collection.delete_one({"_id": result.inserted_id})
        print("\nTest document cleaned up")
        
        print("\n✅ MongoDB connection test successful!")
        return True
        
    except Exception as e:
        print(f"\n❌ MongoDB connection test failed: {str(e)}")
        print("\nTroubleshooting tips:")
        print("1. Make sure MongoDB service is running")
        print("2. Check if MongoDB is installed correctly")
        print("3. Verify the connection URI in your .env file")
        print("4. Check if MongoDB port 27017 is not blocked by firewall")
        return False

if __name__ == "__main__":
    test_mongodb_connection()