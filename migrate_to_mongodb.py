import json
import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')
DB_NAME = os.getenv('DB_NAME', 'voting_system')

client = MongoClient(MONGO_URI)
db = client[DB_NAME]

def migrate_file(file_path, collection_name):
    if os.path.exists(file_path):
        with open(file_path, 'r') as f:
            data = json.load(f)
            if data:
                collection = db[collection_name]
                # Avoid duplicates if script is run multiple times
                for item in data:
                    query = {'voter_id': item['voter_id']}
                    collection.update_one(query, {'$set': item}, upsert=True)
                print(f"Migrated {len(data)} items from {file_path} to {collection_name} collection.")
            else:
                print(f"{file_path} is empty.")
    else:
        print(f"{file_path} does not exist.")

if __name__ == '__main__':
    migrate_file('voters.json', 'voters')
    migrate_file('votes.json', 'votes')
    print("Migration completed!")
