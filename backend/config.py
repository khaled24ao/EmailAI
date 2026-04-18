import os
from typing import Optional


class Config:
    GROQ_API_KEY: Optional[str] = os.getenv("GROQ_API_KEY")
    DEBUG: bool = os.getenv("FLASK_DEBUG", "False").lower() == "true"
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", 5000))
    MODEL: str = os.getenv("MODEL", "llama-3.1-8b-instant")
    MAX_TOKENS: int = int(os.getenv("MAX_TOKENS", 1024))
    TEMPERATURE: float = float(os.getenv("TEMPERATURE", 0.5))

    @classmethod
    def validate(cls):
        errors = []
        if not cls.GROQ_API_KEY:
            errors.append("GROQ_API_KEY is required")
        return errors


config = Config()