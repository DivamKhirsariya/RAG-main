import logging
import sys
from src.config import LOG_FILE


def setup_logger():
    logger = logging.getLogger("RAG")
    logger.setLevel(logging.INFO)#sets minimum log level to INFO

    # Prevent duplicate log entries
    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        "[%(levelname)s] %(asctime)s - %(name)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)#sends logs to terminal
    console_handler.setLevel(logging.INFO)#    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # File handler
    file_handler = logging.FileHandler(
        filename=str(LOG_FILE),
        mode="a",
        encoding="utf-8",
    )
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger


logger = setup_logger()
