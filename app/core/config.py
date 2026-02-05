from pydantic_settings import BaseSettings

from typing import Optional

class Settings(BaseSettings):
    GROQ_API_KEY: Optional[str] = None
    GOOGLE_API_KEY: str
    DATABASE_URL: str

    class Config:
        env_file = ".env"

settings = Settings()
