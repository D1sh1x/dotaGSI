import logging
import cv2
import pytesseract

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

logger = logging.getLogger(__name__)


class OCREngine:
    """Обёртка над Tesseract OCR"""

    def __init__(self, lang='rus+eng', psm=6):
        self.lang = lang
        self.config = f'--psm {psm}'
        self._check_tesseract()

    def _check_tesseract(self):
        try:
            version = pytesseract.get_tesseract_version()
            logger.info(f"Tesseract найден: {version}")
        except Exception as e:
            logger.error(f"Tesseract не найден: {e}")

    def image_to_data(self, image):
        """Распознать текст с координатами. image — grayscale или BGR."""
        if len(image.shape) == 3:
            image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        return pytesseract.image_to_data(
            image,
            lang=self.lang,
            output_type=pytesseract.Output.DICT,
            config=self.config
        )

    def image_to_string(self, image):
        """Распознать текст целиком."""
        if len(image.shape) == 3:
            image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        return pytesseract.image_to_string(image, lang=self.lang, config=self.config)

    def find_text(self, image, keywords, roi=None):
        """
        Найти ключевые слова на изображении.

        Args:
            image: BGR numpy array
            keywords: список строк для поиска (upper case)
            roi: (x_start_pct, x_end_pct, y_start_pct, y_end_pct) — доли от размера

        Returns:
            (found, x, y, matched_text) — координаты на полном изображении
        """
        height, width = image.shape[:2]

        if roi:
            x_s = int(width * roi[0])
            x_e = int(width * roi[1])
            y_s = int(height * roi[2])
            y_e = int(height * roi[3])
            crop = image[y_s:y_e, x_s:x_e]
        else:
            x_s, y_s = 0, 0
            crop = image

        gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)

        try:
            data = pytesseract.image_to_data(
                gray,
                lang=self.lang,
                output_type=pytesseract.Output.DICT,
                config=self.config
            )

            for i, text in enumerate(data['text']):
                text_upper = text.upper().strip()
                if any(kw in text_upper for kw in keywords):
                    x = data['left'][i] + data['width'][i] // 2
                    y = data['top'][i] + data['height'][i] // 2
                    real_x = x_s + x
                    real_y = y_s + y
                    confidence = data['conf'][i]
                    logger.info(f"OCR нашел: '{text}' на ({real_x}, {real_y}), уверенность: {confidence}%")
                    return True, real_x, real_y, text

            return False, None, None, None

        except Exception as e:
            logger.error(f"Ошибка OCR: {e}")
            return False, None, None, None
