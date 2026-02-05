from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.api import chat, upload
from app.core.database import init_db

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await init_db()
    yield
    # Shutdown

app = FastAPI(title="RAG Chatbot API", lifespan=lifespan)

app.include_router(chat.router, prefix="/api", tags=["chat"])
app.include_router(upload.router, prefix="/api", tags=["upload"])

@app.get("/")
async def root():
    return {"message": "RAG Chatbot API is running"}
