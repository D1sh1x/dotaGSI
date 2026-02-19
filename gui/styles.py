DARK_STYLE = """
QMainWindow {
    background-color: #0a0a0a;
}

/* ─── Sidebar ─── */
#sidebar {
    background-color: #0f0f0f;
    border-right: 1px solid #1a1a1a;
}

#sidebar QListWidget {
    background-color: transparent;
    border: none;
    outline: none;
    font-size: 13px;
    color: #888888;
    padding-top: 12px;
}

#sidebar QListWidget::item {
    padding: 14px 20px;
    border: none;
    border-left: 3px solid transparent;
}

#sidebar QListWidget::item:selected {
    background-color: #161616;
    color: #e0e0e0;
    border-left: 3px solid #555555;
}

#sidebar QListWidget::item:hover:!selected {
    background-color: #121212;
    color: #b0b0b0;
}

#appTitle {
    color: #cccccc;
    font-size: 16px;
    font-weight: bold;
    padding: 20px 20px 4px 20px;
}

#appSubtitle {
    color: #444444;
    font-size: 10px;
    padding: 0px 20px 16px 20px;
}

/* ─── Content area ─── */
#contentArea {
    background-color: #0a0a0a;
}

/* ─── Page titles ─── */
#pageTitle {
    color: #cccccc;
    font-size: 18px;
    font-weight: bold;
    padding-bottom: 8px;
}

#pageSubtitle {
    color: #444444;
    font-size: 11px;
    padding-bottom: 20px;
}

/* ─── Section groups ─── */
#sectionTitle {
    color: #777777;
    font-size: 11px;
    font-weight: bold;
    text-transform: uppercase;
    padding: 16px 0 6px 0;
    letter-spacing: 1px;
}

/* ─── Labels ─── */
QLabel {
    color: #999999;
    font-size: 12px;
}

/* ─── Inputs ─── */
QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {
    background-color: #141414;
    border: 1px solid #222222;
    border-radius: 4px;
    padding: 6px 10px;
    color: #cccccc;
    font-size: 12px;
    selection-background-color: #333333;
}

QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {
    border: 1px solid #444444;
}

QComboBox::drop-down {
    border: none;
    padding-right: 8px;
}

QComboBox QAbstractItemView {
    background-color: #141414;
    border: 1px solid #222222;
    color: #cccccc;
    selection-background-color: #222222;
}

/* ─── Checkboxes & Radio ─── */
QCheckBox, QRadioButton {
    color: #999999;
    font-size: 12px;
    spacing: 8px;
}

QCheckBox::indicator, QRadioButton::indicator {
    width: 14px;
    height: 14px;
    border: 1px solid #333333;
    background-color: #141414;
    border-radius: 3px;
}

QRadioButton::indicator {
    border-radius: 7px;
}

QCheckBox::indicator:checked, QRadioButton::indicator:checked {
    background-color: #555555;
    border-color: #666666;
}

/* ─── Buttons ─── */
QPushButton {
    background-color: #1a1a1a;
    border: 1px solid #2a2a2a;
    border-radius: 4px;
    padding: 8px 20px;
    color: #bbbbbb;
    font-size: 12px;
    font-weight: bold;
}

QPushButton:hover {
    background-color: #222222;
    border-color: #333333;
}

QPushButton:pressed {
    background-color: #161616;
}

QPushButton:disabled {
    background-color: #0f0f0f;
    color: #444444;
    border-color: #1a1a1a;
}

#startButton {
    background-color: #1a1a1a;
    border-color: #2a2a2a;
    color: #aaaaaa;
}

#startButton:hover {
    background-color: #222222;
}

#stopButton {
    background-color: #1a1a1a;
    border-color: #2a2a2a;
    color: #aaaaaa;
}

#stopButton:hover {
    background-color: #222222;
}

/* ─── Log viewer ─── */
#logViewer {
    background-color: #0e0e0e;
    border: 1px solid #1a1a1a;
    border-radius: 4px;
    color: #777777;
    font-family: 'Consolas', 'Courier New', monospace;
    font-size: 11px;
    padding: 8px;
}

/* ─── Status bar ─── */
#statusBar {
    background-color: #0c0c0c;
    border-top: 1px solid #1a1a1a;
    padding: 6px 16px;
    color: #555555;
    font-size: 11px;
}

/* ─── Scrollbar ─── */
QScrollBar:vertical {
    background-color: #0a0a0a;
    width: 6px;
    border: none;
}

QScrollBar::handle:vertical {
    background-color: #222222;
    border-radius: 3px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background-color: #333333;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}

QScrollBar:horizontal {
    height: 0;
}

/* ─── Coming soon placeholder ─── */
#comingSoonLabel {
    color: #333333;
    font-size: 24px;
    font-weight: bold;
}

#comingSoonDesc {
    color: #282828;
    font-size: 12px;
}
"""
