# -*- mode: python ; coding: utf-8 -*-
"""多文件 onedir 构建：Rename.exe + _internal 运行时/模块/资源。"""
from pathlib import Path

from PyInstaller.utils.hooks import collect_all

ROOT = Path(SPECPATH).resolve().parent
datas = []
binaries = []
hiddenimports = ["PIL._tkinter_finder"]
customtkinter = collect_all("customtkinter")
datas += customtkinter[0]
binaries += customtkinter[1]
hiddenimports += customtkinter[2]
datas += [
    (str(ROOT / "src" / "rename_app" / "resources"), "rename_app/resources"),
    (str(ROOT / "README.md"), "."),
    (str(ROOT / "LICENSE"), "."),
]

analysis = Analysis(
    [str(ROOT / "launcher.py")],
    pathex=[str(ROOT / "src")],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["pytest"],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(analysis.pure)

executable = EXE(
    pyz,
    analysis.scripts,
    [],
    exclude_binaries=True,
    name="Rename",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=[str(ROOT / "src" / "rename_app" / "resources" / "icon.ico")],
)

collection = COLLECT(
    executable,
    analysis.binaries,
    analysis.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="Rename",
)
