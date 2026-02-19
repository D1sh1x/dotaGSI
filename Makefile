# Makefile для Dota Assistant

.PHONY: clean install run exe

# Установка зависимостей
install:
	pip install opencv-python numpy pytesseract mss requests Pillow pyautogui PyQt6 pywin32 psutil PyInstaller

# Запуск GUI приложения
run:
	python app.py

# Создание исполняемого файла
exe:
	pyinstaller --onefile --windowed --icon=icon.ico app.py
	@echo "EXE файл создан в папке dist"

# Очистка временных файлов
clean:
	del /F /Q *.log
	del /F /Q *.spec
	rmdir /S /Q __pycache__
	rmdir /S /Q build
	rmdir /S /Q dist
	@echo "Временные файлы очищены"

# Полная очистка
clean-all: clean
	rmdir /S /Q screenshots
	rmdir /S /Q monitor_previews
	@echo "Все временные файлы удалены"
