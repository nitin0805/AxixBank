from db.mongodb import db_client
from datetime import datetime

def count_tokens(text: str) -> int:
    """Approximate token count for Qwen models."""
    if not text:
        return 0
    # A rough estimate for token count (common for many LLMs: ~4 chars per token)
    return max(1, len(text) // 3)

async def get_tracker_data():
    """Fetch logs from query_cache collection."""
    collection = db_client.async_db["query_cache"]
    # Sort by timestamp descending
    cursor = collection.find({}).sort("timestamp", -1)
    logs = await cursor.to_list(length=100)
    
    formatted_logs = []
    for log in logs:
        formatted_logs.append({
            "user_id": log.get("user_id", "Anonymous"),
            "query": log.get("query"),
            "timestamp": log.get("timestamp").isoformat() if isinstance(log.get("timestamp"), datetime) else log.get("timestamp"),
            "tokens": log.get("tokens_used", 0)
        })
    return formatted_logs
