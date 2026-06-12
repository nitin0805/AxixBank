from db.mongodb import db_client
from langchain_community.chat_models import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

llm = ChatOllama(model="qwen2.5:0.5b", temperature=0, base_url="http://127.0.0.1:11434")

async def get_top_topics():
    """Analyze query_cache to find top 3 queried topics."""
    collection = db_client.async_db["query_cache"]
    cursor = collection.find({}, {"query": 1}).limit(50)
    docs = await cursor.to_list(length=50)
    
    if not docs:
        return ["No queries found yet."]
    
    queries = [doc["query"] for doc in docs]
    queries_text = "\n".join(queries)
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "Analyze the following list of user queries and identify the top 3 most common topics, interests, or themes. Return ONLY the 3 topics as a comma-separated list, nothing else."),
        ("human", "{queries}")
    ])
    
    chain = prompt | llm | StrOutputParser()
    
    try:
        response = await chain.ainvoke({"queries": queries_text})
        topics = [t.strip() for t in response.split(",")]
        return topics[:3]
    except Exception as e:
        print(f"Error extracting topics: {e}")
        return ["General Banking", "Policy Queries", "Account Services"]
