from __future__ import annotations

import os
from pathlib import Path

from rename_app.core.history import HistoryStore
from rename_app.core.models import PlanItem
from rename_app.core.operations import execute_plan, recover_transactions
from rename_app.core.planner import build_plan
from rename_app.core.rules import make_rule


def test_execute_and_undo_round_trip(make_item, tmp_path):
    item = make_item("old.txt", content="important")
    plan = build_plan([item], [make_rule("prefix", text="new_")])
    result = execute_plan(plan.items, journal_directory=tmp_path / "transactions")
    assert result.ok
    target = tmp_path / "new_old.txt"
    assert target.read_text(encoding="utf-8") == "important"
    history = HistoryStore(tmp_path / "history")
    history.save(result.succeeded)
    undo = history.undo_latest()
    assert undo.ok
    assert undo.restored == 1
    assert (tmp_path / "old.txt").read_text(encoding="utf-8") == "important"
    assert history.latest() is None


def test_swap_names_without_overwriting(make_item, tmp_path):
    make_item("a.txt", content="A")
    make_item("b.txt", content="B")
    plan = [PlanItem(tmp_path / "a.txt", tmp_path / "b.txt"), PlanItem(tmp_path / "b.txt", tmp_path / "a.txt")]
    result = execute_plan(plan, journal_directory=tmp_path / "journal")
    assert result.ok
    assert (tmp_path / "a.txt").read_text() == "B"
    assert (tmp_path / "b.txt").read_text() == "A"


def test_preflight_rejects_external_target(make_item, tmp_path):
    make_item("a.txt")
    make_item("occupied.txt")
    result = execute_plan([PlanItem(tmp_path / "a.txt", tmp_path / "occupied.txt")], journal_directory=tmp_path / "journal")
    assert not result.ok
    assert (tmp_path / "a.txt").exists()
    assert not list((tmp_path / "journal").glob("*.json"))


def test_second_stage_failure_rolls_back_everything(make_item, tmp_path, monkeypatch):
    make_item("a.txt")
    make_item("b.txt")
    plan = [PlanItem(tmp_path / "a.txt", tmp_path / "x.txt"), PlanItem(tmp_path / "b.txt", tmp_path / "y.txt")]
    real_rename = os.rename

    def flaky(source, target):
        if Path(target).name == "y.txt":
            raise OSError("simulated failure")
        return real_rename(source, target)

    monkeypatch.setattr(os, "rename", flaky)
    result = execute_plan(plan, journal_directory=tmp_path / "journal")
    assert not result.ok
    assert result.rolled_back
    assert not result.succeeded
    assert (tmp_path / "a.txt").exists()
    assert (tmp_path / "b.txt").exists()
    assert not (tmp_path / "x.txt").exists()


def test_cancellation_rolls_back(make_item, tmp_path):
    make_item("a.txt")
    plan = [PlanItem(tmp_path / "a.txt", tmp_path / "x.txt")]
    result = execute_plan(plan, cancelled=lambda: True, journal_directory=tmp_path / "journal")
    assert not result.ok
    assert result.rolled_back
    assert (tmp_path / "a.txt").exists()


def test_recovers_transaction_left_after_crash(make_item, tmp_path):
    from rename_app.storage import write_json_atomic
    item = make_item("a.txt")
    temporary = tmp_path / ".__rename_crashed.tmp"
    os.rename(item.path, temporary)
    journal = tmp_path / "journal"
    write_json_atomic(journal / "transaction_test.json", {"version": 1, "entries": [{"source": str(item.path), "target": str(tmp_path / "x.txt"), "temporary": str(temporary), "state": "staged"}]})
    recovered, errors = recover_transactions(journal)
    assert recovered == 1 and not errors
    assert (tmp_path / "a.txt").exists()


def test_undo_failure_keeps_history(make_item, tmp_path):
    item = make_item("a.txt")
    history = HistoryStore(tmp_path / "history")
    history.save([PlanItem(item.path, tmp_path / "b.txt")])
    # 尚未真正执行，所以新路径不存在；撤销失败不能删除唯一记录。
    result = history.undo_latest()
    assert not result.ok
    assert history.latest() is not None
