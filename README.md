# Dota Assistant

Приложение для автоматизации действий в Dota 2 с GUI на PyQt6.

## Возможности

- **Auto Accept** — автоматическое принятие найденной игры
  - Распознавание кнопки «Принять» через OCR (Tesseract)
  - Фильтрация по цвету (зелёная кнопка)
  - Фильтр качества игры (по количеству игроков)
  - Подтверждение через Telegram бота
  - Сохранение скриншотов

- **Telegram интеграция**
  - Уведомления о найденной игре
  - Кнопки «Принять» / «Отклонить» прямо из Telegram
  - Отправка скриншотов

- **Планируемые модули**
  - Draft Analyzer — анализ пика героев
  - Farm Patterns — анализ фарма
  - Gank Analyzer — анализ ганков
  - Item Advisor — советы по предметам

## Требования

- Python 3.8+
- Windows
- Tesseract OCR (должен быть установлен в системе)

## Установка

```bash
# Установка зависимостей
pip install opencv-python numpy pytesseract mss requests Pillow pyautogui PyQt6 pywin32 psutil PyInstaller
```

Или через Makefile:

```bash
make install
```

## Настройка

1. Создайте файл `.env` в корне проекта:

```env
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id
MONITOR_NUMBER=1
QUALITY_FILTER_ENABLED=false
MIN_QUALITY=4
MANUAL_CONFIRM=false
```

2. Параметры:
   - `TELEGRAM_BOT_TOKEN` — токен вашего Telegram бота
   - `TELEGRAM_CHAT_ID` — ID чата для уведомлений
   - `MONITOR_NUMBER` — номер монитора для захвата
   - `QUALITY_FILTER_ENABLED` — включить фильтр качества
   - `MIN_QUALITY` — минимальное качество игры (количество игроков)
   - `MANUAL_CONFIRM` — требовать подтверждения из Telegram

## Запуск

```bash
# Запуск GUI
python app.py

# Или через Makefile
make run
```

## Создание EXE

```bash
make exe
```

Исполняемый файл будет создан в папке `dist`.

## Структура проекта

```
├── app.py              # Точка входа
├── core/
│   ├── config.py       # Конфигурация (.env)
│   ├── ocr_engine.py   # OCR движок
│   └── screen_capture.py # Захват экрана
├── features/
│   ├── auto_accept/    # Автопринятие игр
│   ├── draft_analyzer/ # Анализ пика
│   ├── farm_patterns/  # Паттерны фарма
│   ├── gank_analyzer/  # Анализ ганков
│   └── item_advisor/   # Советы по предметам
├── gui/
│   ├── main_window.py  # Главное окно
│   ├── styles.py       # Стили интерфейса
│   └── pages/          # Страницы настроек
└── telegram_bot/
    └── notifier.py     # Telegram уведомления
```

## Команды Makefile

| Команда | Описание |
|---------|----------|
| `make install` | Установка зависимостей |
| `make run` | Запуск приложения |
| `make exe` | Создание EXE файла |
| `make clean` | Очистка временных файлов |
| `make clean-all` | Полная очистка (включая скриншоты) |

## Лицензия

MIT
