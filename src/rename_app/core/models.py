"""核心数据结构；不依赖 GUI 或第三方包。"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

Rule = dict[str, Any]


@dataclass(slots=True)
class FileItem:
    path: Path
    relative_path: str
    name: str
    size: int
    mtime: float
    ctime: float
    atime: float
    selected: bool = True

    @property
    def parent_key(self) -> str:
        return str(self.path.parent)


@dataclass(slots=True, frozen=True)
class PlanItem:
    source: Path
    target: Path

    @property
    def old_name(self) -> str:
        return self.source.name

    @property
    def new_name(self) -> str:
        return self.target.name


@dataclass(slots=True, frozen=True)
class PreviewResult:
    source: Path
    new_name: str
    errors: tuple[str, ...] = ()

    @property
    def changed(self) -> bool:
        return self.source.name != self.new_name

    @property
    def valid(self) -> bool:
        return not self.errors


@dataclass(slots=True)
class PlanResult:
    items: list[PlanItem] = field(default_factory=list)
    previews: dict[Path, PreviewResult] = field(default_factory=dict)

    @property
    def error_count(self) -> int:
        return sum(not preview.valid for preview in self.previews.values())

    @property
    def change_count(self) -> int:
        return len(self.items)


@dataclass(slots=True, frozen=True)
class OperationError:
    source: Path
    target: Path
    message: str


@dataclass(slots=True)
class ExecutionResult:
    succeeded: list[PlanItem] = field(default_factory=list)
    errors: list[OperationError] = field(default_factory=list)
    rolled_back: bool = False

    @property
    def ok(self) -> bool:
        return not self.errors


@dataclass(slots=True)
class UndoResult:
    restored: int = 0
    errors: list[str] = field(default_factory=list)
    log_path: Path | None = None

    @property
    def ok(self) -> bool:
        return not self.errors


ProgressCallback = Callable[[int, int], None]
CancelCallback = Callable[[], bool]
