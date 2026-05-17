"""Logging helpers."""

from __future__ import annotations

import logging
from pathlib import Path

from .paths import logs_dir


def configure_logging(name: str = "rain_problem", level: int = logging.INFO) -> logging.Logger:
    """Configure a file-backed logger and return it."""
    logger = logging.getLogger(name)
    logger.setLevel(level)
    if not logger.handlers:
        log_path = logs_dir() / "rain_problem.log"
        handler = logging.FileHandler(log_path, encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
        logger.addHandler(handler)
    return logger
