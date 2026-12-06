# Runtime-hook для PyInstaller: добавляет папки с DLL в поиск Windows.
# Решает «DLL load failed ... модуль не найден» для библиотек с динамической
# линковкой (cryptography/_rust.pyd + OpenSSL), когда DLL лежат во _internal.
import os
import sys

if sys.platform == "win32":
    _mei = getattr(sys, "_MEIPASS", None)
    _exe_dir = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else None
    _candidates = []
    if _mei:
        _candidates += [
            _mei,
            os.path.join(_mei, "cryptography", "hazmat", "bindings"),
        ]
    if _exe_dir:
        _candidates.append(_exe_dir)
    for _d in _candidates:
        if _d and os.path.isdir(_d):
            try:
                os.add_dll_directory(_d)
            except Exception:
                pass
            if _d not in sys.path:
                sys.path.insert(0, _d)