from langchain_community.chat_models import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from services.ingestion import get_vector_store
from services.tracker import count_tokens

# Use qwen2.5:0.5b for testing as it's smaller
llm = ChatOllama(model="qwen2.5:0.5b", temperature=0, base_url="http://127.0.0.1:11434")

system_prompt = (
    "You are an assistant for Axis Bank's policy query answering. "
    "You MUST use the following pieces of retrieved context to answer the question. "
    "If the answer is not contained in the context, you MUST say that you don't know. "
    "Do not hallucinate or use outside information. Use concise but informative sentences."
    "\n\nContext:\n"
    "{context}"
)

prompt = ChatPromptTemplate.from_messages([
    ("system", system_prompt),
    ("human", "{input}"),
])

def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

async def get_rag_response(query: str):
    vector_store = get_vector_store()
    retriever = vector_store.as_retriever(search_kwargs={"k": 3})
    
    # We retrieve the docs separately to extract sources
    docs = await retriever.ainvoke(query)
    
    source_documents = []
    for doc in docs:
        source_documents.append(doc.metadata.get("source", "Unknown"))
    
    # Create LCEL chain
    rag_chain = (
        {"context": lambda x: format_docs(docs), "input": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )
    
    answer = await rag_chain.ainvoke(query)
    
    # Calculate tokens
    prompt_tokens = count_tokens(system_prompt + query)
    completion_tokens = count_tokens(answer)
    total_tokens = prompt_tokens + completion_tokens
    
    return answer, list(set(source_documents)), total_tokens
