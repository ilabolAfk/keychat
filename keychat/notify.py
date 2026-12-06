import os

from PySide6.QtCore import QObject
from PySide6.QtMultimedia import QMediaPlayer, QAudioOutput

from . import resource_path, app_dir


def notification_sound_path() -> str:
    """Путь к message.mp3: рядом с exe (если пользователь добавил свой) или в ресурсах exe."""
    for c in (os.path.join(app_dir(), "message.mp3"), resource_path("message.mp3")):
        if os.path.exists(c):
            return c
    return ""


class NotificationPlayer(QObject):
    """Проигрывает message.mp3 при получении нового сообщения."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._player = None
        self._output = None

    def play_received(self):
        path = notification_sound_path()
        if not path:
            return
        # Переиспользуем плеер, чтобы не плодить экземпляры.
        if self._player is None:
            from PySide6.QtCore import QUrl
            self._output = QAudioOutput(self)
            self._player = QMediaPlayer(self)
            self._player.setAudioOutput(self._output)
        self._player.setSource(QUrl.fromLocalFile(path))
        self._output.setVolume(0.8)
        self._player.play()