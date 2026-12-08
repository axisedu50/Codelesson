"""Logging utilities for Codelesson."""

import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Optional


def get_llm_logger(log_dir: Optional[str] = None) -> logging.Logger:
    """Configure and return the dedicated LLM call logger."""
    resolved_dir = Path(log_dir or os.getenv("LOG_DIR", "logs"))
    resolved_dir.mkdir(parents=True, exist_ok=True)
    date_tag = datetime.now().strftime("%Y%m%d")
    log_path = resolved_dir / f"llm_calls_{date_tag}.log"

    logger = logging.getLogger("codelesson.llm")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    # Replace existing file handlers when reconfigured with a new directory
    for handler in list(logger.handlers):
        if isinstance(handler, logging.FileHandler):
            handler.close()
            logger.removeHandler(handler)

    file_handler = logging.FileHandler(log_path, encoding="utf-8")
    file_handler.setFormatter(
        logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
    )
    logger.addHandler(file_handler)
    return logger


def get_app_logger(verbose: bool = False) -> logging.Logger:
    """Return the application console logger."""
    logger = logging.getLogger("codelesson.app")
    logger.setLevel(logging.DEBUG if verbose else logging.INFO)
    logger.propagate = False
    if not logger.handlers:
        stream_handler = logging.StreamHandler()
        stream_handler.setFormatter(logging.Formatter("%(levelname)s: %(message)s"))
        logger.addHandler(stream_handler)
    return logger
