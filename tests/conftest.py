"""测试共享工厂。"""

from __future__ import annotations

from pathlib import Path

import pytest

from rename_app.core.models import FileItem


@pytest.fixture(autouse=True)
def isolated_data_dir(tmp_path, monkeypatch):
    monkeypatch.setenv("RENAME_DATA_DIR", str(tmp_path / "user-data"))


@pytest.fixture
def make_item(tmp_path):
    def factory(name: str, selected: bool = True, content: str = "x") -> FileItem:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        stat = path.stat()
        return FileItem(path, str(path.relative_to(tmp_path)), name, stat.st_size, stat.st_mtime, stat.st_ctime, stat.st_atime, selected)
    return factory
