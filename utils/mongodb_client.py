from pymongo import MongoClient
from datetime import datetime
import pickle
from bson.binary import Binary
from config.config import Config

class MongoDBClient:
    def __init__(self):
        self.client = MongoClient(Config.MONGODB_URI)
        self.db = self.client[Config.MONGODB_DB_NAME]
        self.tokens_collection = self.db['oauth_tokens']
        self.simulations_collection = self.db['simulations']
    
    def save_token(self, webhook_url, credentials):
        """Save OAuth token with webhook URL as identifier"""
        token_data = {
            'webhook_url': webhook_url,
            'token': Binary(pickle.dumps(credentials)),
            'updated_at': datetime.utcnow()
        }
        
        self.tokens_collection.update_one(
            {'webhook_url': webhook_url},
            {'$set': token_data},
            upsert=True
        )
    
    def load_token(self, webhook_url):
        """Load OAuth token for given webhook URL"""
        token_doc = self.tokens_collection.find_one({'webhook_url': webhook_url})
        if token_doc:
            return pickle.loads(token_doc['token'])
        return None
    
    def save_simulation_metadata(self, simulation_data):
        """Save simulation metadata"""
        simulation_data['created_at'] = datetime.utcnow()
        return self.simulations_collection.insert_one(simulation_data).inserted_id
    
    def update_simulation_result(self, simulation_id, result_data):
        """Update simulation with results"""
        self.simulations_collection.update_one(
            {'_id': simulation_id},
            {
                '$set': {
                    'results': result_data,
                    'updated_at': datetime.utcnow()
                }
            }
        )
    
    def get_simulation(self, simulation_id):
        """Get simulation metadata"""
        return self.simulations_collection.find_one({'_id': simulation_id})
    
    def get_simulations_by_user(self, user_id):
        """Get all simulations for a user"""
        return list(self.simulations_collection.find({'user_id': user_id}))