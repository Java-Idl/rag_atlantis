from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from pydantic import BaseModel
from typing import List, Optional
import uuid

from app.core.database import get_session
from app.models.models import Conversation, Message
from app.services.rag_service import get_rag_chain, get_simple_chat_chain

router = APIRouter()

class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[uuid.UUID] = None

class ChatResponse(BaseModel):
    response: str
    conversation_id: uuid.UUID

@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    session: AsyncSession = Depends(get_session)
):
    # Get or create conversation
    if request.conversation_id:
        conversation = await session.get(Conversation, request.conversation_id)
        if not conversation:
             conversation = Conversation(id=request.conversation_id)
             session.add(conversation)
             await session.commit()
             await session.refresh(conversation)
    else:
        conversation = Conversation()
        session.add(conversation)
        await session.commit()
        await session.refresh(conversation)

    # Retrieve history
    result = await session.execute(
        select(Message).where(Message.conversation_id == conversation.id).order_by(Message.created_at)
    )
    messages = result.scalars().all()
    history_str = "\n".join([f"{msg.sender}: {msg.content}" for msg in messages])

    # Try RAG first, fall back to simple chat if it fails (e.g. rate limit)
    try:
        rag_chain = get_rag_chain(history_str)
        response_text = rag_chain.invoke(request.message)
    except Exception as e:
        print(f"RAG failed (likely rate limit), falling back to simple chat. Error: {e}")
        try:
             simple_chain = get_simple_chat_chain(history_str)
             response_text = simple_chain.invoke(request.message)
        except Exception as e2:
             response_text = f"Error processing request: {str(e)} \nFallback failed: {str(e2)}"

    # Save messages to DB
    user_msg = Message(conversation_id=conversation.id, content=request.message, sender="user")
    bot_msg = Message(conversation_id=conversation.id, content=response_text, sender="bot")
    
    session.add(user_msg)
    session.add(bot_msg)
    await session.commit()
    
    return ChatResponse(response=response_text, conversation_id=conversation.id)
