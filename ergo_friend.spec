# -*- mode: python ; coding: utf-8 -*-
"""Especificação PyInstaller para empacotamento desktop do Ergo-Friend (--onedir)."""

import os
from PyInstaller.utils.hooks import collect_all

project_root = os.path.abspath(SPECPATH)
model_file = os.path.join(project_root, "pose_landmarker_lite.task")
version_file = os.path.join(project_root, "installer", "version_info.txt")

datas = []
binaries = []
hiddenimports = [
    "PIL._tkinter_finder",
    "winsound",
]

# Coleta recursos visuais (.json/.otf) do CustomTkinter e nativos (.dll/.pyd) do MediaPipe
for pkg in ("customtkinter", "mediapipe"):
    pkg_datas, pkg_binaries, pkg_hidden = collect_all(pkg)
    datas += pkg_datas
    binaries += pkg_binaries
    hiddenimports += pkg_hidden

# Empacota o modelo pré-treinado para execução 100% offline
if os.path.exists(model_file):
    datas.append((model_file, "."))

a = Analysis(
    ["main.py"],
    pathex=[project_root],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "pytest",
        "_pytest",
        "coverage",
        "reportlab",
        "pypdf",
        "IPython",
        "jupyter",
        "notebook",
        "pandas",
    ],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="ErgoFriend",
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
    version=version_file if os.path.exists(version_file) else None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="ErgoFriend",
)
