import logging
from logging.handlers import RotatingFileHandler
import os

def get_logger(name: str = "app"):
    """
    Returns a configured logger with rotation.
    - maxBytes: 10 MB per file
    - backupCount: keeps 10 rotated files
    """
    log_dir = "logs"

    running_in_azure = "SCM_DO_BUILD_DURING_DEPLOYMENT" in os.getenv("", "")

    if running_in_azure:
        log_dir = "/home/logs"

    os.makedirs(log_dir, exist_ok=True)

    LOG_FILE = os.path.join(log_dir, "app.log")


    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)  # Capture level log

    if not logger.handlers:
        handler = RotatingFileHandler(
            LOG_FILE,
            maxBytes=10 * 1024 * 1024,  # 10 MB
            backupCount=5
        )

        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
        )
        handler.setFormatter(formatter)

        logger.addHandler(handler)

    return logger