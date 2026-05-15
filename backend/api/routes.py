from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List
import os
from pydantic import BaseModel
from services.ingestion import process_and_ingest_file
from services.rag import get_rag_response
from services.cache import check_cache, set_cache
from services.auth import authenticate_user
from services.tracker import get_tracker_data
from services.persona import get_top_topics

router = APIRouter()

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")

class LoginRequest(BaseModel):
    username: str
    password: str

class ChatRequest(BaseModel):
    query: str
    user_id: str = "Anonymous"

class ChatResponse(BaseModel):
    answer: str
    source_documents: list = []
    cached: bool = False
    tokens: int = 0

@router.post("/login")
async def login(request: LoginRequest):
    user = await authenticate_user(request.username, request.password)
    if user:
        return {"status": "success", "user": user}
    raise HTTPException(status_code=401, detail="Invalid credentials")

@router.get("/files")
async def list_files():
    """List all available files in the local data directory."""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
    files = [f for f in os.listdir(DATA_DIR) if f.endswith(('.txt', '.pdf'))]
    return {"files": files}

@router.post("/ingest")
async def ingest_file(filename: str):
    """Ingest a selected file from the data directory into MongoDB."""
    filepath = os.path.join(DATA_DIR, filename)
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="File not found")
    
    try:
        status = await process_and_ingest_file(filepath, filename)
        return {"status": "success", "details": status}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Handle chat queries using Semantic Cache and RAG."""
    query = request.query
    user_id = request.user_id
    
    # 1. Check Semantic Cache
    cached_response = await check_cache(query)
    print("cached_response",cached_response)
    if cached_response:
        print("cached_response",cached_response)
        return ChatResponse(answer=cached_response, cached=True)
    
    # 2. Get RAG Response
    try:
        answer, sources, tokens = await get_rag_response(query)
        
        # 3. Store in Cache (with usage metadata)
        await set_cache(query, answer, user_id=user_id, tokens=tokens)
        
        return ChatResponse(answer=answer, source_documents=sources, cached=False, tokens=tokens)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/tracker")
async def tracker():
    """Fetch query logs and token usage."""
    try:
        data = await get_tracker_data()
        return {"logs": data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/persona")
async def persona():
    """Fetch top 3 queried topics."""
    try:
        topics = await get_top_topics()
        return {"topics": topics}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
