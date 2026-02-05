from langchain_groq import ChatGroq
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_postgres import PGVector
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.docstore.document import Document
from app.core.config import settings

# Initialize Embeddings (Always Google Gemini for now)
embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001", google_api_key=settings.GOOGLE_API_KEY)

# Initialize LLM (Dynamic Selection)
if settings.GROQ_API_KEY:
    print("Initializing LLM: Groq (Llama 3)")
    llm = ChatGroq(
        temperature=0, 
        model_name="llama-3.1-8b-instant", 
        api_key=settings.GROQ_API_KEY
    )
else:
    print("Initializing LLM: Google Gemini (Fallback)")
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.0-flash",
        google_api_key=settings.GOOGLE_API_KEY,
        temperature=0
    )

# Text Splitter
text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)

_vector_store = None

def get_vector_store():
    global _vector_store
    if _vector_store is None:
        # Note: connection_string is synchronous for PGVector
        connection_string = settings.DATABASE_URL.replace("postgresql+asyncpg", "postgresql+psycopg")
        _vector_store = PGVector(
            embeddings=embeddings,
            collection_name="documents",
            connection=connection_string,
            use_jsonb=True,
        )
    return _vector_store

async def add_document_to_vector_store(content: str, metadata: dict):
    vector_store = get_vector_store()
    docs = [Document(page_content=content, metadata=metadata)]
    splits = text_splitter.split_documents(docs)
    vector_store.add_documents(splits)

def get_rag_chain(history: str):
    vector_store = get_vector_store()
    retriever = vector_store.as_retriever()
    
    # Fine-tuned prompt: Helper to Gemini context
    template = """You are a helpful assistant working in coordination with the Gemini Core processing engine.
    The Gemini Core has retrieved the following relevant context for you to synthesize:
    {context}

    Your goal is to present this information clearly to the user. Acknowledge the data source implicitly by being precise.
    
    Current conversation:
    {history}
    
    Question: {question}
    """
    prompt = ChatPromptTemplate.from_template(template)
    
    chain = (
        {"context": retriever, "question": RunnablePassthrough(), "history": lambda x: history}
        | prompt
        | llm
        | StrOutputParser()
    )
    return chain

def get_simple_chat_chain(history: str):
    """Fallback chain for simple chat without RAG context"""
    # Fine-tuned prompt: Awaiting Gemini data
    template = """You are a helpful assistant. You work alongside the Gemini Core system.
    Currently, the Gemini Core has not provided specific document context for this query, so provide a helpful response based on your general knowledge.
    Remain polite and efficient.

    Current conversation:
    {history}
    
    Question: {question}
    """
    prompt = ChatPromptTemplate.from_template(template)
    
    chain = (
        {"question": RunnablePassthrough(), "history": lambda x: history}
        | prompt
        | llm
        | StrOutputParser()
    )
    return chain
