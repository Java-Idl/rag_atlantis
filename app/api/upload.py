from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_session
from app.models.models import Document as DocumentModel
from app.services.file_service import process_file
from app.services.rag_service import add_document_to_vector_store

router = APIRouter()

@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    session: AsyncSession = Depends(get_session)
):
    # Process file content
    content = await process_file(file)
    if not content:
        raise HTTPException(status_code=400, detail="Empty file or could not extract text")
        
    # Add to Vector Store
    try:
        await add_document_to_vector_store(content, {"filename": file.filename})
    except Exception as e:
         raise HTTPException(status_code=500, detail=f"Error adding to vector store: {str(e)}")

    # Save metadata to DB
    doc = DocumentModel(filename=file.filename)
    session.add(doc)
    await session.commit()
    await session.refresh(doc)
    
    return {"id": doc.id, "filename": doc.filename, "message": "File uploaded and processed successfully"}
