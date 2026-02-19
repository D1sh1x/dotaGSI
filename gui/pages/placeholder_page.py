from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt6.QtCore import Qt


class PlaceholderPage(QWidget):
    """Заглушка для будущих фич"""

    def __init__(self, title, description):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 24, 32, 16)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title_label = QLabel(title)
        title_label.setObjectName("comingSoonLabel")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        soon_label = QLabel("Coming soon")
        soon_label.setObjectName("comingSoonLabel")
        soon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        desc_label = QLabel(description)
        desc_label.setObjectName("comingSoonDesc")
        desc_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc_label.setWordWrap(True)

        layout.addStretch()
        layout.addWidget(title_label)
        layout.addSpacing(12)
        layout.addWidget(soon_label)
        layout.addSpacing(8)
        layout.addWidget(desc_label)
        layout.addStretch()
