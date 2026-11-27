"""领域异常。"""


class RenameError(Exception):
    """可向用户展示的可预期错误。"""


class RuleValidationError(RenameError):
    """规则参数无效。"""


class HistoryError(RenameError):
    """撤销历史不可用或损坏。"""


class OperationCancelled(RenameError):
    """用户取消操作。"""
