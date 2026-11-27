"""规则定义、验证和纯文本处理管道。"""

from __future__ import annotations

import datetime as dt
import re
import string
from typing import Any

from .errors import RuleValidationError
from .models import Rule

RULE_KEYS = (
    "prefix", "suffix", "insert_at", "replace", "remove_chars",
    "strip_digits", "strip_letters", "strip_symbols", "truncate_start",
    "truncate_end", "keep_start", "keep_end", "case", "index",
    "datetime", "replace_ext", "clear",
)

RULE_DEFAULTS: dict[str, Rule] = {
    "prefix": {"text": "New_"},
    "suffix": {"text": "_v1"},
    "insert_at": {"pos": 0, "text": "_"},
    "replace": {"find": " ", "replace": "_", "regex": False},
    "remove_chars": {"text": "_-"},
    "strip_digits": {},
    "strip_letters": {},
    "strip_symbols": {},
    "truncate_start": {"count": 2},
    "truncate_end": {"count": 2},
    "keep_start": {"count": 5},
    "keep_end": {"count": 5},
    "case": {"mode": "upper"},
    "index": {"start": 1, "step": 1, "digits": 3, "position": "prefix"},
    "datetime": {"source": "mtime", "fmt": "%Y%m%d_", "position": "prefix"},
    "replace_ext": {"ext": "txt"},
    "clear": {},
}

_COUNT_RULES = {"truncate_start", "truncate_end", "keep_start", "keep_end"}
_CASE_MODES = {"upper", "lower", "title", "capitalize"}
_POSITIONS = {"prefix", "suffix", "replace"}
_TIME_SOURCES = {"now", "mtime", "ctime", "atime"}
_WINDOWS_RESERVED = {
    "CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}
_INVALID_CHARS = set('<>:"/\\|?*')


def make_rule(kind: str, **values: Any) -> Rule:
    if kind not in RULE_KEYS:
        raise RuleValidationError(f"未知规则类型：{kind}")
    return {"type": kind, **RULE_DEFAULTS[kind], **values}


def _integer(rule: Rule, key: str, minimum: int, maximum: int) -> int:
    value = rule.get(key, RULE_DEFAULTS.get(rule["type"], {}).get(key, minimum))
    if isinstance(value, bool):
        raise RuleValidationError(f"{key} 必须是整数")
    try:
        number = int(value)
    except (TypeError, ValueError) as exc:
        raise RuleValidationError(f"{key} 必须是整数") from exc
    if not minimum <= number <= maximum:
        raise RuleValidationError(f"{key} 必须在 {minimum} 到 {maximum} 之间")
    return number


def validate_rules(rules: list[Rule]) -> list[Rule]:
    """返回规范化副本，不修改界面持有的规则。"""
    normalized: list[Rule] = []
    for original in rules:
        kind = original.get("type")
        if kind not in RULE_KEYS:
            raise RuleValidationError(f"未知规则类型：{kind}")
        rule = make_rule(kind, **{k: v for k, v in original.items() if k != "type"})
        if kind in {"prefix", "suffix", "remove_chars"}:
            rule["text"] = str(rule["text"])
        if kind in _COUNT_RULES:
            rule["count"] = _integer(rule, "count", 0, 1_000_000)
        elif kind == "insert_at":
            rule["pos"] = _integer(rule, "pos", 0, 1_000_000)
            rule["text"] = str(rule["text"])
        elif kind == "replace":
            rule["find"] = str(rule["find"])
            rule["replace"] = str(rule["replace"])
            rule["regex"] = bool(rule["regex"])
            if not rule["find"]:
                raise RuleValidationError("查找内容不能为空")
            if rule["regex"]:
                try:
                    pattern = re.compile(rule["find"])
                    pattern.sub(rule["replace"], "")
                except (re.error, IndexError) as exc:
                    raise RuleValidationError(f"正则表达式或替换格式无效：{exc}") from exc
        elif kind == "case":
            if rule["mode"] not in _CASE_MODES:
                raise RuleValidationError("大小写转换模式无效")
        elif kind == "index":
            rule["start"] = _integer(rule, "start", 0, 999_999_999)
            rule["step"] = _integer(rule, "step", 1, 1_000_000)
            rule["digits"] = _integer(rule, "digits", 1, 12)
            if rule["position"] not in _POSITIONS:
                raise RuleValidationError("序号位置无效")
        elif kind == "datetime":
            if rule["source"] not in _TIME_SOURCES:
                raise RuleValidationError("日期来源无效")
            if rule["position"] not in {"prefix", "suffix"}:
                raise RuleValidationError("日期位置无效")
            rule["fmt"] = str(rule["fmt"])
            if not rule["fmt"]:
                raise RuleValidationError("日期格式不能为空")
        elif kind == "replace_ext":
            extension = str(rule["ext"]).strip()
            if extension.startswith("."):
                extension = extension[1:]
            if any(char in _INVALID_CHARS or ord(char) < 32 for char in extension):
                raise RuleValidationError("扩展名包含无效字符")
            rule["ext"] = extension
        normalized.append(rule)
    return normalized


def is_valid_filename(name: str) -> tuple[bool, str]:
    if name in {"", ".", ".."}:
        return False, "文件名不能为空"
    if name != name.strip(" ."):
        return False, "Windows 文件名不能以空格或句点结尾，也不能以空格开头"
    if any(char in _INVALID_CHARS or ord(char) < 32 for char in name):
        return False, '文件名不能包含 < > : " / \\ | ? * 或控制字符'
    stem = name.split(".", 1)[0].rstrip(" .")
    if stem.upper() in _WINDOWS_RESERVED:
        return False, f"{stem} 是 Windows 保留设备名"
    if len(name) > 255:
        return False, "文件名超过 255 个字符"
    return True, ""


def apply_pipeline(
    text: str,
    sequence: int,
    rules: list[Rule],
    *,
    mtime: float | None = None,
    ctime: float | None = None,
    atime: float | None = None,
    now: dt.datetime | None = None,
) -> str:
    """对不含扩展名的文本依次应用已验证规则。"""
    for rule in rules:
        kind = rule["type"]
        if kind == "prefix":
            text = rule["text"] + text
        elif kind == "suffix":
            text += rule["text"]
        elif kind == "insert_at":
            pos = rule["pos"]
            text = text[:pos] + rule["text"] + text[pos:]
        elif kind == "replace":
            if rule["regex"]:
                text = re.sub(rule["find"], rule["replace"], text)
            else:
                text = text.replace(rule["find"], rule["replace"])
        elif kind == "remove_chars":
            text = text.translate({ord(char): None for char in rule["text"]})
        elif kind == "strip_digits":
            text = "".join(char for char in text if not char.isdigit())
        elif kind == "strip_letters":
            text = text.translate({ord(char): None for char in string.ascii_letters})
        elif kind == "strip_symbols":
            text = "".join(char for char in text if char.isalnum())
        elif kind == "truncate_start":
            text = text[rule["count"]:]
        elif kind == "truncate_end":
            count = rule["count"]
            text = text[:-count] if count else text
        elif kind == "keep_start":
            text = text[:rule["count"]]
        elif kind == "keep_end":
            count = rule["count"]
            text = text[-count:] if count else text
        elif kind == "case":
            mode = rule["mode"]
            if mode == "upper":
                text = text.upper()
            elif mode == "lower":
                text = text.lower()
            elif mode == "title":
                text = text.title()
            else:
                text = text[:1].upper() + text[1:]
        elif kind == "index":
            number = str(sequence).zfill(rule["digits"])
            position = rule["position"]
            if position == "prefix":
                text = number + text
            elif position == "suffix":
                text += number
            else:
                text = number
        elif kind == "datetime":
            source = rule["source"]
            if source == "now":
                moment = now or dt.datetime.now()
            else:
                timestamp = {"mtime": mtime, "ctime": ctime, "atime": atime}[source]
                try:
                    moment = dt.datetime.fromtimestamp(timestamp) if timestamp is not None else (now or dt.datetime.now())
                except (OverflowError, OSError, ValueError):
                    moment = now or dt.datetime.now()
            formatted = moment.strftime(rule["fmt"])
            text = formatted + text if rule["position"] == "prefix" else text + formatted
        elif kind == "clear":
            text = ""
    return text


def apply_extension_rules(extension: str, rules: list[Rule]) -> str:
    for rule in rules:
        if rule["type"] == "replace_ext":
            value = rule["ext"]
            extension = f".{value}" if value else ""
    return extension
