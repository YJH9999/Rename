from __future__ import annotations

import datetime as dt

import pytest

from rename_app.core.errors import RuleValidationError
from rename_app.core.rules import apply_pipeline, is_valid_filename, make_rule, validate_rules


def test_all_rule_types_have_defaults_and_validate():
    for kind in ("prefix", "suffix", "insert_at", "replace", "remove_chars", "strip_digits", "strip_letters", "strip_symbols", "truncate_start", "truncate_end", "keep_start", "keep_end", "case", "index", "datetime", "replace_ext", "clear"):
        assert validate_rules([make_rule(kind)])[0]["type"] == kind


def test_prefix_and_sequence_pipeline():
    rules = validate_rules([make_rule("prefix", text="IMG_"), make_rule("index", start=3, digits=3, position="prefix")])
    assert apply_pipeline("photo", 3, rules) == "003IMG_photo"


def test_regex_group_replacement():
    rules = validate_rules([make_rule("replace", find=r"(\d+)", replace=r"[\1]", regex=True)])
    assert apply_pipeline("file123", 1, rules) == "file[123]"


def test_invalid_regex_is_not_silently_ignored():
    with pytest.raises(RuleValidationError):
        validate_rules([make_rule("replace", find="[", regex=True)])


def test_empty_find_is_rejected():
    with pytest.raises(RuleValidationError):
        validate_rules([make_rule("replace", find="")])


def test_empty_intermediate_name_can_be_fixed_by_later_rule():
    rules = validate_rules([make_rule("clear"), make_rule("index", digits=2)])
    assert apply_pipeline("old", 7, rules) == "07"


def test_symbol_rule_handles_unicode_and_underscore():
    rules = validate_rules([make_rule("strip_symbols")])
    assert apply_pipeline("中文_a-9!", 1, rules) == "中文a9"


def test_time_source_is_deterministic():
    moment = dt.datetime(2026, 11, 27, 10, 20, 30)
    rules = validate_rules([make_rule("datetime", source="now", fmt="%Y%m%d")])
    assert apply_pipeline("a", 1, rules, now=moment) == "20261127a"


@pytest.mark.parametrize("name", ["", "bad/name", "CON.txt", "name.", "name ", "a\x00b"])
def test_windows_invalid_names(name):
    assert not is_valid_filename(name)[0]


def test_normal_unicode_and_case_only_names_are_valid():
    assert is_valid_filename("报告 2026.txt")[0]
    assert is_valid_filename("Readme.TXT")[0]


@pytest.mark.parametrize("rule", [make_rule("index", step=0), make_rule("index", digits=0), make_rule("insert_at", pos=-1)])
def test_invalid_numbers_are_rejected(rule):
    with pytest.raises(RuleValidationError):
        validate_rules([rule])
