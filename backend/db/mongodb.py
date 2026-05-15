import os
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient
import certifi
from dotenv import load_dotenv

load_dotenv()

class MongoDBClient:
    def __init__(self):
        # Default to local atlas setup URI if not provided
        self.uri = os.getenv("MONGODB_URI")
        self.db_name = os.getenv("MONGODB_DB_NAME", "AsixTestDB")
        
        # Async client for FastAPI operations
        self.async_client = None
        self.async_db = None
        
        # Sync client for LangChain VectorStore (which sometimes expects sync)
        self.sync_client = None
        self.sync_db = None

    def connect(self):
        ca = certifi.where()
        self.async_client = AsyncIOMotorClient(
            self.uri, 
            tlsCAFile=ca,
            tlsAllowInvalidCertificates=True
        )
        self.async_db = self.async_client[self.db_name]
        
        self.sync_client = MongoClient(
            self.uri, 
            tlsCAFile=ca,
            tlsAllowInvalidCertificates=True
        )
        self.sync_db = self.sync_client[self.db_name]
        
        print(f"Connected to MongoDB at {self.uri}")
        
    def close(self):
        if self.async_client:
            self.async_client.close()
        if self.sync_client:
            self.sync_client.close()

db_client = MongoDBClient()
