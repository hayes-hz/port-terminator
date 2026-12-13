# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['D:/Contents/ABC/Mythought/port-terminator/src/__main__.py'],
    pathex=['D:/Contents/ABC/Mythought/port-terminator'],
    binaries=[],
    datas=[],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='port-terminator',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    version='D:/Contents/ABC/Mythought/port-terminator/version_info.txt',
    icon=['D:/Contents/ABC/Mythought/port-terminator/assets/port-terminator.ico'],
)
