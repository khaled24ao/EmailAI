import os
from typing import Optional, List, Dict


class Config:
    """Application configuration loaded from environment variables with sensible defaults."""

    @property
    def GROQ_API_KEY(self) -> Optional[str]:
        return os.getenv("GROQ_API_KEY")

    @property
    def DEBUG(self) -> bool:
        return os.getenv("FLASK_DEBUG", "False").lower() == "true"

    @property
    def HOST(self) -> str:
        return os.getenv("HOST", "0.0.0.0")

    @property
    def PORT(self) -> int:
        return int(os.getenv("PORT", 7860))

    @property
    def MODEL(self) -> str:
        return os.getenv("MODEL", "llama-3.1-8b-instant")

    @property
    def MAX_TOKENS(self) -> int:
        return int(os.getenv("MAX_TOKENS", 1024))

    @property
    def TEMPERATURE(self) -> float:
        return float(os.getenv("TEMPERATURE", 0.5))

    @property
    def REQUEST_MAX_SIZE(self) -> int:
        return int(os.getenv("REQUEST_MAX_SIZE", 1024 * 1024))

    @property
    def CORS_ORIGINS(self) -> List[str]:
        origins = os.getenv("CORS_ORIGINS")
        return origins.split(",") if origins else ["*"]

    @property
    def ENVIRONMENT(self) -> str:
        return os.getenv("ENVIRONMENT", "development")

    @property
    def API_VERSION(self) -> str:
        return os.getenv("API_VERSION", "v1")

    @property
    def LOG_LEVEL(self) -> str:
        return os.getenv("LOG_LEVEL", "INFO")

    @property
    def PROFILE_TOKEN_MAX_AGE(self) -> int:
        return int(os.getenv("PROFILE_TOKEN_MAX_AGE", 3600))

    def validate(self) -> List[str]:
        """Validate that required configuration values are present.

        Returns:
            A list of error message strings. Empty list indicates valid configuration.
        """
        errors: List[str] = []
        if not self.GROQ_API_KEY:
            errors.append("GROQ_API_KEY is required")
        if self.ENVIRONMENT not in ("development", "staging", "production", "testing"):
            errors.append("ENVIRONMENT must be one of: development, staging, production, testing")
        if self.MAX_TOKENS < 1 or self.MAX_TOKENS > 8192:
            errors.append("MAX_TOKENS must be between 1 and 8192")
        if self.TEMPERATURE < 0.0 or self.TEMPERATURE > 2.0:
            errors.append("TEMPERATURE must be between 0.0 and 2.0")
        if self.REQUEST_MAX_SIZE < 1024 or self.REQUEST_MAX_SIZE > 10 * 1024 * 1024:
            errors.append("REQUEST_MAX_SIZE must be between 1KB and 10MB")
        return errors

    def is_production(self) -> bool:
        """Check if running in production environment.

        Returns:
            True if environment is production.
        """
        return self.ENVIRONMENT == "production"

    def is_development(self) -> bool:
        """Check if running in development environment.

        Returns:
            True if environment is development.
        """
        return self.ENVIRONMENT == "development"


config: Config = Config()