# -*- mode: python ; coding: utf-8 -*-
# Glidify Windows 11 — Native GUI PyInstaller Spec
# By Haistellar

import sys
import os
from PyInstaller.utils.hooks import collect_all, collect_submodules

datas = [
    ('assets/icons', 'assets/icons')
]
binaries = []
hiddenimports = [
    'tkinter',
    'tkinter.ttk',
    'tkinter.messagebox',
    '_tkinter',
    'ctypes',
    'ctypes.wintypes',
    'threading',
    'math',
    'time',
    'json',
    'core.autostart',
]

# Collect Pystray & Pillow
wdatas, wbins, wimports = collect_all('pystray')
datas += wdatas
binaries += wbins
hiddenimports += wimports
hiddenimports += collect_submodules('PIL')

a = Analysis(
    ['launcher.py'],
    pathex=['.'],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['matplotlib', 'numpy', 'scipy', 'pandas', 'cv2', 'test', 'unittest'],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='Glidify',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    console=False,  # Pure native GUI desktop window & system tray
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets/icons/icon.ico',
    version='version_info.txt',
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='Glidify',
)
