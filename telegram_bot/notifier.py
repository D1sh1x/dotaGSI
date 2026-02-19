import json
import logging
import os
import time

import requests

logger = logging.getLogger(__name__)


class TelegramNotifier:
    """Отправка уведомлений в Telegram"""

    def __init__(self, bot_token, chat_id):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.base_url = f"https://api.telegram.org/bot{bot_token}"
        self._last_update_id = 0

    def is_configured(self):
        return bool(self.bot_token and self.chat_id)

    def send_message(self, message):
        if not self.is_configured():
            logger.warning("Telegram не настроен")
            return False

        try:
            response = requests.post(
                f"{self.base_url}/sendMessage",
                data={
                    "chat_id": self.chat_id,
                    "text": message,
                    "parse_mode": "HTML"
                },
                timeout=10
            )
            if response.status_code == 200:
                return True
            logger.error(f"Ошибка Telegram: {response.text}")
            return False
        except Exception as e:
            logger.error(f"Ошибка отправки в Telegram: {e}")
            return False

    def send_photo(self, photo_path, caption=None):
        if not self.is_configured():
            return False

        if not os.path.exists(photo_path):
            return False

        try:
            data = {"chat_id": self.chat_id}
            if caption:
                data["caption"] = caption
                data["parse_mode"] = "HTML"

            with open(photo_path, 'rb') as photo:
                response = requests.post(
                    f"{self.base_url}/sendPhoto",
                    data=data,
                    files={'photo': photo},
                    timeout=10
                )
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Ошибка отправки фото: {e}")
            return False

    def send_message_with_photo(self, message, photo_path=None):
        self.send_message(message)
        if photo_path:
            self.send_photo(photo_path)

    # ─── Inline keyboard (confirm/decline) ───

    def clear_pending_updates(self):
        """Сбросить накопившиеся апдейты чтобы не ловить старые callback'и"""
        try:
            resp = requests.get(
                f"{self.base_url}/getUpdates",
                params={"offset": -1, "timeout": 0},
                timeout=5
            )
            if resp.status_code == 200:
                results = resp.json().get("result", [])
                if results:
                    self._last_update_id = results[-1]["update_id"]
        except Exception:
            pass

    def send_confirm_message(self, text, photo_path=None):
        """
        Отправить сообщение (или фото) с inline-кнопками Принять/Отклонить.
        Возвращает True если отправлено успешно.
        """
        if not self.is_configured():
            return False

        keyboard = json.dumps({
            "inline_keyboard": [[
                {"text": "Принять", "callback_data": "accept"},
                {"text": "Отклонить", "callback_data": "decline"}
            ]]
        })

        self.clear_pending_updates()

        try:
            if photo_path and os.path.exists(photo_path):
                with open(photo_path, 'rb') as photo:
                    resp = requests.post(
                        f"{self.base_url}/sendPhoto",
                        data={
                            "chat_id": self.chat_id,
                            "caption": text,
                            "parse_mode": "HTML",
                            "reply_markup": keyboard
                        },
                        files={"photo": photo},
                        timeout=10
                    )
            else:
                resp = requests.post(
                    f"{self.base_url}/sendMessage",
                    data={
                        "chat_id": self.chat_id,
                        "text": text,
                        "parse_mode": "HTML",
                        "reply_markup": keyboard
                    },
                    timeout=10
                )

            if resp.status_code == 200:
                logger.info("Отправлен запрос подтверждения в Telegram")
                return True
            logger.error(f"Ошибка отправки confirm: {resp.text}")
            return False
        except Exception as e:
            logger.error(f"Ошибка отправки confirm: {e}")
            return False

    def wait_for_callback(self, timeout=20):
        """
        Ждать нажатия inline-кнопки. Поллит getUpdates.

        Returns:
            "accept" / "decline" / None (таймаут)
        """
        deadline = time.time() + timeout
        offset = self._last_update_id + 1

        while time.time() < deadline:
            remaining = max(1, int(deadline - time.time()))
            try:
                resp = requests.get(
                    f"{self.base_url}/getUpdates",
                    params={
                        "offset": offset,
                        "timeout": min(remaining, 2),
                        "allowed_updates": json.dumps(["callback_query"])
                    },
                    timeout=min(remaining, 2) + 5
                )

                if resp.status_code != 200:
                    time.sleep(0.5)
                    continue

                results = resp.json().get("result", [])
                for update in results:
                    offset = update["update_id"] + 1
                    self._last_update_id = update["update_id"]

                    cq = update.get("callback_query")
                    if not cq:
                        continue

                    data = cq.get("data")
                    cq_id = cq.get("id")

                    if data in ("accept", "decline"):
                        # Отвечаем на callback чтобы убрать «часики»
                        answer_text = "Принято!" if data == "accept" else "Отклонено"
                        try:
                            requests.post(
                                f"{self.base_url}/answerCallbackQuery",
                                data={"callback_query_id": cq_id, "text": answer_text},
                                timeout=5
                            )
                        except Exception:
                            pass

                        logger.info(f"Telegram callback: {data}")
                        return data

            except requests.exceptions.Timeout:
                continue
            except Exception as e:
                logger.error(f"Ошибка polling callback: {e}")
                time.sleep(0.5)

        logger.info("Таймаут ожидания ответа из Telegram")
        return None
