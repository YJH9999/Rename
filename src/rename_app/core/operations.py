"""两阶段、可回滚并带崩溃恢复日志的文件重命名事务。"""

from __future__ import annotations

import os
import uuid
from pathlib import Path

from ..paths import transaction_dir
from ..storage import read_json, write_json_atomic
from .errors import OperationCancelled
from .models import CancelCallback, ExecutionResult, OperationError, PlanItem, ProgressCallback


def _key(path: Path) -> str:
    return os.path.normcase(os.path.abspath(path))


def _preflight(plan: list[PlanItem]) -> list[OperationError]:
    errors: list[OperationError] = []
    sources = {_key(item.source) for item in plan}
    seen_sources: set[str] = set()
    seen_targets: set[str] = set()
    for item in plan:
        source_key, target_key = _key(item.source), _key(item.target)
        if source_key in seen_sources or target_key in seen_targets:
            errors.append(OperationError(item.source, item.target, "计划中存在重复的源路径或目标路径"))
        seen_sources.add(source_key)
        seen_targets.add(target_key)
        if not item.source.is_file():
            errors.append(OperationError(item.source, item.target, "源文件不存在或不再是普通文件"))
        if os.path.lexists(item.target) and target_key not in sources:
            errors.append(OperationError(item.source, item.target, "目标路径已被其他文件占用"))
    return errors


def _rollback(records: list[dict]) -> list[str]:
    """先撤走所有已提交目标，再恢复源文件，可正确处理交换名称。"""
    errors: list[str] = []
    for record in reversed(records):
        if record["state"] != "committed":
            continue
        target, temporary = Path(record["target"]), Path(record["temporary"])
        try:
            if os.path.lexists(target):
                os.rename(target, temporary)
                record["state"] = "staged"
        except OSError as exc:
            errors.append(f"撤回 {target.name} 失败：{exc}")
    for record in reversed(records):
        if record["state"] != "staged":
            continue
        source, temporary = Path(record["source"]), Path(record["temporary"])
        try:
            if os.path.lexists(temporary):
                os.rename(temporary, source)
                record["state"] = "restored"
            elif os.path.lexists(source):
                record["state"] = "restored"
            else:
                errors.append(f"无法找到待恢复文件：{source}")
        except OSError as exc:
            errors.append(f"恢复 {source.name} 失败：{exc}")
    return errors


def execute_plan(
    plan: list[PlanItem],
    *,
    progress: ProgressCallback | None = None,
    cancelled: CancelCallback | None = None,
    journal_directory: Path | None = None,
) -> ExecutionResult:
    """尽量以全有或全无方式执行；失败时回滚本批次已执行的操作。"""
    result = ExecutionResult()
    if not plan:
        return result
    result.errors.extend(_preflight(plan))
    if result.errors:
        return result

    journal_dir = journal_directory or transaction_dir()
    journal_dir.mkdir(parents=True, exist_ok=True)
    journal_path = journal_dir / f"transaction_{uuid.uuid4().hex}.json"
    records = []
    for item in plan:
        temporary = item.source.with_name(f".__rename_{uuid.uuid4().hex}.tmp")
        records.append({
            "source": str(item.source), "target": str(item.target),
            "temporary": str(temporary), "state": "pending",
        })
    journal = {"version": 1, "phase": "prepared", "entries": records}
    write_json_atomic(journal_path, journal)
    total = len(records)
    try:
        journal["phase"] = "staging"
        write_json_atomic(journal_path, journal)
        for index, record in enumerate(records, 1):
            if cancelled and cancelled():
                raise OperationCancelled()
            os.rename(record["source"], record["temporary"])
            record["state"] = "staged"
            write_json_atomic(journal_path, journal)
            if progress:
                progress(index, total * 2)

        journal["phase"] = "applying"
        write_json_atomic(journal_path, journal)
        for index, record in enumerate(records, 1):
            if cancelled and cancelled():
                raise OperationCancelled()
            os.rename(record["temporary"], record["target"])
            record["state"] = "committed"
            write_json_atomic(journal_path, journal)
            if progress:
                progress(total + index, total * 2)
            result.succeeded.append(PlanItem(Path(record["source"]), Path(record["target"])))
    except (OSError, OperationCancelled) as exc:
        rollback_errors = _rollback(records)
        result.succeeded.clear()
        result.rolled_back = not rollback_errors
        message = "操作已取消" if isinstance(exc, OperationCancelled) else f"文件系统操作失败：{exc}"
        result.errors.append(OperationError(Path(""), Path(""), message))
        result.errors.extend(OperationError(Path(""), Path(""), error) for error in rollback_errors)
        if rollback_errors:
            # 保留事务日志，下次启动可继续恢复。
            journal["phase"] = "recovery_required"
            write_json_atomic(journal_path, journal)
            return result
    try:
        journal_path.unlink()
    except OSError:
        pass
    return result


def recover_transactions(directory: Path | None = None) -> tuple[int, list[str]]:
    """启动时恢复上次异常退出留下的批次，绝不覆盖现有文件。"""
    directory = directory or transaction_dir()
    if not directory.is_dir():
        return 0, []
    recovered = 0
    errors: list[str] = []
    for path in sorted(directory.glob("transaction_*.json")):
        try:
            journal = read_json(path)
            records = journal["entries"]
            if not isinstance(records, list):
                raise ValueError("事务日志 entries 无效")
            # 进程可能在“完成 rename、写入状态”之间退出，根据磁盘现状补齐状态。
            for record in records:
                temporary = Path(record["temporary"])
                source = Path(record["source"])
                target = Path(record["target"])
                if record.get("state") == "pending" and os.path.lexists(temporary):
                    record["state"] = "staged"
                elif record.get("state") == "staged" and not os.path.lexists(temporary) and os.path.lexists(target) and not os.path.lexists(source):
                    record["state"] = "committed"
            rollback_errors = _rollback(records)
            if rollback_errors:
                errors.extend(rollback_errors)
            else:
                path.unlink()
                recovered += 1
        except (OSError, ValueError, KeyError, TypeError) as exc:
            errors.append(f"无法恢复事务 {path.name}：{exc}")
    return recovered, errors
