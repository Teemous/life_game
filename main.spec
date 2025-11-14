# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_submodules
from PyInstaller.utils.hooks import copy_metadata

datas = []
hiddenimports = ['qt5_tools']
datas += copy_metadata('pyqt5_plugins')
datas += copy_metadata('qt5_tools')
datas += copy_metadata('qt5_applications')
hiddenimports += collect_submodules('qt5_applications')
hiddenimports += collect_submodules('pyqt5_plugins')


a = Analysis(
    ['main.py'],
    pathex=['./pydir/homex.py', './pydir/prefac.py'],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=['.'],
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
    name='main',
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
    icon=['boom.ico'],
)
