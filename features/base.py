from abc import ABC, abstractmethod


class BaseFeature(ABC):
    """Базовый класс для всех фич приложения"""

    name: str = "Unknown"
    description: str = ""

    def __init__(self):
        self._running = False

    @abstractmethod
    def start(self, **kwargs):
        pass

    @abstractmethod
    def stop(self):
        pass

    def is_running(self):
        return self._running
