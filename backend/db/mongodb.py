import os
import json
import asyncio
import numpy as np
from datetime import datetime
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient
import certifi
from dotenv import load_dotenv

load_dotenv()

def json_serial(obj):
    """JSON serializer for objects not serializable by default json code."""
    if isinstance(obj, datetime):
        return obj.isoformat()
    raise TypeError(f"Type {type(obj)} not serializable")

def cosine_similarity(v1, v2):
    """Calculate the cosine similarity between two vectors."""
    dot_product = np.dot(v1, v2)
    norm_v1 = np.linalg.norm(v1)
    norm_v2 = np.linalg.norm(v2)
    if norm_v1 == 0 or norm_v2 == 0:
        return 0.0
    return float(dot_product / (norm_v1 * norm_v2))

class MockCursor:
    def __init__(self, docs):
        self.docs = docs
        self._limit = None
        self._sort_field = None
        self._sort_dir = None

    def sort(self, field, direction=-1):
        self._sort_field = field
        self._sort_dir = direction
        try:
            self.docs.sort(key=lambda x: x.get(field, ""), reverse=(direction == -1))
        except Exception:
            pass
        return self

    def limit(self, n):
        self._limit = n
        self.docs = self.docs[:n]
        return self

    async def to_list(self, length):
        await asyncio.sleep(0.01)  # simulate async delay
        return self.docs[:length]

class MockCollection:
    def __init__(self, name):
        self.name = name
        self.file_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)), 
            "data", 
            "mock_db.json"
        )
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)

    def _load_data(self):
        if not os.path.exists(self.file_path):
            return {}
        try:
            with open(self.file_path, "r") as f:
                return json.load(f)
        except Exception:
            return {}

    def _save_data(self, data):
        try:
            with open(self.file_path, "w") as f:
                json.dump(data, f, default=json_serial, indent=2)
        except Exception as e:
            print(f"Error saving mock database: {e}")

    def _get_docs(self):
        data = self._load_data()
        docs = data.get(self.name, [])
        for doc in docs:
            if "timestamp" in doc and isinstance(doc["timestamp"], str):
                try:
                    doc["timestamp"] = datetime.fromisoformat(doc["timestamp"])
                except Exception:
                    pass
        return docs

    def _set_docs(self, docs):
        data = self._load_data()
        serialized_docs = []
        for doc in docs:
            s_doc = dict(doc)
            if "timestamp" in s_doc and isinstance(s_doc["timestamp"], datetime):
                s_doc["timestamp"] = s_doc["timestamp"].isoformat()
            serialized_docs.append(s_doc)
        data[self.name] = serialized_docs
        self._save_data(data)

    async def find_one(self, filter):
        return self.find_one_sync(filter)

    def find_one_sync(self, filter):
        docs = self._get_docs()
        for doc in docs:
            match = True
            for k, v in filter.items():
                if doc.get(k) != v:
                    match = False
                    break
            if match:
                return doc
        return None

    def find(self, filter, projection=None):
        docs = self._get_docs()
        filtered = []
        for doc in docs:
            match = True
            for k, v in filter.items():
                if doc.get(k) != v:
                    match = False
                    break
            if match:
                filtered.append(doc)
        return MockCursor(filtered)

    async def insert_one(self, doc):
        docs = self._get_docs()
        docs.append(doc)
        self._set_docs(docs)
        return doc

    async def insert_many(self, documents):
        docs = self._get_docs()
        docs.extend(documents)
        self._set_docs(docs)
        return documents

    async def delete_many(self, filter):
        docs = self._get_docs()
        if not filter:
            self._set_docs([])
            return
        filtered = []
        for doc in docs:
            match = True
            for k, v in filter.items():
                if doc.get(k) != v:
                    match = False
                    break
            if not match:
                filtered.append(doc)
        self._set_docs(filtered)

    async def aggregate(self, pipeline):
        docs = self._get_docs()
        results = []
        
        vector_search_stage = None
        for stage in pipeline:
            if "$vectorSearch" in stage:
                vector_search_stage = stage["$vectorSearch"]
                break
                
        if vector_search_stage:
            query_vector = vector_search_stage.get("queryVector")
            limit = vector_search_stage.get("limit", 1)
            scored_docs = []
            for doc in docs:
                doc_emb = doc.get("embedding")
                if doc_emb and query_vector:
                    try:
                        score = cosine_similarity(query_vector, doc_emb)
                        scored_doc = dict(doc)
                        scored_doc["score"] = score
                        scored_docs.append(scored_doc)
                    except Exception:
                        pass
            
            scored_docs.sort(key=lambda x: x["score"], reverse=True)
            results = scored_docs[:limit]
        else:
            results = docs
            
        return MockCursor(results)

class MockDatabase:
    def __init__(self, name):
        self.name = name
        self._collections = {}

    def __getitem__(self, coll_name):
        if coll_name not in self._collections:
            self._collections[coll_name] = MockCollection(coll_name)
        return self._collections[coll_name]

    def list_collection_names(self):
        file_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)), 
            "data", 
            "mock_db.json"
        )
        if not os.path.exists(file_path):
            return []
        try:
            with open(file_path, "r") as f:
                return list(json.load(f).keys())
        except Exception:
            return []

class MockMongoClient:
    def __init__(self, uri, *args, **kwargs):
        self.uri = uri

    def __getitem__(self, db_name):
        return MockDatabase(db_name)

    def close(self):
        pass

class MockAsyncIOMotorClient:
    def __init__(self, uri, *args, **kwargs):
        self.uri = uri

    def __getitem__(self, db_name):
        return MockDatabase(db_name)

    def close(self):
        pass

class MongoDBClient:
    def __init__(self):
        self.uri = os.getenv("MONGODB_URI")
        self.db_name = os.getenv("MONGODB_DB_NAME", "AsixTestDB")
        self.async_client = None
        self.async_db = None
        self.sync_client = None
        self.sync_db = None
        self.is_mock = False

    def connect(self):
        ca = certifi.where()
        self.is_mock = False
        
        try:
            print("Attempting to connect to MongoDB Atlas...")
            test_client = MongoClient(
                self.uri,
                tlsCAFile=ca,
                tlsAllowInvalidCertificates=True,
                serverSelectionTimeoutMS=2000
            )
            test_client.admin.command('ping')
            test_client.close()
            print("Successfully connected to MongoDB Atlas!")
            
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
            
        except Exception as e:
            print("\n" + "="*80)
            print("⚠️  WARNING: MongoDB Atlas SSL Handshake failed or timed out!")
            print(f"Details: {e}")
            print("👉 This is likely due to your current IP not being whitelisted in MongoDB Atlas.")
            print("🚀 ACTIVATING LOCAL FALLBACK MOCK MODE...")
            print("="*80 + "\n")
            
            self.is_mock = True
            self.async_client = MockAsyncIOMotorClient(self.uri)
            self.async_db = self.async_client[self.db_name]
            self.sync_client = MockMongoClient(self.uri)
            self.sync_db = self.sync_client[self.db_name]
            
            self._ensure_mock_seeds()

    def _ensure_mock_seeds(self):
        creds_col = self.async_db["Axis_credentials"]
        existing = creds_col.find_one_sync({"userId": "admin"})
        if not existing:
            print("Seeding mock local database with default credentials...")
            docs = [
                {"userId": "admin", "password": "password123"},
                {"userId": "axis_user", "password": "axis_password"},
                {"userId": "Nitin_G", "password": "Nitin12345"}
            ]
            creds_col._set_docs(docs)

    def close(self):
        if self.async_client:
            self.async_client.close()
        if self.sync_client:
            self.sync_client.close()

db_client = MongoDBClient()
