from typing import Tuple

from dotenv import load_dotenv
import os

from backend.app import create_app
from flask_cors import CORS


def _load_environment() -> None:
    """Load environment variables from .env file in the project root."""
    project_root = os.path.dirname(os.path.abspath(__file__))
    env_path = os.path.join(project_root, ".env")
    load_dotenv(env_path)


def _get_server_config() -> Tuple[str, int, bool]:
    """Retrieve server configuration from environment variables.

    Returns:
        Tuple of (host, port, debug_mode).
    """
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 7860))
    debug = os.getenv("FLASK_DEBUG", "False").lower() == "true"
    return host, port, debug


_load_environment()
app = create_app()

# تم تعديل الـ CORS هنا لحماية الـ API وتحديد النطاقات المسموحة
allowed_origins = os.getenv(
    "ALLOWED_ORIGINS",
    "http://localhost:3000,http://localhost:7860"
).split(",")

CORS(
    app,
    resources={r"/api/*": {"origins": allowed_origins}},
    supports_credentials=True,
    allow_headers=["Content-Type", "Authorization"],
    methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
)

if __name__ == "__main__":
    host, port, debug = _get_server_config()
    app.run(host=host, port=port, debug=debug)
