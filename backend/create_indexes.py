import os
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

async def create_vector_search_indexes():
    uri = os.getenv("MONGODB_URI", "mongodb://127.0.0.1:53497/?directConnection=true")
    client = AsyncIOMotorClient(uri)
    db_name = os.getenv("MONGODB_DB_NAME", "AsixTestDB")
    db = client[db_name]
    
    # Ensure collections exist
    collections = await db.list_collection_names()
    if "vector_search" not in collections:
        await db.create_collection("vector_search")
        print("Created vector_search collection.")
    if "query_cache" not in collections:
        await db.create_collection("query_cache")
        print("Created query_cache collection.")
        
    # Define vector search index for documents
    doc_index = {
        "name": "vector_index",
        "type": "vectorSearch",
        "definition": {
            "fields": [
                {
                    "type": "vector",
                    "path": "embedding",
                    "numDimensions": 768, # nomic-embed-text generates 768d vectors
                    "similarity": "cosine"
                }
            ]
        }
    }
    
    # Define vector search index for cache
    cache_index = {
        "name": "cache_vector_index",
        "type": "vectorSearch",
        "definition": {
            "fields": [
                {
                    "type": "vector",
                    "path": "embedding",
                    "numDimensions": 768,
                    "similarity": "cosine"
                }
            ]
        }
    }
    
    try:
        print("Creating document vector index...")
        await db.command("createSearchIndexes", "vector_search", indexes=[doc_index])
        print("Document index creation started.")
    except Exception as e:
        print(f"Index creation error on vector_search (might already exist): {e}")

    try:
        print("Creating cache vector index...")
        await db.command("createSearchIndexes", "query_cache", indexes=[cache_index])
        print("Cache index creation started.")
    except Exception as e:
        print(f"Index creation error on query_cache (might already exist): {e}")

if __name__ == "__main__":
    asyncio.run(create_vector_search_indexes())
