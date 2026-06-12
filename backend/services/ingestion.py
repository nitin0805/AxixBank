import os
import pickle
from langchain_community.document_loaders import UnstructuredFileLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import OllamaEmbeddings
from langchain_mongodb import MongoDBAtlasVectorSearch
from langchain_core.vectorstores import InMemoryVectorStore
from db.mongodb import db_client

_local_store = None
MOCK_VECTOR_STORE_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), 
    "data", 
    "mock_vector_store.pkl"
)

def get_vector_store():
    global _local_store
    embeddings = OllamaEmbeddings(model="nomic-embed-text", base_url="http://127.0.0.1:11434")
    
    if getattr(db_client, "is_mock", False):
        if _local_store is not None:
            return _local_store
            
        # Load from disk if exists
        _local_store = InMemoryVectorStore(embeddings)
        if os.path.exists(MOCK_VECTOR_STORE_PATH):
            try:
                with open(MOCK_VECTOR_STORE_PATH, "rb") as f:
                    store_data = pickle.load(f)
                    _local_store.store = store_data
                print(f"Loaded local persistent vector store from {MOCK_VECTOR_STORE_PATH}")
            except Exception as e:
                print(f"Error loading local persistent vector store: {e}")
                
        # Override add_documents to persist on disk on every ingestion
        original_add_docs = _local_store.add_documents
        def mock_add_documents(documents, **kwargs):
            res = original_add_docs(documents, **kwargs)
            try:
                os.makedirs(os.path.dirname(MOCK_VECTOR_STORE_PATH), exist_ok=True)
                with open(MOCK_VECTOR_STORE_PATH, "wb") as f:
                    pickle.dump(_local_store.store, f)
                print(f"Persisted local vector store of size {len(_local_store.store)} to {MOCK_VECTOR_STORE_PATH}")
            except Exception as e:
                print(f"Error persisting local vector store: {e}")
            return res
            
        _local_store.add_documents = mock_add_documents
        return _local_store
    else:
        collection = db_client.sync_db["vector_search"]
        vector_store = MongoDBAtlasVectorSearch(
            collection=collection,
            embedding=embeddings,
            index_name="vector_index",
            relevance_score_fn="cosine",
        )
        return vector_store

async def process_and_ingest_file(filepath: str, filename: str):
    print(f"Loading {filename}...")
    loader = UnstructuredFileLoader(filepath)
    docs = loader.load()
    
    print(f"Loaded {len(docs)} document(s) from {filename}. Splitting...")
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    splits = text_splitter.split_documents(docs)
    
    for split in splits:
        split.metadata["source"] = filename
        
    print(f"Created {len(splits)} splits. Embedding and storing...")
    
    vector_store = get_vector_store()
    vector_store.add_documents(splits)
    
    return {"message": f"Successfully ingested {len(splits)} chunks from {filename}"}
