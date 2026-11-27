"""经过校验且可容错的应用设置。"""

from __future__ import annotations

import copy
from dataclasses import dataclass, field
from typing import Any

from .paths import data_dir
from .storage import read_json, write_json_atomic

DEFAULT_CONFIG: dict[str, Any] = {
    "schema_version": 2,
    "theme": "system",
    "language": "zh-CN",
    "font_family": "Microsoft YaHei UI",
    "font_size": 11,
    "include_subfolders": False,
    "include_hidden": False,
    "keep_extensions": True,
    "auto_resolve": True,
    "sort_mode": "name",
    "sort_descending": False,
    "window_geometry": "1280x780",
    "recent_folders": [],
    "rules": [],
}


@dataclass
class ConfigStore:
    path: Any = None
    values: dict[str, Any] = field(default_factory=lambda: copy.deepcopy(DEFAULT_CONFIG))

    def __post_init__(self) -> None:
        if self.path is None:
            self.path = data_dir() / "config.json"
        self.load()

    def load(self) -> None:
        try:
            loaded = read_json(self.path, {})
        except (OSError, ValueError):
            loaded = {}
        if not isinstance(loaded, dict):
            loaded = {}
        merged = copy.deepcopy(DEFAULT_CONFIG)
        for key in DEFAULT_CONFIG:
            if key in loaded:
                merged[key] = loaded[key]
        self.values = self._validate(merged)

    def _validate(self, values: dict[str, Any]) -> dict[str, Any]:
        if values["theme"] not in {"system", "dark", "light"}:
            values["theme"] = "system"
        if values["language"] not in {"zh-CN", "zh-TW", "en", "ja"}:
            values["language"] = "zh-CN"
        try:
            values["font_size"] = min(20, max(9, int(values["font_size"])))
        except (TypeError, ValueError):
            values["font_size"] = 11
        if values["sort_mode"] not in {"name", "mtime", "size"}:
            values["sort_mode"] = "name"
        for key in ("include_subfolders", "include_hidden", "keep_extensions", "auto_resolve", "sort_descending"):
            values[key] = bool(values[key])
        if not isinstance(values["font_family"], str) or not values["font_family"].strip():
            values["font_family"] = "Microsoft YaHei UI"
        if not isinstance(values["recent_folders"], list):
            values["recent_folders"] = []
        values["recent_folders"] = [str(item) for item in values["recent_folders"] if isinstance(item, str)][:10]
        if not isinstance(values["rules"], list):
            values["rules"] = []
        values["schema_version"] = 2
        return values

    def save(self) -> None:
        write_json_atomic(self.path, self.values)

    def remember_folder(self, folder: str) -> None:
        recent = [folder, *(item for item in self.values["recent_folders"] if item != folder)]
        self.values["recent_folders"] = recent[:10]
        self.save()
