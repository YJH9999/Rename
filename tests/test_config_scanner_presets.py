from __future__ import annotations

import json

import pytest

from rename_app.config import ConfigStore
from rename_app.core.errors import RuleValidationError
from rename_app.core.rules import make_rule
from rename_app.core.scanner import filter_files, list_files, natural_key
from rename_app.presets import PresetStore


def test_natural_sort_and_filters(make_item):
    files = [make_item("file10.JPG"), make_item("file2.jpg"), make_item("notes.txt")]
    ordered = sorted(files, key=lambda item: natural_key(item.name))
    assert [item.name for item in ordered] == ["file2.jpg", "file10.JPG", "notes.txt"]
    assert len(filter_files(files, extensions="jpg")) == 2
    assert [item.name for item in filter_files(files, "10", "jpg")] == ["file10.JPG"]


def test_recursive_scan_and_hidden_skip(tmp_path):
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "a.txt").write_text("a")
    (tmp_path / ".hidden").write_text("hidden")
    assert list_files(tmp_path) == []
    assert len(list_files(tmp_path, include_subfolders=True)) == 1
    assert len(list_files(tmp_path, include_subfolders=True, include_hidden=True)) == 2


def test_corrupt_config_recovers(tmp_path):
    path = tmp_path / "config.json"
    path.write_text("not json", encoding="utf-8")
    store = ConfigStore(path)
    assert store.values["language"] == "zh-CN"
    store.values["font_size"] = 99
    store.values["language"] = "invalid"
    store.save()
    # 保存后原样持久化，下一次加载时才进行边界校验。
    assert ConfigStore(path).values["font_size"] == 20


def test_config_round_trip(tmp_path):
    path = tmp_path / "config.json"
    store = ConfigStore(path)
    store.values["language"] = "en"
    store.remember_folder("D:\\Photos")
    assert ConfigStore(path).values["recent_folders"] == ["D:\\Photos"]


def test_preset_round_trip_and_import_export(tmp_path):
    store = PresetStore(tmp_path / "presets.json")
    store.save("Photos", [make_rule("prefix", text="IMG_")])
    assert store.get("Photos")[0]["text"] == "IMG_"
    exported = tmp_path / "photos.json"
    store.export(exported, "Photos")
    other = PresetStore(tmp_path / "other.json")
    assert other.import_file(exported) == "Photos"
    other.delete("Photos")
    assert other.names == []


def test_invalid_preset_is_rejected(tmp_path):
    store = PresetStore(tmp_path / "presets.json")
    with pytest.raises(RuleValidationError):
        store.save("bad", [make_rule("replace", find="[", regex=True)])
