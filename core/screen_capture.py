import logging
import cv2
import numpy as np
import mss
import win32gui
import win32process
import psutil

logger = logging.getLogger(__name__)

DOTA_PROCESS = "dota2.exe"


def _find_dota_window():
    """Найти HWND окна dota2.exe"""
    result = []

    def callback(hwnd, _):
        if not win32gui.IsWindowVisible(hwnd):
            return
        try:
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            proc = psutil.Process(pid)
            if proc.name().lower() == DOTA_PROCESS:
                result.append(hwnd)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass

    win32gui.EnumWindows(callback, None)
    return result[0] if result else None


class ScreenCapture:
    """Захват окна dota2.exe или fallback на монитор"""

    def __init__(self, monitor_number=1):
        self.monitor_number = monitor_number
        self._hwnd = None

    def _get_dota_rect(self):
        """Получить координаты окна Dota 2. Возвращает dict для mss или None."""
        hwnd = _find_dota_window()
        if not hwnd:
            return None

        self._hwnd = hwnd
        try:
            rect = win32gui.GetWindowRect(hwnd)
            left, top, right, bottom = rect
            w = right - left
            h = bottom - top
            if w < 100 or h < 100:
                return None
            return {"left": left, "top": top, "width": w, "height": h}
        except Exception:
            return None

    def is_dota_running(self):
        return _find_dota_window() is not None

    def capture(self):
        """Захват окна Dota 2 (или монитора как fallback). Возвращает BGR numpy array."""
        rect = self._get_dota_rect()

        with mss.mss() as sct:
            if rect:
                screenshot = sct.grab(rect)
            else:
                monitor = sct.monitors[self.monitor_number]
                screenshot = sct.grab(monitor)

            img = np.array(screenshot)
            img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
            return img

    def get_resolution(self):
        rect = self._get_dota_rect()
        if rect:
            return rect['width'], rect['height']
        with mss.mss() as sct:
            monitor = sct.monitors[self.monitor_number]
            return monitor['width'], monitor['height']

    def get_status_text(self):
        """Статус для отображения в GUI"""
        rect = self._get_dota_rect()
        if rect:
            return f"Dota 2 ({rect['width']}x{rect['height']})"
        return f"Монитор {self.monitor_number} (Dota 2 не найдена)"

    @staticmethod
    def list_monitors():
        monitors = []
        try:
            with mss.mss() as sct:
                for i in range(1, len(sct.monitors)):
                    mon = sct.monitors[i]
                    monitors.append({
                        'number': i,
                        'width': mon['width'],
                        'height': mon['height'],
                        'label': f"Монитор {i} ({mon['width']}x{mon['height']})"
                    })
        except Exception as e:
            logger.error(f"Ошибка определения мониторов: {e}")
            monitors.append({
                'number': 1,
                'width': 1920,
                'height': 1080,
                'label': "Монитор 1 (1920x1080)"
            })
        return monitors
