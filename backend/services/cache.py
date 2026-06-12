from db.mongodb import db_client
from langchain_community.embeddings import OllamaEmbeddings
import numpy as np
from datetime import datetime

embeddings_model = OllamaEmbeddings(model="nomic-embed-text", base_url="http://127.0.0.1:11434")
SIMILARITY_THRESHOLD = 0.85

async def check_cache(query: str):
    """Check if a semantically similar query exists in the query_cache."""
    collection = db_client.async_db["query_cache"]
    
    query_embedding = embeddings_model.embed_query(query)
    
    # We use Atlas Vector Search on the query_cache collection
    # Note: This assumes a vector index 'cache_vector_index' is created on the 'embedding' field
    pipeline = [
        {
            "$vectorSearch": {
                "index": "cache_vector_index",
                "path": "embedding",
                "queryVector": query_embedding,
                "numCandidates": 10,
                "limit": 1
            }
        },
        {
            "$project": {
                "answer": 1,
                "score": {"$meta": "vectorSearchScore"}
            }
        }
    ]
    # 
    try:
        results = await collection.aggregate(pipeline).to_list(length=1)
        if results and results[0].get("score", 0) >= SIMILARITY_THRESHOLD:
            print(f"Cache HIT with score {results[0]['score']}")
            return results[0]["answer"]
    except Exception as e:
        print(f"Cache search error (maybe index not created?): {e}")

    # Fallback to exact match: executes if aggregate fails, has no results, or has a low similarity score
    exact_match = await collection.find_one({"query": query})
    if exact_match:
        print("Exact match cache HIT")
        return exact_match["answer"]
            
    return None

async def set_cache(query: str, answer: str, user_id: str = "Anonymous", tokens: int = 0):
    """Store the query and answer in the query_cache."""
    collection = db_client.async_db["query_cache"]
    embedding = embeddings_model.embed_query(query)
    
    doc = {
        "user_id": user_id,
        "query": query,
        "answer": answer,
        "tokens_used": tokens,
        "embedding": embedding,
        "timestamp": datetime.utcnow()
    }
    
    await collection.insert_one(doc)
