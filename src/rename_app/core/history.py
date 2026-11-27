"""兼容旧版日志格式的撤销历史。"""

from __future__ import annotations

import datetime as dt
import json
import uuid
from pathlib import Path

from ..paths import undo_dir
from ..storage import write_json_atomic
from .errors import HistoryError
from .models import PlanItem, UndoResult
from .operations import execute_plan


class HistoryStore:
    def __init__(self, directory: Path | None = None) -> None:
        self.directory = directory or undo_dir()

    def _logs(self) -> list[Path]:
        if not self.directory.is_dir():
            return []
        logs = list(self.directory.glob("undo_*.json"))
        return sorted(logs, key=lambda path: path.stat().st_mtime_ns, reverse=True)

    def save(self, items: list[PlanItem]) -> Path:
        if not items:
            raise ValueError("不能保存空的重命名记录")
        self.directory.mkdir(parents=True, exist_ok=True)
        now = dt.datetime.now()
        path = self.directory / f"undo_{now:%Y%m%d_%H%M%S}_{uuid.uuid4().hex[:8]}.json"
        payload = {
            "version": 1,
            "timestamp": now.isoformat(timespec="seconds"),
            "entries": [{"old": str(item.source), "new": str(item.target)} for item in items],
        }
        write_json_atomic(path, payload)
        return path

    def latest(self) -> Path | None:
        logs = self._logs()
        return logs[0] if logs else None

    def undo_latest(self) -> UndoResult:
        path = self.latest()
        if path is None:
            return UndoResult()
        try:
            with path.open("r", encoding="utf-8-sig") as handle:
                payload = json.load(handle)
            entries = payload["entries"]
            if not isinstance(entries, list):
                raise TypeError("entries 必须是列表")
            plan = [PlanItem(Path(entry["new"]), Path(entry["old"])) for entry in entries]
        except (OSError, ValueError, TypeError, KeyError) as exc:
            raise HistoryError(f"撤销记录损坏或不可读：{path.name}：{exc}") from exc
        if not plan:
            raise HistoryError("最新撤销记录不包含任何文件")
        execution = execute_plan(plan)
        result = UndoResult(log_path=path)
        if execution.errors:
            result.errors = [error.message for error in execution.errors]
            return result
        result.restored = len(execution.succeeded)
        try:
            path.unlink()
        except OSError as exc:
            result.errors.append(f"文件已恢复，但无法移除撤销记录：{exc}")
        return result

    def info(self) -> tuple[int, int]:
        logs = self._logs()
        total = 0
        for path in logs:
            try:
                total += path.stat().st_size
            except OSError:
                pass
        return len(logs), total

    def clear(self) -> int:
        count = 0
        for path in self._logs():
            try:
                path.unlink()
                count += 1
            except OSError:
                pass
        return count
