import logging
import threading
from datetime import datetime

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox,
    QCheckBox, QRadioButton, QPushButton, QTextEdit,
    QButtonGroup, QFrame
)
from PyQt6.QtCore import Qt, pyqtSignal, QObject

from core.screen_capture import ScreenCapture
from core.ocr_engine import OCREngine
from core.config import Config
from telegram_bot.notifier import TelegramNotifier
from features.auto_accept.acceptor import AutoAcceptor


class LogSignal(QObject):
    """Сигнал для потокобезопасного обновления лога"""
    message = pyqtSignal(str, str)


class LogHandler(logging.Handler):
    """Перенаправление логов в GUI"""

    def __init__(self, signal):
        super().__init__()
        self.signal = signal

    def emit(self, record):
        msg = record.getMessage()
        self.signal.message.emit(msg, record.levelname)


class AutoAcceptPage(QWidget):

    def __init__(self, config: Config):
        super().__init__()
        self.config = config
        self.acceptor = None
        self.thread = None
        self.is_running = False

        self.log_signal = LogSignal()
        self.log_signal.message.connect(self._append_log)

        self.log_handler = LogHandler(self.log_signal)
        self.log_handler.setLevel(logging.INFO)
        logging.getLogger().addHandler(self.log_handler)

        self._build_ui()
        self._load_settings()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 24, 32, 16)
        layout.setSpacing(0)

        # Title
        title = QLabel("Auto Accept")
        title.setObjectName("pageTitle")
        layout.addWidget(title)

        subtitle = QLabel("Автоматическое принятие найденной игры через OCR")
        subtitle.setObjectName("pageSubtitle")
        layout.addWidget(subtitle)

        # ─── Telegram ───
        layout.addWidget(self._section_label("TELEGRAM"))

        tg_layout = QHBoxLayout()
        tg_layout.setSpacing(12)

        self.bot_token_input = QLineEdit()
        self.bot_token_input.setPlaceholderText("Bot Token")
        self.bot_token_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.bot_token_input.setMinimumWidth(260)

        self.chat_id_input = QLineEdit()
        self.chat_id_input.setPlaceholderText("Chat ID")
        self.chat_id_input.setMinimumWidth(140)

        tg_layout.addWidget(self.bot_token_input)
        tg_layout.addWidget(self.chat_id_input)
        tg_layout.addStretch()
        layout.addLayout(tg_layout)

        # ─── Dota 2 status ───
        layout.addWidget(self._section_label("DOTA 2"))

        dota_layout = QHBoxLayout()
        dota_layout.setSpacing(12)

        self.dota_status_label = QLabel("Проверка...")
        self.dota_status_label.setMinimumWidth(260)
        dota_layout.addWidget(self.dota_status_label)

        # Fallback монитор (если Dota не запущена)
        fb_label = QLabel("Fallback:")
        self.monitor_combo = QComboBox()
        self.monitor_combo.setFixedWidth(180)
        monitors = ScreenCapture.list_monitors()
        for m in monitors:
            self.monitor_combo.addItem(m['label'], m['number'])

        dota_layout.addWidget(fb_label)
        dota_layout.addWidget(self.monitor_combo)
        dota_layout.addStretch()
        layout.addLayout(dota_layout)

        self._update_dota_status()

        # ─── Mode ───
        layout.addWidget(self._section_label("РЕЖИМ"))

        mode_layout = QHBoxLayout()
        mode_layout.setSpacing(24)

        self.mode_group = QButtonGroup(self)
        self.test_radio = QRadioButton("Тестовый (без клика)")
        self.active_radio = QRadioButton("Активный (с автокликом)")
        self.test_radio.setChecked(True)
        self.mode_group.addButton(self.test_radio, 0)
        self.mode_group.addButton(self.active_radio, 1)

        mode_layout.addWidget(self.test_radio)
        mode_layout.addWidget(self.active_radio)
        mode_layout.addStretch()
        layout.addLayout(mode_layout)

        confirm_layout = QHBoxLayout()
        confirm_layout.setSpacing(12)
        self.manual_confirm_check = QCheckBox("Подтверждение через Telegram")
        self.manual_confirm_check.setToolTip(
            "При нахождении игры отправит кнопки Принять/Отклонить в Telegram.\n"
            "Таймаут 20 сек — если не ответишь, Dota сама отклонит."
        )
        confirm_layout.addWidget(self.manual_confirm_check)
        confirm_layout.addStretch()
        layout.addLayout(confirm_layout)

        # ─── OCR Settings ───
        layout.addWidget(self._section_label("OCR"))

        ocr_layout = QHBoxLayout()
        ocr_layout.setSpacing(24)

        int_label = QLabel("Интервал (сек):")
        self.interval_spin = QDoubleSpinBox()
        self.interval_spin.setRange(0.3, 5.0)
        self.interval_spin.setSingleStep(0.1)
        self.interval_spin.setValue(0.5)
        self.interval_spin.setFixedWidth(80)

        cd_label = QLabel("Кулдаун (сек):")
        self.cooldown_spin = QSpinBox()
        self.cooldown_spin.setRange(10, 120)
        self.cooldown_spin.setSingleStep(5)
        self.cooldown_spin.setValue(30)
        self.cooldown_spin.setFixedWidth(80)

        ocr_layout.addWidget(int_label)
        ocr_layout.addWidget(self.interval_spin)
        ocr_layout.addWidget(cd_label)
        ocr_layout.addWidget(self.cooldown_spin)
        ocr_layout.addStretch()
        layout.addLayout(ocr_layout)

        # ─── Quality filter ───
        layout.addWidget(self._section_label("ФИЛЬТР КАЧЕСТВА"))

        qf_layout = QHBoxLayout()
        qf_layout.setSpacing(12)

        self.quality_check = QCheckBox("Включить фильтр")
        self.quality_check.toggled.connect(self._toggle_quality)

        self.quality_combo = QComboBox()
        self.quality_combo.addItem("3 - Приемлемое", 3)
        self.quality_combo.addItem("4 - Хорошее", 4)
        self.quality_combo.addItem("5 - Отличное", 5)
        self.quality_combo.setCurrentIndex(1)
        self.quality_combo.setEnabled(False)
        self.quality_combo.setFixedWidth(160)

        qf_layout.addWidget(self.quality_check)
        qf_layout.addWidget(self.quality_combo)
        qf_layout.addStretch()
        layout.addLayout(qf_layout)

        # ─── Controls ───
        layout.addSpacing(20)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)

        self.start_btn = QPushButton("Start")
        self.start_btn.setObjectName("startButton")
        self.start_btn.setFixedHeight(36)
        self.start_btn.setMinimumWidth(120)
        self.start_btn.clicked.connect(self._start)

        self.stop_btn = QPushButton("Stop")
        self.stop_btn.setObjectName("stopButton")
        self.stop_btn.setFixedHeight(36)
        self.stop_btn.setMinimumWidth(120)
        self.stop_btn.setEnabled(False)
        self.stop_btn.clicked.connect(self._stop)

        self.save_btn = QPushButton("Save")
        self.save_btn.setFixedHeight(36)
        self.save_btn.setMinimumWidth(80)
        self.save_btn.clicked.connect(self._save_settings)

        btn_layout.addWidget(self.start_btn)
        btn_layout.addWidget(self.stop_btn)
        btn_layout.addStretch()
        btn_layout.addWidget(self.save_btn)
        layout.addLayout(btn_layout)

        # ─── Log ───
        layout.addSpacing(16)

        self.log_text = QTextEdit()
        self.log_text.setObjectName("logViewer")
        self.log_text.setReadOnly(True)
        self.log_text.setMinimumHeight(140)
        layout.addWidget(self.log_text, stretch=1)

    def _section_label(self, text):
        label = QLabel(text)
        label.setObjectName("sectionTitle")
        return label

    def _update_dota_status(self):
        screen = ScreenCapture()
        if screen.is_dota_running():
            self.dota_status_label.setText(screen.get_status_text())
            self.dota_status_label.setStyleSheet("color: #666666;")
        else:
            self.dota_status_label.setText("Dota 2 не запущена (fallback на монитор)")
            self.dota_status_label.setStyleSheet("color: #555555;")

    def _toggle_quality(self, checked):
        self.quality_combo.setEnabled(checked)

    def _load_settings(self):
        self.bot_token_input.setText(self.config.get('TELEGRAM_BOT_TOKEN', ''))
        self.chat_id_input.setText(self.config.get('TELEGRAM_CHAT_ID', ''))

        monitor_num = self.config.get_int('MONITOR_NUMBER', 1)
        for i in range(self.monitor_combo.count()):
            if self.monitor_combo.itemData(i) == monitor_num:
                self.monitor_combo.setCurrentIndex(i)
                break

        if self.config.get_bool('QUALITY_FILTER_ENABLED'):
            self.quality_check.setChecked(True)
            min_q = self.config.get_int('MIN_QUALITY', 4)
            for i in range(self.quality_combo.count()):
                if self.quality_combo.itemData(i) == min_q:
                    self.quality_combo.setCurrentIndex(i)
                    break

        self.manual_confirm_check.setChecked(self.config.get_bool('MANUAL_CONFIRM'))

    def _save_settings(self):
        self.config.set('TELEGRAM_BOT_TOKEN', self.bot_token_input.text().strip())
        self.config.set('TELEGRAM_CHAT_ID', self.chat_id_input.text().strip())
        self.config.set('MONITOR_NUMBER', self.monitor_combo.currentData())
        self.config.set('QUALITY_FILTER_ENABLED', 'true' if self.quality_check.isChecked() else 'false')
        self.config.set('MIN_QUALITY', self.quality_combo.currentData())
        self.config.set('MANUAL_CONFIRM', 'true' if self.manual_confirm_check.isChecked() else 'false')
        self.config.save()
        self._append_log("Настройки сохранены", "INFO")

    def _start(self):
        if self.is_running:
            return

        bot_token = self.bot_token_input.text().strip()
        chat_id = self.chat_id_input.text().strip()

        monitor_number = self.monitor_combo.currentData()
        screen = ScreenCapture(monitor_number)
        self._update_dota_status()
        ocr = OCREngine()

        notifier = None
        if bot_token and chat_id:
            notifier = TelegramNotifier(bot_token, chat_id)

        self.acceptor = AutoAcceptor(screen, ocr, notifier)
        self.acceptor.configure(
            auto_click=self.active_radio.isChecked(),
            check_interval=self.interval_spin.value(),
            cooldown=self.cooldown_spin.value(),
            quality_filter_enabled=self.quality_check.isChecked(),
            min_quality=self.quality_combo.currentData() or 4,
            manual_confirm=self.manual_confirm_check.isChecked()
        )

        self.thread = threading.Thread(target=self.acceptor.start, daemon=True)
        self.thread.start()

        self.is_running = True
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self._set_inputs_enabled(False)

        mode = "тестовый" if self.test_radio.isChecked() else "активный"
        self._append_log(f"Мониторинг запущен — {mode}", "INFO")

    def _stop(self):
        if not self.is_running:
            return

        if self.acceptor:
            self.acceptor.stop()

        self.is_running = False
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self._set_inputs_enabled(True)
        self._append_log("Мониторинг остановлен", "INFO")

    def _set_inputs_enabled(self, enabled):
        self.bot_token_input.setEnabled(enabled)
        self.chat_id_input.setEnabled(enabled)
        self.monitor_combo.setEnabled(enabled)
        self.test_radio.setEnabled(enabled)
        self.active_radio.setEnabled(enabled)
        self.interval_spin.setEnabled(enabled)
        self.cooldown_spin.setEnabled(enabled)
        self.quality_check.setEnabled(enabled)
        self.manual_confirm_check.setEnabled(enabled)
        if enabled:
            self.quality_combo.setEnabled(self.quality_check.isChecked())
        else:
            self.quality_combo.setEnabled(False)

    def _append_log(self, message, level="INFO"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        colors = {
            'INFO': '#666666',
            'WARNING': '#888855',
            'ERROR': '#885555',
            'DEBUG': '#555555'
        }
        color = colors.get(level, '#666666')
        self.log_text.append(
            f'<span style="color:#444444">[{timestamp}]</span> '
            f'<span style="color:{color}">{message}</span>'
        )

    def cleanup(self):
        """Вызывается при закрытии приложения"""
        if self.is_running:
            self._stop()
