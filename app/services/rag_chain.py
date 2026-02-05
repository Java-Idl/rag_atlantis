from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain_core.messages import HumanMessage, AIMessage

from app.core.config import get_settings
from app.models.db_models import Document as DBDocument, Message as DBMessage, Conversation
from app.services.file_processing import process_file

settings = get_settings()

def get_embeddings():
    if settings.LLM_PROVIDER == "gemini":
        return GoogleGenerativeAIEmbeddings(model="models/text-embedding-004", google_api_key=settings.GOOGLE_API_KEY)
    else:
        return OpenAIEmbeddings(api_key=settings.OPENAI_API_KEY)

def get_llm():
    if settings.LLM_PROVIDER == "gemini":
        return ChatGoogleGenerativeAI(model=settings.LLM_MODEL, google_api_key=settings.GOOGLE_API_KEY, convert_system_message_to_human=True)
    else:
        return ChatOpenAI(model="gpt-3.5-turbo", api_key=settings.OPENAI_API_KEY)

class RAGService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.embeddings = get_embeddings()
        self.llm = get_llm()

    async def add_documents(self, documents: List[any], session_id: str = None):
        """Standardizes documents and adds them to pgvector."""
        for doc in documents:
            vector = await self.embeddings.aembed_query(doc.page_content)
            db_doc = DBDocument(
                filename=doc.metadata.get("source", "unknown"),
                content=doc.page_content,
                embedding=vector,
                session_id=session_id
            )
            self.db.add(db_doc)
        await self.db.commit()

    async def get_history(self, conversation_id: int) -> List[any]:
        result = await self.db.execute(
            select(DBMessage).where(DBMessage.conversation_id == conversation_id).order_by(DBMessage.created_at)
        )
        messages = result.scalars().all()
        chat_history = []
        for msg in messages:
            if msg.role == "user":
                chat_history.append(HumanMessage(content=msg.content))
            else:
                chat_history.append(AIMessage(content=msg.content))
        return chat_history

    async def retrieve_documents(self, query: str, session_id: str = None, k: int = 4):
        query_vector = await self.embeddings.aembed_query(query)
        
        stmt = select(DBDocument).order_by(
            DBDocument.embedding.l2_distance(query_vector)
        ).limit(k)
        
        if session_id:
            stmt = stmt.where(DBDocument.session_id == session_id)
            
        result = await self.db.execute(stmt)
        docs = result.scalars().all()
        return "\n\n".join([doc.content for doc in docs])

    async def chat(self, query: str, conversation_id: int, session_id: str = None):
        # 1. Retrieve context
        context = await self.retrieve_documents(query, session_id)
        
        # 2. Get history
        history = await self.get_history(conversation_id)
        
        # 3. Construct prompt
        template = """Answer the question based only on the following context and chat history:
        
        Context:
        {context}
        
        Question: {question}
        """
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a helpful assistant. Use the provided context to answer questions."),
            MessagesPlaceholder(variable_name="history"),
            ("user", template)
        ])
        
        # 4. Generate response
        chain = prompt | self.llm | StrOutputParser()
        
        response = await chain.ainvoke({
            "context": context,
            "history": history,
            "question": query
        })
        
        # 5. Save to DB
        user_msg = DBMessage(conversation_id=conversation_id, role="user", content=query)
        ai_msg = DBMessage(conversation_id=conversation_id, role="assistant", content=response)
        
        self.db.add(user_msg)
        self.db.add(ai_msg)
        await self.db.commit()
        
        return response
