import os
import sys

__version__ = "1.1.1"
APP_NAME = "KeyChat"


def resource_path(rel: str) -> str:
    """Путь к ресурсу: внутри сборки exe (._MEIPASS) или рядом с пакетом (разработка)."""
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return os.path.join(base, rel)


def app_dir() -> str:
    """Папка данных приложения (портабельная модель — рядом с exe)."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))