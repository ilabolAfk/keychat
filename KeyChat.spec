# -*- mode: python ; coding: utf-8 -*-
import os
from PyInstaller.utils.hooks import collect_data_files, collect_dynamic_libs, collect_submodules

ROOT = SPECPATH

# Нативный Rust-модуль cryptography (_rust.pyd в подмодуле) не всегда
# подхватывается collect_dynamic_libs — добавляем принудительно в binaries.
import cryptography.hazmat.bindings as _cb
_SITE = os.path.dirname(os.path.dirname(_cb.__file__))

datas = [
    (os.path.join(ROOT, 'message.mp3'), '.'),
    (os.path.join(ROOT, 'stickers'), 'stickers'),
    (os.path.join(ROOT, 'icon_black.ico'), '.'),
    (os.path.join(ROOT, 'icon_white.ico'), '.'),
]
datas += collect_data_files('qtawesome')

binaries = collect_dynamic_libs('cryptography')
BIND = 'cryptography/hazmat/bindings'
_rust = os.path.join(_SITE, 'cryptography', 'hazmat', 'bindings', '_rust.pyd')
if os.path.exists(_rust):
    binaries.append((_rust, BIND))
# _rust.pyd динамически линкуется с OpenSSL (libcrypto-3.dll / libssl-3.dll),
# и Windows ищет их рядом с pyd. Берём их из DLLs интерпретатора и кладём рядом.
import sys as _sys
_PY_DLLS = os.path.join(os.path.dirname(_sys.executable), 'DLLs')
for _dll in ('libcrypto-3.dll', 'libssl-3.dll'):
    _p = os.path.join(_PY_DLLS, _dll)
    if os.path.exists(_p):
        binaries.append((_p, BIND))

# Критично: _rust.pyd импортирует python3t.dll (stable-ABI). В frozen-окружении
# его нет, а Windows не находит модуль. Кладём копию python3.dll под именем
# python3t.dll рядом с _rust.pyd (известный рабочий приём для cryptography).
_PYT = os.path.join(os.path.dirname(_sys.executable), 'python3.dll')
_scratch = os.path.join(ROOT, 'build', 'kc_pyt')
if os.path.exists(_PYT):
    import shutil
    os.makedirs(_scratch, exist_ok=True)
    _cand = os.path.join(_scratch, 'python3t.dll')
    shutil.copyfile(_PYT, _cand)
    binaries.append((_cand, BIND))

a = Analysis(
    [os.path.join(ROOT, 'main.py')],
    pathex=[ROOT],
    binaries=binaries,
    datas=datas,
    hiddenimports=collect_submodules('cryptography'),
    hookspath=[],
    runtime_hooks=[os.path.join(ROOT, 'runtime_hook.py')],
    excludes=['tkinter', 'tests'],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='KeyChat',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    icon=os.path.join(ROOT, 'icon_white.ico'),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name='KeyChat',
)