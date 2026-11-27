"""文件枚举、自然排序和显示筛选。"""

from __future__ import annotations

import os
import re
from pathlib import Path

from .models import FileItem


def natural_key(value: str) -> tuple[tuple[int, object], ...]:
    """自然排序，并避免数字片段与文本片段直接比较。"""
    return tuple(
        (1, int(part)) if part.isdigit() else (0, part.casefold())
        for part in re.split(r"(\d+)", value)
    )


def _is_hidden(path: Path) -> bool:
    if path.name.startswith("."):
        return True
    if os.name == "nt":
        try:
            import ctypes
            attrs = ctypes.windll.kernel32.GetFileAttributesW(str(path))
            return attrs != -1 and bool(attrs & 0x2)
        except (OSError, AttributeError):
            pass
    return False


def _item(path: Path, root: Path) -> FileItem | None:
    try:
        stat = path.stat()
    except OSError:
        return None
    return FileItem(
        path=path,
        relative_path=str(path.relative_to(root)),
        name=path.name,
        size=stat.st_size,
        mtime=stat.st_mtime,
        ctime=stat.st_ctime,
        atime=stat.st_atime,
    )


def list_files(
    folder: str | Path,
    include_subfolders: bool = False,
    include_hidden: bool = False,
) -> list[FileItem]:
    """枚举普通文件；权限错误、消失文件和符号链接目录会被安全跳过。"""
    root = Path(folder).expanduser().resolve()
    if not root.is_dir():
        raise NotADirectoryError(str(root))
    result: list[FileItem] = []
    if include_subfolders:
        for current, directories, filenames in os.walk(root, followlinks=False):
            current_path = Path(current)
            directories[:] = sorted(
                (name for name in directories if include_hidden or not _is_hidden(current_path / name)),
                key=lambda value: natural_key(value),
            )
            for name in filenames:
                path = current_path / name
                if not include_hidden and _is_hidden(path):
                    continue
                try:
                    if not path.is_file() or path.is_symlink():
                        continue
                except OSError:
                    continue
                item = _item(path, root)
                if item:
                    result.append(item)
    else:
        with os.scandir(root) as entries:
            for entry in entries:
                path = Path(entry.path)
                try:
                    if not entry.is_file(follow_symlinks=False):
                        continue
                except OSError:
                    continue
                if not include_hidden and _is_hidden(path):
                    continue
                item = _item(path, root)
                if item:
                    result.append(item)
    return sorted(result, key=lambda item: natural_key(item.relative_path))


def filter_files(files: list[FileItem], query: str = "", extensions: str = "") -> list[FileItem]:
    """按名称子串与逗号分隔的扩展名过滤，不改动原列表。"""
    query = query.strip().casefold()
    allowed = {
        value.strip().lower().lstrip(".")
        for value in re.split(r"[,，;；\s]+", extensions)
        if value.strip()
    }
    return [
        item for item in files
        if (not query or query in item.relative_path.casefold())
        and (not allowed or item.path.suffix.lower().lstrip(".") in allowed)
    ]


def sort_files(files: list[FileItem], mode: str = "name", descending: bool = False) -> list[FileItem]:
    keys = {
        "name": lambda item: (natural_key(str(item.path.parent)), natural_key(item.name)),
        "mtime": lambda item: (item.mtime, natural_key(item.relative_path)),
        "size": lambda item: (item.size, natural_key(item.relative_path)),
    }
    if mode not in keys:
        raise ValueError(f"不支持的排序方式：{mode}")
    return sorted(files, key=keys[mode], reverse=descending)
