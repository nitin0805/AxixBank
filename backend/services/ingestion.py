import os
from langchain_community.document_loaders import UnstructuredFileLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import OllamaEmbeddings
from langchain_mongodb import MongoDBAtlasVectorSearch
from db.mongodb import db_client

# We use the sync client for MongoDBAtlasVectorSearch as it often expects standard PyMongo Collections
def get_vector_store():
    collection = db_client.sync_db["vector_search"]
    embeddings = OllamaEmbeddings(model="nomic-embed-text")
    
    vector_store = MongoDBAtlasVectorSearch(
        collection=collection,
        embedding=embeddings,
        index_name="vector_index",
        relevance_score_fn="cosine",
    )
    return vector_store

async def process_and_ingest_file(filepath: str, filename: str):
    print(f"Loading {filename}...")
    # Unstructured automatically handles pdf, docx, etc.
    loader = UnstructuredFileLoader(filepath)
    docs = loader.load()
    
    print(f"Loaded {len(docs)} document(s) from {filename}. Splitting...")
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    splits = text_splitter.split_documents(docs)
    
    for split in splits:
        split.metadata["source"] = filename
        
    print(f"Created {len(splits)} splits. Embedding and storing in MongoDB...")
    
    vector_store = get_vector_store()
    vector_store.add_documents(splits)
    
    return {"message": f"Successfully ingested {len(splits)} chunks from {filename}"}
