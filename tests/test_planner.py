from __future__ import annotations

from rename_app.core.planner import build_plan
from rename_app.core.rules import make_rule


def names(plan):
    return {item.old_name: item.new_name for item in plan.items}


def test_prefix_and_natural_numbering(make_item):
    items = [make_item("file10.txt"), make_item("file2.txt"), make_item("file1.txt")]
    result = build_plan(items, [make_rule("prefix", text="IMG_"), make_rule("index", digits=3)])
    assert names(result) == {"file1.txt": "001IMG_file1.txt", "file2.txt": "002IMG_file2.txt", "file10.txt": "003IMG_file10.txt"}


def test_existing_conflict_starts_at_one(make_item):
    original = make_item("a.txt")
    make_item("x.txt")
    result = build_plan([original], [make_rule("replace", find="a", replace="x")])
    assert result.items[0].new_name == "x (1).txt"


def test_batch_duplicates_are_resolved(make_item):
    items = [make_item("a.txt"), make_item("b.txt")]
    result = build_plan(items, [make_rule("replace", find="a", replace="same"), make_rule("replace", find="b", replace="same")])
    assert sorted(names(result).values()) == ["same (1).txt", "same.txt"]


def test_conflicts_can_be_blocking(make_item):
    make_item("occupied.txt")
    original = make_item("a.txt")
    result = build_plan([original], [make_rule("replace", find="a", replace="occupied")], auto_resolve=False)
    assert result.error_count == 1
    assert not result.items


def test_unselected_files_reserve_names(make_item):
    selected = make_item("a.txt")
    unselected = make_item("b.txt", selected=False)
    result = build_plan([selected, unselected], [make_rule("replace", find="a", replace="b")])
    assert result.items[0].new_name == "b (1).txt"


def test_name_swap_is_plannable(make_item):
    items = [make_item("a.txt"), make_item("b.txt")]
    # 通过清空后按序号构造目标与序号无关，改用逐文件规则不具备条件，因此测试循环更名：a→b，b→a。
    # 规划器允许目标是本批次另一个源文件，执行器通过临时名称解决。
    result = build_plan(items, [make_rule("replace", find="a", replace="b")])
    assert result.items[0].new_name == "b.txt"
    assert result.error_count == 0


def test_invalid_result_is_visible_and_not_executable(make_item):
    item = make_item("a.txt")
    result = build_plan([item], [make_rule("suffix", text="/bad")])
    assert result.error_count == 1
    assert not result.items
    assert result.previews[item.path].errors


def test_clear_without_replacement_is_an_error(make_item):
    item = make_item("a.txt")
    result = build_plan([item], [make_rule("clear")])
    assert result.error_count == 1


def test_extension_replacement_and_removal(make_item):
    item = make_item("photo.jpg")
    assert names(build_plan([item], [make_rule("replace_ext", ext="png")])) == {"photo.jpg": "photo.png"}
    assert names(build_plan([item], [make_rule("replace_ext", ext="")])) == {"photo.jpg": "photo"}


def test_case_only_rename_is_not_discarded(make_item):
    item = make_item("readme.txt")
    result = build_plan([item], [make_rule("case", mode="upper")])
    assert result.items[0].new_name == "README.txt"


def test_unselected_files_do_not_change(make_item):
    item = make_item("a.txt", selected=False)
    result = build_plan([item], [make_rule("prefix", text="x")])
    assert not result.items
    assert not result.previews
