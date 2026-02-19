import logging
import re
import cv2

logger = logging.getLogger(__name__)


class GameQualityFilter:
    """Фильтр качества игры"""

    QUALITY_MAP = {
        'ужасное': 1,
        'плохое': 2,
        'приемлемое': 3,
        'хорошее': 4,
        'отличное': 5,
        'идеальное': 5
    }

    def __init__(self, min_quality=3):
        self.min_quality = min_quality

    @staticmethod
    def quality_to_text(quality_number):
        text_map = {
            1: 'Ужасное',
            2: 'Плохое',
            3: 'Приемлемое',
            4: 'Хорошее',
            5: 'Отличное/Идеальное'
        }
        return text_map.get(quality_number, 'Неизвестно')

    @staticmethod
    def text_to_quality(text):
        text_lower = text.lower().strip()
        for key, value in GameQualityFilter.QUALITY_MAP.items():
            if key in text_lower:
                return value
        match = re.search(r'\((\d)\)', text)
        if match:
            return int(match.group(1))
        return None

    def should_accept_game(self, quality):
        return quality is not None and quality >= self.min_quality

    def detect_game_quality(self, screenshot, ocr_engine):
        """Определить качество игры по скриншоту"""
        try:
            height, width = screenshot.shape[:2]
            roi_y_start = int(height * 0.50)
            roi_y_end = int(height * 0.65)
            roi_x_start = int(width * 0.25)
            roi_x_end = int(width * 0.75)

            roi = screenshot[roi_y_start:roi_y_end, roi_x_start:roi_x_end]
            gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
            gray = cv2.convertScaleAbs(gray, alpha=1.8, beta=0)

            text = ocr_engine.image_to_string(gray)
            quality = self.text_to_quality(text)
            if quality:
                logger.info(f"Качество игры: {quality} ({self.quality_to_text(quality)})")
                return quality

            # Детальный анализ
            data = ocr_engine.image_to_data(gray)
            for i in range(len(data['text'])):
                text_item = data['text'][i].strip()
                if text_item and int(data['conf'][i]) > 20:
                    bracket_match = re.search(r'\((\d)\)', text_item)
                    if bracket_match:
                        q = int(bracket_match.group(1))
                        if 1 <= q <= 5:
                            return q
                    for key, value in self.QUALITY_MAP.items():
                        if key in text_item.lower():
                            return value

            logger.warning("Качество игры не определено")
            return None
        except Exception as e:
            logger.error(f"Ошибка определения качества: {e}")
            return None
