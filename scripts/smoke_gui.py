"""真实桌面会话中的 UI 冒烟测试，不修改任何用户文件。"""

from __future__ import annotations

import os
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="rename-gui-test-") as temporary:
        root = Path(temporary)
        data = root / "data"
        os.environ["RENAME_DATA_DIR"] = str(data)
        (root / "sample 1.txt").write_text("test", encoding="utf-8")
        (root / "sample 2.txt").write_text("test", encoding="utf-8")
        from rename_app.config import ConfigStore
        from rename_app.core.rules import make_rule
        from rename_app.ui.main_window import RenameWindow

        app = RenameWindow(ConfigStore(data / "config.json"))
        try:
            app.folder_entry.insert(0, str(root))
            app.refresh()
            app.rules = [make_rule("replace", find=" ", replace="_")]
            app._rules_changed()
            deadline = time.monotonic() + 12
            while time.monotonic() < deadline:
                app.update()
                if app._plan and app._plan.change_count == 2:
                    break
                time.sleep(0.03)
            assert app._plan is not None, "预览未完成"
            assert app._plan.change_count == 2, "预览数量不正确"
            assert app._plan.error_count == 0, "预览出现意外错误"
            assert len(app.tree.get_children()) == 2, "列表行数不正确"
            app.update_idletasks()
            output = ROOT / "build" / "gui-smoke.png"
            output.parent.mkdir(parents=True, exist_ok=True)
            try:
                from PIL import ImageGrab
                ImageGrab.grab().save(output)
            except OSError:
                pass
            print("GUI smoke test passed: window, scan, rule pipeline, preview and tree rendering")
        finally:
            app._on_close()
            from rename_app.logging_config import configure_logging
            logger = configure_logging()
            for handler in logger.handlers[:]:
                handler.close()
                logger.removeHandler(handler)


if __name__ == "__main__":
    main()
