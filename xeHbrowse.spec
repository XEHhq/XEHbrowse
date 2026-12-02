# PyInstaller spec for XEHbrowse.
# Builds a standalone Linux executable from xeHbrowse/app.py.
#
# System GTK4/WebKitGTK libraries are NOT bundled (they are installed by the
# install.sh / CI dependency step). This spec bundles the Python app and its
# pure-Python dependencies into one executable.

import sys
from PyInstaller.utils.hooks import collect_submodules

block_cipher = None

a = Analysis(
    ["xeHbrowse/app.py"],
    pathex=["."],
    binaries=[],
    datas=[],
    hiddenimports=["gi"] + collect_submodules("gi") + ["xeHbrowse.browser"],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="xeHbrowse",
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
)
