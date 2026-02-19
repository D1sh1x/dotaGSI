from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QListWidget, QStackedWidget, QLabel, QFrame
)
from PyQt6.QtCore import Qt, QSize

from gui.styles import DARK_STYLE
from gui.pages.auto_accept_page import AutoAcceptPage
from gui.pages.placeholder_page import PlaceholderPage
from core.config import Config


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Dota Assistant")
        self.setMinimumSize(900, 620)
        self.resize(960, 660)

        self.setStyleSheet(DARK_STYLE)

        self.config = Config()

        central = QWidget()
        self.setCentralWidget(central)

        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # ─── Main area: sidebar + content ───
        body = QWidget()
        body_layout = QHBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(0)

        # Sidebar
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(200)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)

        # App title in sidebar
        title = QLabel("DOTA ASSISTANT")
        title.setObjectName("appTitle")
        sidebar_layout.addWidget(title)

        subtitle = QLabel("v1.0")
        subtitle.setObjectName("appSubtitle")
        sidebar_layout.addWidget(subtitle)

        # Feature list
        self.feature_list = QListWidget()
        self.feature_list.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.feature_list.currentRowChanged.connect(self._switch_page)
        sidebar_layout.addWidget(self.feature_list)

        body_layout.addWidget(sidebar)

        # Content area
        content = QWidget()
        content.setObjectName("contentArea")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        self.stack = QStackedWidget()
        content_layout.addWidget(self.stack)

        body_layout.addWidget(content)

        root_layout.addWidget(body, stretch=1)

        # ─── Status bar ───
        self.status_bar = QLabel("  Ready")
        self.status_bar.setObjectName("statusBar")
        self.status_bar.setFixedHeight(28)
        root_layout.addWidget(self.status_bar)

        # ─── Register pages ───
        self._pages = []
        self._register_pages()

        # Select first page
        if self.feature_list.count() > 0:
            self.feature_list.setCurrentRow(0)

    def _register_pages(self):
        pages = [
            ("Auto Accept", AutoAcceptPage(self.config)),
            ("Draft Analyzer", PlaceholderPage(
                "Draft Analyzer",
                "Анализ драфта: контрпики, синергии, винрейты героев"
            )),
            ("Gank Analyzer", PlaceholderPage(
                "Gank Analyzer",
                "Анализ миникарты и предупреждения о ганках"
            )),
            ("Item Advisor", PlaceholderPage(
                "Item Advisor",
                "Подсказка по айтем билду в зависимости от драфта"
            )),
            ("Farm Patterns", PlaceholderPage(
                "Farm Patterns",
                "Оптимальные фарм-паттерны и маршруты на карте"
            )),
        ]

        for name, page in pages:
            self.feature_list.addItem(name)
            self.stack.addWidget(page)
            self._pages.append(page)

    def _switch_page(self, index):
        if 0 <= index < self.stack.count():
            self.stack.setCurrentIndex(index)

    def closeEvent(self, event):
        for page in self._pages:
            if hasattr(page, 'cleanup'):
                page.cleanup()
        event.accept()
