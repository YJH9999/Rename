"""用户数据目录。测试可通过 RENAME_DATA_DIR 完全隔离。"""

from __future__ import annotations

import os
from pathlib import Path


def data_dir() -> Path:
    override = os.environ.get("RENAME_DATA_DIR")
    if override:
        return Path(override).expanduser().resolve()
    local = os.environ.get("LOCALAPPDATA")
    return Path(local) / "RenameTool" if local else Path.home() / ".rename-tool"


def undo_dir() -> Path:
    return data_dir() / "undo"


def transaction_dir() -> Path:
    return data_dir() / "transactions"


def log_dir() -> Path:
    return data_dir() / "logs"
