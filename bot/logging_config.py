import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


LOG_FILE_NAME = "bot.log"


def setup_logging() -> None:
    """
    Configure application-wide logging.

    - Logs to bot.log in the project root
    - Logs to stderr
    - Uses INFO level by default
    """
    root_logger = logging.getLogger()

    # Avoid adding handlers multiple times if setup_logging is called repeatedly
    if root_logger.handlers:
        return

    root_logger.setLevel(logging.INFO)

    # bot.log lives in the project root (one level above the bot package)
    project_root = Path(__file__).resolve().parent.parent
    log_file_path = project_root / LOG_FILE_NAME

    formatter = logging.Formatter(
        "%(asctime)s - %(levelname)s - %(name)s - %(message)s"
    )

    file_handler = RotatingFileHandler(
        log_file_path,
        maxBytes=1_000_000,
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)

    stream_handler = logging.StreamHandler()
    stream_handler.setLevel(logging.INFO)
    stream_handler.setFormatter(formatter)

    root_logger.addHandler(file_handler)
    root_logger.addHandler(stream_handler)

