"""应用程序入口，支持 python -m rename_app。"""

from __future__ import annotations

import argparse
import logging
import sys
import tkinter as tk
from tkinter import messagebox

from . import __version__
from .core.operations import recover_transactions
from .logging_config import configure_logging


def main() -> int:
    parser = argparse.ArgumentParser(prog="Rename", description="安全、可预览的批量重命名工具")
    parser.add_argument("--version", action="version", version=f"Rename {__version__}")
    args = parser.parse_args()
    logger = configure_logging()
    logger.info("启动 Rename %s", __version__)
    recovered, recovery_errors = recover_transactions()
    if recovered:
        logger.info("已恢复 %d 个未完成事务", recovered)
    try:
        from .ui.main_window import RenameWindow
        from .constants import resource_path
        app = RenameWindow()
        icon = resource_path("resources", "icon.ico")
        if icon.exists():
            app.iconbitmap(str(icon))

        def report_callback_exception(exc_type, exc_value, exc_traceback) -> None:
            logger.error("界面回调异常", exc_info=(exc_type, exc_value, exc_traceback))
            try:
                messagebox.showerror("Rename", f"发生未预期错误，操作已停止。\n{exc_value}", parent=app)
            except tk.TclError:
                pass

        app.report_callback_exception = report_callback_exception
        if recovery_errors:
            app.after(200, lambda: messagebox.showwarning("Rename", "部分未完成操作需要人工检查：\n" + "\n".join(recovery_errors), parent=app))
        app.mainloop()
        return 0
    except Exception:
        logger.exception("应用程序异常退出")
        raise


if __name__ == "__main__":
    sys.exit(main())
