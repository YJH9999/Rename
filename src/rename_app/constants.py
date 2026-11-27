"""应用常量与打包资源定位。"""

from __future__ import annotations

import sys
from pathlib import Path

APP_NAME = "Rename"
APP_DISPLAY_NAME = "批量重命名工具"
ORG_NAME = "YJH9999"
REPOSITORY_URL = "https://github.com/YJH9999/Rename"
USER_AGENT = f"{APP_NAME}/2.0"


def resource_path(*parts: str) -> Path:
    """同时支持源码运行和 PyInstaller 冻结后的资源目录。"""
    root = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[2]))
    if hasattr(sys, "_MEIPASS"):
        return root.joinpath("rename_app", *parts)
    return root.joinpath("src", "rename_app", *parts)
