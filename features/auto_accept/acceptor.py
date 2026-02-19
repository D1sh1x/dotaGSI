import logging
import time
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np

from features.base import BaseFeature
from features.auto_accept.quality_filter import GameQualityFilter

logger = logging.getLogger(__name__)


class AutoAcceptor(BaseFeature):
    """Автопринятие игры Dota 2 через OCR"""

    name = "Auto Accept"
    description = "Автоматическое принятие найденной игры"

    # ROI для поиска кнопки ПРИНЯТЬ (доли: x_start, x_end, y_start, y_end)
    ACCEPT_ROI = (0.35, 0.65, 0.25, 0.45)
    # ROI для кнопки «Искать заново»
    SEARCH_ROI = (0.35, 0.65, 0.60, 0.85)

    # HSV диапазон зелёной кнопки Accept
    GREEN_LOW = np.array([35, 60, 40])
    GREEN_HIGH = np.array([85, 255, 180])
    # Минимальная площадь зелёной области (доля от ROI) чтобы считать кнопкой
    GREEN_MIN_RATIO = 0.08

    ACCEPT_KEYWORDS = ['ПРИНЯТЬ', 'ПРИНЯТ', 'ACCEPT']
    SEARCH_KEYWORDS = ['ИСКАТЬ', 'SEARCH']

    def __init__(self, screen_capture, ocr_engine, notifier=None):
        super().__init__()
        self.screen = screen_capture
        self.ocr = ocr_engine
        self.notifier = notifier

        self.auto_click_enabled = False
        self.check_interval = 0.5
        self.detect_cooldown = 30
        self.last_detect_time = 0
        self.manual_confirm = False

        self.quality_filter_enabled = False
        self.quality_filter = None

        self.screenshots_dir = Path("screenshots")
        self.screenshots_dir.mkdir(exist_ok=True)

    def configure(self, auto_click=False, check_interval=0.5, cooldown=30,
                  quality_filter_enabled=False, min_quality=4, manual_confirm=False):
        self.auto_click_enabled = auto_click
        self.check_interval = check_interval
        self.detect_cooldown = cooldown
        self.manual_confirm = manual_confirm
        self.quality_filter_enabled = quality_filter_enabled
        if quality_filter_enabled:
            self.quality_filter = GameQualityFilter(min_quality=min_quality)
        else:
            self.quality_filter = None

    def _detect_green_button(self, screenshot):
        """
        Быстрая проверка: есть ли зелёная кнопка Accept в ROI.
        Возвращает True если обнаружена крупная зелёная область.
        """
        height, width = screenshot.shape[:2]
        x_s = int(width * self.ACCEPT_ROI[0])
        x_e = int(width * self.ACCEPT_ROI[1])
        y_s = int(height * self.ACCEPT_ROI[2])
        y_e = int(height * self.ACCEPT_ROI[3])

        roi = screenshot[y_s:y_e, x_s:x_e]
        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        mask = cv2.inRange(hsv, self.GREEN_LOW, self.GREEN_HIGH)

        green_pixels = cv2.countNonZero(mask)
        total_pixels = roi.shape[0] * roi.shape[1]
        ratio = green_pixels / total_pixels

        if ratio >= self.GREEN_MIN_RATIO:
            logger.debug(f"Зелёная кнопка обнаружена: {ratio:.1%} зелёных пикселей")
            return True
        return False

    def start(self, **kwargs):
        self._running = True

        mode_text = "ТЕСТОВЫЙ (только уведомления)" if not self.auto_click_enabled else "АКТИВНЫЙ (с автокликом)"
        logger.info(f"Запуск мониторинга — {mode_text}")

        w, h = self.screen.get_resolution()
        if self.notifier:
            self.notifier.send_message(
                f"<b>Dota Auto Accept запущен</b>\n"
                f"Режим: {mode_text}\n"
                f"Экран: {w}x{h}"
            )

        consecutive_errors = 0
        try:
            while self._running:
                try:
                    screenshot = self.screen.capture()

                    # Шаг 1: быстрая проверка зелёного цвета (<1ms)
                    if not self._detect_green_button(screenshot):
                        time.sleep(self.check_interval)
                        continue

                    # Шаг 2: зелёный найден — подтверждаем через OCR (~200ms)
                    logger.info("Зелёная кнопка обнаружена, запускаю OCR...")
                    found, x, y, text = self.ocr.find_text(
                        screenshot, self.ACCEPT_KEYWORDS, roi=self.ACCEPT_ROI
                    )

                    if found:
                        now = time.time()
                        if now - self.last_detect_time > self.detect_cooldown:
                            self._handle_game_found(screenshot, x, y, text)
                            self.last_detect_time = now
                            consecutive_errors = 0

                    time.sleep(self.check_interval)

                except Exception as e:
                    logger.error(f"Ошибка в цикле: {e}")
                    consecutive_errors += 1
                    time.sleep(1)

                if consecutive_errors >= 10:
                    logger.error("Слишком много ошибок, останавливаюсь")
                    if self.notifier:
                        self.notifier.send_message("<b>Критическая ошибка!</b>\nМониторинг остановлен.")
                    break
        except KeyboardInterrupt:
            pass
        finally:
            self.stop()

    def stop(self):
        if self._running:
            self._running = False
            logger.info("Мониторинг остановлен")
            if self.notifier:
                try:
                    self.notifier.send_message("<b>Dota Auto Accept остановлен</b>")
                except Exception:
                    pass

    def _handle_game_found(self, screenshot, x, y, text):
        logger.info(f"Игра найдена! Текст: '{text}'")

        # Проверка качества
        if self.quality_filter_enabled and self.quality_filter:
            quality = self.quality_filter.detect_game_quality(screenshot, self.ocr)
            if quality is not None and not self.quality_filter.should_accept_game(quality):
                self._decline_game(screenshot, quality)
                return
            quality_info = f"Качество: {quality} ({self.quality_filter.quality_to_text(quality)})\n" if quality else ""
        else:
            quality_info = ""

        screenshot_path = self._save_screenshot(screenshot)
        timestamp = datetime.now().strftime('%H:%M:%S')

        # ─── Manual confirm через Telegram ───
        if self.manual_confirm and self.notifier:
            message = (
                f"<b>Игра найдена!</b>\n"
                f"{quality_info}"
                f"Время: {timestamp}\n"
                f"Принять или отклонить?"
            )

            self.notifier.send_confirm_message(message, screenshot_path)
            logger.info("Ожидание ответа из Telegram (20 сек)...")

            response = self.notifier.wait_for_callback(timeout=20)

            if response == "accept":
                self._click(x, y)
                logger.info("Игра принята по команде из Telegram")
                self.notifier.send_message("<b>Игра принята</b>")
            elif response == "decline":
                self._decline_manual(screenshot)
                logger.info("Игра отклонена по команде из Telegram")
            else:
                logger.info("Таймаут — ничего не делаем, Dota отклонит сама")
                self.notifier.send_message("<b>Таймаут</b> — игра не принята")
            return

        # ─── Обычный режим (авто / тест) ───
        if self.auto_click_enabled:
            clicked = self._click(x, y)
            status = "Игра принята!" if clicked else "Клик не выполнен"
        else:
            status = "ТЕСТОВЫЙ РЕЖИМ — автоклик отключен"

        message = (
            f"<b>{status}</b>\n"
            f"{quality_info}"
            f"Время: {timestamp}\n"
            f"Координаты: ({x}, {y})\n"
            f"Текст: '{text}'"
        )

        if self.notifier:
            self.notifier.send_message_with_photo(message, screenshot_path)

    def _decline_game(self, screenshot, quality):
        logger.warning(f"Качество {quality} ниже минимума {self.quality_filter.min_quality}")
        screenshot_path = self._save_screenshot(screenshot, prefix="declined")

        # Ищем и кликаем «Искать заново»
        found, sx, sy, _ = self.ocr.find_text(screenshot, self.SEARCH_KEYWORDS, roi=self.SEARCH_ROI)
        if found:
            self._click(sx, sy)
            action = "Нажата кнопка 'Искать заново'"
        else:
            action = "Кнопка 'Искать заново' не найдена"

        if self.notifier:
            self.notifier.send_message_with_photo(
                f"<b>ИГРА ОТКЛОНЕНА</b>\n"
                f"Качество: {quality} ({self.quality_filter.quality_to_text(quality)})\n"
                f"Минимум: {self.quality_filter.min_quality}\n"
                f"{action}",
                screenshot_path
            )

    def _decline_manual(self, screenshot):
        """Отклонить игру вручную — найти и нажать «Искать заново»"""
        found, sx, sy, _ = self.ocr.find_text(screenshot, self.SEARCH_KEYWORDS, roi=self.SEARCH_ROI)
        if found:
            self._click(sx, sy)
            if self.notifier:
                self.notifier.send_message("<b>Игра отклонена</b>\nНажата 'Искать заново'")
        else:
            logger.warning("Кнопка 'Искать заново' не найдена")
            if self.notifier:
                self.notifier.send_message("<b>Игра отклонена</b>\nКнопка 'Искать заново' не найдена")

    def _click(self, x, y):
        if not self.auto_click_enabled and not self.manual_confirm:
            logger.info(f"Тестовый режим, клик пропущен: ({x}, {y})")
            return False
        try:
            import pyautogui
            pyautogui.moveTo(x, y, duration=0.2)
            time.sleep(0.1)
            pyautogui.click()
            logger.info(f"Клик выполнен: ({x}, {y})")
            return True
        except Exception as e:
            logger.error(f"Ошибка при клике: {e}")
            return False

    def _save_screenshot(self, screenshot, prefix="detect"):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = self.screenshots_dir / f"{prefix}_{timestamp}.png"
        cv2.imwrite(str(filename), screenshot)
        return str(filename)
