"""可本地保存、导入和导出的规则预设。"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .core.errors import RuleValidationError
from .core.rules import validate_rules
from .paths import data_dir
from .storage import read_json, write_json_atomic


class PresetStore:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or data_dir() / "presets.json"
        self._presets: dict[str, list[dict]] = {}
        self.load()

    def load(self) -> None:
        try:
            data = read_json(self.path, {})
        except (OSError, ValueError):
            data = {}
        if not isinstance(data, dict):
            data = {}
        self._presets = {}
        for name, rules in data.items():
            if isinstance(name, str) and isinstance(rules, list):
                try:
                    self._presets[name] = validate_rules(rules)
                except RuleValidationError:
                    continue

    @property
    def names(self) -> list[str]:
        return sorted(self._presets, key=str.casefold)

    def get(self, name: str) -> list[dict]:
        if name not in self._presets:
            raise KeyError(name)
        return [dict(rule) for rule in self._presets[name]]

    def save(self, name: str, rules: list[dict]) -> None:
        name = name.strip()
        if not name or len(name) > 60:
            raise ValueError("预设名称需为 1 到 60 个字符")
        if len(rules) > 50:
            raise ValueError("单个预设最多包含 50 条规则")
        self._presets[name] = validate_rules(rules)
        write_json_atomic(self.path, self._presets)

    def delete(self, name: str) -> None:
        if self._presets.pop(name, None) is not None:
            write_json_atomic(self.path, self._presets)

    def export(self, path: Path, name: str) -> None:
        payload: dict[str, Any] = {
            "format": "rename-preset",
            "version": 1,
            "name": name,
            "rules": self.get(name),
        }
        write_json_atomic(path, payload)

    def import_file(self, path: Path) -> str:
        data = read_json(path)
        if not isinstance(data, dict) or data.get("format") != "rename-preset" or data.get("version") != 1:
            raise ValueError("不是受支持的 Rename 预设文件")
        name = data.get("name")
        rules = data.get("rules")
        if not isinstance(name, str) or not isinstance(rules, list):
            raise ValueError("预设文件缺少名称或规则")
        self.save(name, rules)
        return name
