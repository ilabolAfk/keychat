import sys
import os
import logging
import traceback
from logging.handlers import RotatingFileHandler

from datetime import datetime

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QMessageBox
from PySide6.QtGui import QIcon

from keychat.database import Database, DB_PATH
from keychat.security import Crypto
from keychat.theme import app_icon_path
from keychat.login import LoginWindow
from keychat.main_window import MainWindow
from keychat import __version__


def app_log_dir() -> str:
    """Папка для логов: рядом с БД (портабельная модель — данные рядом с exe)."""
    d = os.path.join(os.path.dirname(DB_PATH), "logs")
    os.makedirs(d, exist_ok=True)
    return d


def install_logging():
    log_dir = app_log_dir()
    log_path = os.path.join(
        log_dir, f"keychat-{datetime.now().strftime('%Y%m%d')}.log"
    )
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        handlers=[
            RotatingFileHandler(
                log_path, maxBytes=2_000_000, backupCount=3, encoding="utf-8"
            )
        ],
    )

    def hook(exc_type, exc, tb):
        logging.critical("Необработанная ошибка", exc_info=(exc_type, exc, tb))
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc, tb)
            return
        try:
            QMessageBox.critical(
                None, "KeyChat", "Произошла непредвиденная ошибка.\n" + str(exc)
            )
        except Exception:
            pass

    sys.excepthook = hook


class KeyChatApp:
    def __init__(self):
        install_logging()
        logging.info("KeyChat %s start", __version__)
        self.app = QApplication(sys.argv)
        self.app.setApplicationName("KeyChat")
        self.app.setStyle("Fusion")
        self._set_app_icon("dark")
        self.crypto = Crypto(DB_PATH)
        self.db = Database(DB_PATH, crypto=self.crypto)
        self.login = LoginWindow(self.db)
        self.login.login_success.connect(self._start_main)
        self.login.show()

    def _set_app_icon(self, theme="dark"):
        """Ставит иконку приложения под текущую тему (окно + панель задач)."""
        path = app_icon_path(theme)
        if path:
            self.app.setWindowIcon(QIcon(path))

    def _start_main(self, user):
        self.user = user
        self.main = MainWindow(self.db, user)
        self.main.logout_requested.connect(self._back_to_login)
        self.main.theme_changed.connect(self._on_theme_changed)
        self.main.show()
        self.login.hide()

    def _on_theme_changed(self, theme):
        self._set_app_icon(theme)

    def _back_to_login(self):
        self.main.close()
        self.login.show()

    def run(self):
        return self.app.exec()


def _cli_version():
    """Поддержка `--version` (для проверки собранного exe из консоли)."""
    if "--version" in sys.argv or "-v" in sys.argv:
        print(f"KeyChat {__version__}")
        return True
    return False


if __name__ == "__main__":
    if _cli_version():
        sys.exit(0)
    app = KeyChatApp()
    sys.exit(app.run())