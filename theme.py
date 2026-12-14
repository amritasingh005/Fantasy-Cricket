"""Solid-colour Light and Dark Mode themes for the Fantasy Cricket application.

Strictly uses solid colours only (no gradients) with a cricket-inspired palette:
dark navy blue, white, light grey, solid green, and dark charcoal.
"""

from typing import Dict

LIGHT_PALETTE: Dict[str, str] = {
    "window_bg": "#F2F4F7",
    "surface": "#FFFFFF",
    "surface_alt": "#E9EEF5",
    "header_bg": "#0F1E36",
    "header_text": "#FFFFFF",
    "text_primary": "#1A1D23",
    "text_secondary": "#475569",
    "accent_green": "#15803D",
    "accent_green_hover": "#166534",
    "accent_navy": "#162B4D",
    "accent_navy_hover": "#1E3A66",
    "neutral_btn": "#E2E8F0",
    "neutral_btn_hover": "#CBD5E1",
    "danger_btn": "#B91C1C",
    "danger_btn_hover": "#991B1B",
    "border": "#CBD5E1",
    "input_bg": "#FFFFFF",
    "list_selected_bg": "#15803D",
    "list_selected_text": "#FFFFFF",
    "badge_text": "#0F1E36",
    "badge_green_text": "#15803D",
}

DARK_PALETTE: Dict[str, str] = {
    "window_bg": "#161A20",
    "surface": "#202630",
    "surface_alt": "#2A313D",
    "header_bg": "#0F1E36",
    "header_text": "#FFFFFF",
    "text_primary": "#F1F5F9",
    "text_secondary": "#CBD5E1",
    "accent_green": "#16A34A",
    "accent_green_hover": "#15803D",
    "accent_navy": "#1D3557",
    "accent_navy_hover": "#274775",
    "neutral_btn": "#2D3542",
    "neutral_btn_hover": "#3A4454",
    "danger_btn": "#DC2626",
    "danger_btn_hover": "#B91C1C",
    "border": "#364050",
    "input_bg": "#1A1F28",
    "list_selected_bg": "#16A34A",
    "list_selected_text": "#FFFFFF",
    "badge_text": "#FFFFFF",
    "badge_green_text": "#4ADE80",
}

THEMES: Dict[str, Dict[str, str]] = {
    "light": LIGHT_PALETTE,
    "dark": DARK_PALETTE,
}


def build_stylesheet(mode: str = "light") -> str:
    """Build a solid-colour PyQt5 stylesheet for the requested mode ('light' or 'dark')."""
    p = DARK_PALETTE if mode == "dark" else LIGHT_PALETTE

    return f"""
    QMainWindow, QDialog {{
        background-color: {p['window_bg']};
        color: {p['text_primary']};
        font-family: "Segoe UI";
        font-size: 10pt;
    }}

    QWidget {{
        color: {p['text_primary']};
        font-family: "Segoe UI";
    }}

    QWidget#centralwidget {{
        background-color: {p['window_bg']};
    }}

    QFrame#topHeaderFrame {{
        background-color: {p['header_bg']};
        border: none;
        border-radius: 8px;
    }}

    QFrame#topHeaderFrame QLabel {{
        color: {p['header_text']};
        background-color: transparent;
    }}

    QFrame[card="true"] {{
        background-color: {p['surface']};
        border: 1px solid {p['border']};
        border-radius: 10px;
    }}

    QFrame[subcard="true"] {{
        background-color: {p['surface_alt']};
        border: 1px solid {p['border']};
        border-radius: 8px;
    }}

    QGroupBox {{
        background-color: {p['surface']};
        border: 1px solid {p['border']};
        border-radius: 10px;
        margin-top: 12px;
        padding-top: 12px;
        font-weight: bold;
        color: {p['text_primary']};
    }}

    QGroupBox::title {{
        subcontrol-origin: margin;
        left: 14px;
        padding: 0 6px;
        color: {p['text_primary']};
        background-color: {p['surface']};
    }}

    QLabel {{
        background-color: transparent;
        color: {p['text_primary']};
    }}

    QLabel[muted="true"] {{
        color: {p['text_secondary']};
    }}

    QLabel[accent="true"] {{
        color: {p['badge_green_text']};
        font-weight: bold;
    }}

    QLabel[navy="true"] {{
        color: {p['badge_text']};
        font-weight: bold;
    }}

    QLineEdit, QComboBox {{
        background-color: {p['input_bg']};
        color: {p['text_primary']};
        border: 1px solid {p['border']};
        border-radius: 6px;
        padding: 7px 10px;
        min-height: 20px;
    }}

    QLineEdit:focus, QComboBox:focus {{
        border: 2px solid {p['accent_green']};
    }}

    QComboBox QAbstractItemView {{
        background-color: {p['surface']};
        color: {p['text_primary']};
        selection-background-color: {p['accent_green']};
        selection-color: #FFFFFF;
        border: 1px solid {p['border']};
    }}

    QListWidget {{
        background-color: {p['input_bg']};
        color: {p['text_primary']};
        border: 1px solid {p['border']};
        border-radius: 6px;
        padding: 4px;
        outline: none;
    }}

    QListWidget::item {{
        padding: 7px 10px;
        border-radius: 4px;
        margin: 1px 0;
    }}

    QListWidget::item:selected {{
        background-color: {p['list_selected_bg']};
        color: {p['list_selected_text']};
        font-weight: bold;
    }}

    QListWidget::item:hover:!selected {{
        background-color: {p['surface_alt']};
    }}

    QPushButton {{
        background-color: {p['neutral_btn']};
        color: {p['text_primary']};
        border: 1px solid {p['border']};
        border-radius: 6px;
        padding: 7px 14px;
        font-weight: bold;
    }}

    QPushButton:hover {{
        background-color: {p['neutral_btn_hover']};
    }}

    QPushButton:disabled {{
        background-color: {p['surface_alt']};
        color: {p['text_secondary']};
        border: 1px solid {p['border']};
    }}

    QPushButton[variant="primary"] {{
        background-color: {p['accent_green']};
        color: #FFFFFF;
        border: none;
    }}

    QPushButton[variant="primary"]:hover {{
        background-color: {p['accent_green_hover']};
    }}

    QPushButton[variant="navy"] {{
        background-color: {p['accent_navy']};
        color: #FFFFFF;
        border: none;
    }}

    QPushButton[variant="navy"]:hover {{
        background-color: {p['accent_navy_hover']};
    }}

    QPushButton[variant="danger"] {{
        background-color: {p['danger_btn']};
        color: #FFFFFF;
        border: none;
    }}

    QPushButton[variant="danger"]:hover {{
        background-color: {p['danger_btn_hover']};
    }}

    QPushButton[toggle="true"]:checked {{
        background-color: {p['accent_green']};
        color: #FFFFFF;
        border: 1px solid {p['accent_green']};
    }}

    QPushButton[themeToggle="true"] {{
        background-color: {p['accent_navy']};
        color: #CBD5E1;
        border: 1px solid #2C4A7A;
        padding: 5px 12px;
    }}

    QPushButton[themeToggle="true"]:hover {{
        background-color: {p['accent_navy_hover']};
        color: #FFFFFF;
    }}

    QPushButton[themeToggle="true"]:checked {{
        background-color: {p['accent_green']};
        color: #FFFFFF;
        border: 1px solid {p['accent_green']};
    }}

    QRadioButton[categoryToggle="true"] {{
        background-color: {p['neutral_btn']};
        color: {p['text_primary']};
        border: 1px solid {p['border']};
        border-radius: 6px;
        padding: 6px 12px;
        font-weight: bold;
    }}

    QRadioButton[categoryToggle="true"]::indicator {{
        width: 0px;
        height: 0px;
    }}

    QRadioButton[categoryToggle="true"]:hover {{
        background-color: {p['neutral_btn_hover']};
    }}

    QRadioButton[categoryToggle="true"]:checked {{
        background-color: {p['accent_green']};
        color: #FFFFFF;
        border: 1px solid {p['accent_green']};
    }}

    QRadioButton[categoryToggle="true"]:disabled {{
        background-color: {p['surface_alt']};
        color: {p['text_secondary']};
    }}

    QMenuBar {{
        background-color: {p['header_bg']};
        color: #FFFFFF;
        padding: 2px 6px;
    }}

    QMenuBar::item {{
        background-color: transparent;
        color: #FFFFFF;
        padding: 6px 12px;
        border-radius: 4px;
    }}

    QMenuBar::item:selected {{
        background-color: {p['accent_green']};
    }}

    QMenu {{
        background-color: {p['surface']};
        color: {p['text_primary']};
        border: 1px solid {p['border']};
    }}

    QMenu::item:selected {{
        background-color: {p['accent_green']};
        color: #FFFFFF;
    }}

    QStatusBar {{
        background-color: {p['surface']};
        color: {p['text_secondary']};
        border-top: 1px solid {p['border']};
    }}

    QFrame[frameShape="4"] {{
        color: {p['border']};
    }}
    """
