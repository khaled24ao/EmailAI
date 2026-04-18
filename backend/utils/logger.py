import logging
import os

logger = logging.getLogger(__name__)

def setup_logger():
    level = logging.INFO
    if os.getenv("DEBUG"):
        level = logging.DEBUG
    
    logging.basicConfig(
        level=level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    return logger

logger = setup_logger()