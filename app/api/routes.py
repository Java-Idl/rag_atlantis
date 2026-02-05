from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.db_models import Conversation
from app.services.file_processing import process_file
from app.services.rag_chain import RAGService
from pydantic import BaseModel

router = APIRouter()

class ChatRequest(BaseModel):
    message: str
    conversation_id: int | None = None
    session_id: str | None = None

class ChatResponse(BaseModel):
    response: str
    conversation_id: int

@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest, db: AsyncSession = Depends(get_db)):
    rag_service = RAGService(db)
    
    # Create conversation if new
    if not request.conversation_id:
        conversation = Conversation(session_id=request.session_id)
        db.add(conversation)
        await db.commit()
        await db.refresh(conversation)
        conversation_id = conversation.id
    else:
        # Verify conversation exists
        result = await db.execute(select(Conversation).where(Conversation.id == request.conversation_id))
        conversation = result.scalar_one_or_none()
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        conversation_id = conversation.id
    
    response_text = await rag_service.chat(request.message, conversation_id, request.session_id)
    
    return ChatResponse(response=response_text, conversation_id=conversation_id)

@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    session_id: str = Form(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        documents = await process_file(file)
        rag_service = RAGService(db)
        await rag_service.add_documents(documents, session_id)
        
        return {"message": "File processed and added to context", "chunks": len(documents)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
