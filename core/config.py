import os
from pathlib import Path


class Config:
    """Единый конфиг приложения — загрузка/сохранение .env"""

    DEFAULTS = {
        'TELEGRAM_BOT_TOKEN': '',
        'TELEGRAM_CHAT_ID': '',
        'MONITOR_NUMBER': '1',
        'QUALITY_FILTER_ENABLED': 'false',
        'MIN_QUALITY': '4',
        'MANUAL_CONFIRM': 'false',
    }

    def __init__(self, env_path='.env'):
        self.env_path = Path(env_path)
        self._data = dict(self.DEFAULTS)
        self.load()

    def load(self):
        if not self.env_path.exists():
            return
        with open(self.env_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if '=' in line and not line.startswith('#'):
                    key, value = line.split('=', 1)
                    self._data[key.strip()] = value.strip()

    def save(self):
        with open(self.env_path, 'w', encoding='utf-8') as f:
            for key, value in self._data.items():
                f.write(f"{key}={value}\n")

    def get(self, key, default=None):
        return self._data.get(key, default)

    def set(self, key, value):
        self._data[key] = str(value)

    def get_bool(self, key):
        return self.get(key, 'false').lower() == 'true'

    def get_int(self, key, default=0):
        try:
            return int(self.get(key, str(default)))
        except ValueError:
            return default

    def get_float(self, key, default=0.0):
        try:
            return float(self.get(key, str(default)))
        except ValueError:
            return default
