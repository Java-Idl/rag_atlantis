from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.core.config import get_settings
from app.api.routes import router as api_router
from app.core.database import init_db

settings = get_settings()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize DB (create tables)
    await init_db()
    yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    lifespan=lifespan
)

app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/")
async def root():
    return {"message": "RAG Chatbot API is running", "provider": settings.LLM_PROVIDER}
