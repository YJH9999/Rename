"""无副作用的重命名计划与完整冲突检测。"""

from __future__ import annotations

import datetime as dt
import os
from pathlib import Path

from .models import FileItem, PlanItem, PlanResult, PreviewResult
from .rules import (
    apply_extension_rules, apply_pipeline, is_valid_filename, validate_rules,
)
from .scanner import sort_files


def _path_key(path: Path) -> str:
    return os.path.normcase(os.path.abspath(path))


def _name_key(name: str) -> str:
    # 在 Windows 上与文件系统一致；其他系统采取更保守的大小写冲突策略。
    return os.path.normcase(name).casefold()


def build_plan(
    files: list[FileItem],
    rules: list[dict],
    *,
    keep_extensions: bool = True,
    sort_mode: str = "name",
    descending: bool = False,
    auto_resolve: bool = True,
    now: dt.datetime | None = None,
) -> PlanResult:
    """生成计划，不写磁盘。任何错误都在预览中明确指出。"""
    normalized = validate_rules(rules)
    selected = sort_files([item for item in files if item.selected], sort_mode, descending)
    source_paths = {_path_key(item.path) for item in selected}
    used: dict[Path, set[str]] = {}
    for item in files:
        if not item.selected:
            used.setdefault(item.path.parent, set()).add(_name_key(item.name))

    result = PlanResult()
    number_rules = [rule for rule in normalized if rule["type"] == "index"]
    sequence = number_rules[0]["start"] if number_rules else 1
    step = number_rules[0]["step"] if number_rules else 1

    for item in selected:
        errors: list[str] = []
        base, extension = os.path.splitext(item.name)
        working_name = base if keep_extensions else item.name
        new_base = apply_pipeline(
            working_name, sequence, normalized,
            mtime=item.mtime, ctime=item.ctime, atime=item.atime, now=now,
        )
        new_extension = apply_extension_rules(extension, normalized) if keep_extensions else extension
        candidate = new_base + new_extension
        valid, reason = is_valid_filename(candidate)
        if not valid:
            errors.append(reason)
            result.previews[item.path] = PreviewResult(item.path, item.name, (reason,))
            sequence += step
            continue

        directory_used = used.setdefault(item.path.parent, set())
        original_candidate = candidate
        suffix_number = 1
        while True:
            target = item.path.with_name(candidate)
            in_batch = _name_key(candidate) in directory_used
            exists = os.path.lexists(target)
            occupied_by_other = exists and _path_key(target) not in source_paths
            if not in_batch and not occupied_by_other:
                break
            if not auto_resolve:
                errors.append(f"目标名称已存在或与本次操作冲突：{candidate}")
                break
            stem, ext = os.path.splitext(original_candidate)
            candidate = f"{stem} ({suffix_number}){ext}"
            suffix_number += 1
            if suffix_number > 100_000:
                errors.append("无法自动解决文件名冲突")
                break
        if errors:
            result.previews[item.path] = PreviewResult(item.path, item.name, tuple(errors))
            sequence += step
            continue

        directory_used.add(_name_key(candidate))
        target = item.path.with_name(candidate)
        preview = PreviewResult(item.path, candidate)
        result.previews[item.path] = preview
        if candidate != item.name:
            result.items.append(PlanItem(item.path, target))
        sequence += step
    return result
