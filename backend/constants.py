"""Constants used throughout the EmailAI application.

This module centralizes all magic strings, numbers, and configuration defaults
that are referenced in multiple places throughout the codebase.
"""

from typing import Final


# --- API Configuration ---
API_PREFIX: Final[str] = "/api"
API_VERSION_PREFIX: Final[str] = "/v1"
API_V1_PREFIX: Final[str] = f"{API_PREFIX}{API_VERSION_PREFIX}"


# --- Route Paths ---
ROUTE_HEALTH: Final[str] = f"{API_PREFIX}/health"
ROUTE_GENERATE: Final[str] = f"{API_V1_PREFIX}/generate"
ROUTE_ROOT: Final[str] = "/"


# --- Email Generation Limits ---
MAX_TOPIC_LENGTH: Final[int] = 200
MAX_POINTS_LENGTH: Final[int] = 500
MAX_INPUT_TOTAL_LENGTH: Final[int] = 1024
MIN_OUTPUT_WORD_COUNT: Final[int] = 10
MAX_OUTPUT_WORD_COUNT: Final[int] = 1000


# --- Valid Option Values ---
VALID_TONES: Final[list[str]] = ["professional", "friendly", "formal"]
VALID_LANGUAGES: Final[list[str]] = ["en", "ar"]


# --- Content Safety ---
FORBIDDEN_PATTERNS: Final[list[str]] = [
    r"<script[^>]*>.*?</script>",
    r"javascript:",
    r"vbscript:",
    r"on\w+\s*=",
    r"data:text/html",
]
MAX_JSON_EXTRACT_ATTEMPTS: Final[int] = 3


# --- API Response Messages ---
ERROR_TOPIC_REQUIRED: Final[str] = "Topic is required"
ERROR_TOPIC_TOO_LONG: Final[str] = "Topic must be 200 characters or less"
ERROR_POINTS_TOO_LONG: Final[str] = "Points must be 500 characters or less"
ERROR_TONE_INVALID: Final[str] = "Tone must be one of: {valid_tones}"
ERROR_LANGUAGE_INVALID: Final[str] = "Language must be one of: {valid_languages}"
ERROR_AI_GENERATION: Final[str] = "Failed to generate email"
ERROR_INVALID_RESPONSE_FORMAT: Final[str] = "Invalid response format from AI service"
ERROR_INTERNAL_SERVER: Final[str] = "Internal server error"
ERROR_REQUEST_TOO_LARGE: Final[str] = "Request payload too large"
ERROR_VALIDATION_FAILED: Final[str] = "Validation failed"


# --- HTTP Status Codes ---
HTTP_200_OK: Final[int] = 200
HTTP_201_CREATED: Final[int] = 201
HTTP_400_BAD_REQUEST: Final[int] = 400
HTTP_401_UNAUTHORIZED: Final[int] = 401
HTTP_403_FORBIDDEN: Final[int] = 403
HTTP_404_NOT_FOUND: Final[int] = 404
HTTP_413_REQUEST_ENTITY_TOO_LARGE: Final[int] = 413
HTTP_422_UNPROCESSABLE_ENTITY: Final[int] = 422
HTTP_500_INTERNAL_SERVER_ERROR: Final[int] = 500
HTTP_503_SERVICE_UNAVAILABLE: Final[int] = 503


# --- Security Headers ---
SECURITY_HEADERS: Final[dict[str, str]] = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "X-XSS-Protection": "1; mode=block",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": "geolocation=(), microphone=(), camera=()",
}


# --- CSP Template (with placeholders) ---
CSP_TEMPLATE: Final[str] = (
    "default-src 'self'; "
    "script-src 'self' 'unsafe-inline' 'unsafe-eval' https:; "
    "style-src 'self' 'unsafe-inline' https:; "
    "img-src 'self' data: https:; "
    "font-src 'self' data: https:; "
    "connect-src 'self' api.groq.com https:; "
    "frame-ancestors 'none'; "
    "base-uri 'self'; "
    "form-action 'self';"
)


# --- AI Service Configuration ---
AI_DEFAULT_MODEL: Final[str] = "llama-3.1-8b-instant"
AI_DEFAULT_TEMPERATURE: Final[float] = 0.5
AI_DEFAULT_MAX_TOKENS: Final[int] = 1024
AI_MIN_TEMPERATURE: Final[float] = 0.0
AI_MAX_TEMPERATURE: Final[float] = 2.0
AI_MIN_MAX_TOKENS: Final[int] = 1
AI_MAX_MAX_TOKENS: Final[int] = 8192


# --- Logging ---
LOG_FORMAT: Final[str] = (
    "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
LOG_DEFAULT_LEVEL: Final[str] = "INFO"


# --- Misc ---
APP_NAME: Final[str] = "EmailAI"
APP_VERSION: Final[str] = "1.0.0"
JSON_INDENT: Final[int] = 2
