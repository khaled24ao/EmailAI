import logging
from typing import Optional


_logger_instance: Optional[logging.Logger] = None


def setup_logger(level: Optional[int] = None) -> logging.Logger:
    """Configure and return the application logger.

    Args:
        level: Optional logging level override. If not provided, uses LOG_LEVEL
               from Config or defaults to INFO.

    Returns:
        The configured logger instance.
    """
    global _logger_instance
    if level is None:
        from backend.config import Config
        level_name = Config().LOG_LEVEL
        level = getattr(logging, level_name, logging.INFO)

    _logger_instance = logging.getLogger(__name__)
    logging.basicConfig(
        level=level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    return _logger_instance


logger = setup_logger()