"""受限大小的本地日志，不记录文件内容或敏感配置。"""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler

from .paths import log_dir


def configure_logging() -> logging.Logger:
    directory = log_dir()
    directory.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("rename_app")
    logger.setLevel(logging.INFO)
    if logger.handlers:
        return logger
    handler = RotatingFileHandler(
        directory / "rename.log", maxBytes=512_000, backupCount=2, encoding="utf-8",
    )
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    logger.addHandler(handler)
    logger.addHandler(logging.NullHandler())
    return logger
