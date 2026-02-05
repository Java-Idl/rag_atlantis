import os
from typing import List
from fastapi import UploadFile, HTTPException
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document as LangchainDocument
from app.core.config import get_settings
import tempfile

settings = get_settings()

async def process_file(file: UploadFile) -> List[LangchainDocument]:
    """
    Process an uploaded file (PDF or Text) and return a list of Langchain Documents.
    """
    
    # Save uploaded file temporarily
    suffix = os.path.splitext(file.filename)[1]
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        documents = []
        if suffix.lower() == ".pdf":
            loader = PyPDFLoader(tmp_path)
            documents = loader.load()
        elif suffix.lower() in [".txt", ".md"]:
            loader = TextLoader(tmp_path)
            documents = loader.load()
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format. Please upload PDF or Text file.")
        
        # Split text into chunks
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            separators=["\n\n", "\n", " ", ""]
        )
        split_docs = text_splitter.split_documents(documents)
        
        return split_docs

    finally:
        # Clean up temp file
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
