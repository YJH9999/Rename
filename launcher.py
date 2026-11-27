"""PyInstaller 与源码运行的统一启动器。"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "src"
if SOURCE.is_dir():
    sys.path.insert(0, str(SOURCE))

from rename_app.__main__ import main


if __name__ == "__main__":
    raise SystemExit(main())
