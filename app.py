"""
MP4 & Photo -> ASCII Art Converter (Linux Desktop App - PySide6)
Bilingual UI: Turkish (tr) and English (en) only.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from typing import Optional

import numpy as np
from PIL import Image
from PySide6 import QtCore, QtGui, QtWidgets

from ascii_engine import (
    ASCII_STYLES,
    COLOR_MODES,
    AsciiConfig,
    AsciiRenderer,
    VideoInfo,
    convert_image,
    convert_video,
    discover_monospace_fonts,
    export_ansi_text,
    export_plain_text,
    extract_preview_frame,
    find_default_font,
    probe_video,
)
from i18n import (
    COLOR_TEXTS,
    STYLE_TEXTS,
    TRANSLATIONS,
    detect_default_language,
    load_theme,
    save_language,
    save_theme,
)


DARK_STYLESHEET = """
QMainWindow, QWidget {
    background-color: #0e1117;
    color: #e6edf3;
    font-family: "Noto Sans", "DejaVu Sans", sans-serif;
    font-size: 13px;
}
QGroupBox {
    background-color: #161b22;
    border: 1px solid #2a313c;
    border-radius: 10px;
    margin-top: 14px;
    padding: 12px 10px 10px 10px;
    font-weight: 600;
    color: #79c0ff;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
    background-color: #161b22;
}
QLabel {
    background-color: transparent;
}
QLineEdit, QComboBox, QSpinBox {
    background-color: #0d1117;
    border: 1px solid #30363d;
    border-radius: 6px;
    padding: 6px 8px;
    color: #e6edf3;
}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus {
    border: 1px solid #58a6ff;
}
QComboBox::drop-down {
    border: none;
    width: 24px;
}
QPushButton {
    background-color: #21262d;
    border: 1px solid #30363d;
    border-radius: 7px;
    padding: 7px 14px;
    color: #e6edf3;
    font-weight: 500;
}
QPushButton:hover {
    background-color: #30363d;
    border-color: #58a6ff;
}
QPushButton:pressed {
    background-color: #1b1f24;
}
QPushButton:disabled {
    background-color: #161b22;
    color: #6e7681;
    border-color: #21262d;
}
QPushButton#primaryBtn {
    background-color: #238636;
    border: 1px solid #2ea043;
    color: #ffffff;
    font-weight: 700;
    font-size: 14px;
    padding: 10px 18px;
}
QPushButton#primaryBtn:hover {
    background-color: #2ea043;
}
QPushButton#dangerBtn {
    background-color: #da3633;
    border: 1px solid #f85149;
    color: #ffffff;
    font-weight: 700;
    padding: 10px 18px;
}
QPushButton#chipBtn {
    background-color: #1f242c;
    border: 1px solid #30363d;
    border-radius: 5px;
    padding: 3px 8px;
    font-family: monospace;
    font-weight: 700;
}
QPushButton#chipBtn:hover {
    border-color: #58a6ff;
    background-color: #262c36;
}
QSlider::groove:horizontal {
    height: 6px;
    background: #21262d;
    border-radius: 3px;
}
QSlider::handle:horizontal {
    background: #58a6ff;
    border: 2px solid #0e1117;
    width: 16px;
    height: 16px;
    margin: -5px 0;
    border-radius: 8px;
}
QSlider::sub-page:horizontal {
    background: #1f6feb;
    border-radius: 3px;
}
QProgressBar {
    background-color: #161b22;
    border: 1px solid #30363d;
    border-radius: 7px;
    text-align: center;
    color: #ffffff;
    font-weight: 600;
    min-height: 22px;
}
QProgressBar::chunk {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #1f6feb, stop:1 #2ea043);
    border-radius: 6px;
}
QScrollArea {
    border: none;
    background-color: transparent;
}
QCheckBox {
    spacing: 8px;
}
QCheckBox::indicator {
    width: 17px;
    height: 17px;
    border-radius: 4px;
    border: 1px solid #30363d;
    background-color: #0d1117;
}
QCheckBox::indicator:checked {
    background-color: #238636;
    border-color: #2ea043;
}
"""

LIGHT_STYLESHEET = """
QMainWindow, QWidget {
    background-color: #f6f8fa;
    color: #24292e;
    font-family: "Noto Sans", "DejaVu Sans", sans-serif;
    font-size: 13px;
}
QGroupBox {
    background-color: #ffffff;
    border: 1px solid #d1d5da;
    border-radius: 8px;
    margin-top: 14px;
    padding: 12px 10px 10px 10px;
    font-weight: 600;
    color: #0366d6;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
    background-color: #ffffff;
}
QLabel {
    background-color: transparent;
}
QLineEdit, QComboBox, QSpinBox {
    background-color: #ffffff;
    border: 1px solid #d1d5da;
    border-radius: 6px;
    padding: 6px 8px;
    color: #24292e;
}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus {
    border: 1px solid #0366d6;
}
QComboBox::drop-down {
    border: none;
    width: 24px;
}
QPushButton {
    background-color: #fafbfc;
    border: 1px solid #d1d5da;
    border-radius: 6px;
    padding: 7px 14px;
    color: #24292e;
    font-weight: 500;
}
QPushButton:hover {
    background-color: #f3f4f6;
    border-color: #0366d6;
}
QPushButton:pressed {
    background-color: #eaecef;
}
QPushButton:disabled {
    background-color: #f6f8fa;
    color: #8b949e;
    border-color: #d1d5da;
}
QPushButton#primaryBtn {
    background-color: #238636;
    border: 1px solid #2ea043;
    color: #ffffff;
    font-weight: 700;
    font-size: 14px;
    padding: 10px 18px;
}
QPushButton#primaryBtn:hover {
    background-color: #2ea043;
}
QPushButton#dangerBtn {
    background-color: #cb2431;
    border: 1px solid #a00e1e;
    color: #ffffff;
    font-weight: 700;
    padding: 10px 18px;
}
QPushButton#chipBtn {
    background-color: #f3f4f6;
    border: 1px solid #d1d5da;
    border-radius: 5px;
    padding: 3px 8px;
    font-family: monospace;
    font-weight: 700;
}
QPushButton#chipBtn:hover {
    border-color: #0366d6;
    background-color: #eaecef;
}
QSlider::groove:horizontal {
    height: 6px;
    background: #d1d5da;
    border-radius: 3px;
}
QSlider::handle:horizontal {
    background: #0366d6;
    border: 2px solid #f6f8fa;
    width: 16px;
    height: 16px;
    margin: -5px 0;
    border-radius: 8px;
}
QSlider::sub-page:horizontal {
    background: #0366d6;
    border-radius: 3px;
}
QProgressBar {
    background-color: #f3f4f6;
    border: 1px solid #d1d5da;
    border-radius: 7px;
    text-align: center;
    color: #24292e;
    font-weight: 600;
    min-height: 22px;
}
QProgressBar::chunk {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0366d6, stop:1 #238636);
    border-radius: 6px;
}
QScrollArea {
    border: none;
    background-color: transparent;
}
QCheckBox {
    spacing: 8px;
}
QCheckBox::indicator {
    width: 17px;
    height: 17px;
    border-radius: 4px;
    border: 1px solid #d1d5da;
    background-color: #ffffff;
}
QCheckBox::indicator:checked {
    background-color: #238636;
    border-color: #2ea043;
}
"""

NORD_STYLESHEET = """
QMainWindow, QWidget {
    background-color: #2e3440;
    color: #d8dee9;
    font-family: "Noto Sans", "DejaVu Sans", sans-serif;
    font-size: 13px;
}
QGroupBox {
    background-color: #3b4252;
    border: 1px solid #4c566a;
    border-radius: 8px;
    margin-top: 14px;
    padding: 12px 10px 10px 10px;
    font-weight: 600;
    color: #88c0d0;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
    background-color: #3b4252;
}
QLabel {
    background-color: transparent;
}
QLineEdit, QComboBox, QSpinBox {
    background-color: #3b4252;
    border: 1px solid #4c566a;
    border-radius: 6px;
    padding: 6px 8px;
    color: #d8dee9;
}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus {
    border: 1px solid #88c0d0;
}
QComboBox::drop-down {
    border: none;
    width: 24px;
}
QPushButton {
    background-color: #434c5e;
    border: 1px solid #4c566a;
    border-radius: 6px;
    padding: 7px 14px;
    color: #d8dee9;
    font-weight: 500;
}
QPushButton:hover {
    background-color: #4c566a;
    border-color: #88c0d0;
}
QPushButton:pressed {
    background-color: #3b4252;
}
QPushButton:disabled {
    background-color: #3b4252;
    color: #6e7e8a;
    border-color: #4c566a;
}
QPushButton#primaryBtn {
    background-color: #88c0d0;
    border: 1px solid #88c0d0;
    color: #2e3440;
    font-weight: 700;
    font-size: 14px;
    padding: 10px 18px;
}
QPushButton#primaryBtn:hover {
    background-color: #81a1c1;
}
QPushButton#dangerBtn {
    background-color: #bf616a;
    border: 1px solid #bf616a;
    color: #2e3440;
    font-weight: 700;
    padding: 10px 18px;
}
QPushButton#chipBtn {
    background-color: #434c5e;
    border: 1px solid #4c566a;
    border-radius: 5px;
    padding: 3px 8px;
    font-family: monospace;
    font-weight: 700;
}
QPushButton#chipBtn:hover {
    border-color: #88c0d0;
    background-color: #4c566a;
}
QSlider::groove:horizontal {
    height: 6px;
    background: #4c566a;
    border-radius: 3px;
}
QSlider::handle:horizontal {
    background: #88c0d0;
    border: 2px solid #2e3440;
    width: 16px;
    height: 16px;
    margin: -5px 0;
    border-radius: 8px;
}
QSlider::sub-page:horizontal {
    background: #88c0d0;
    border-radius: 3px;
}
QProgressBar {
    background-color: #3b4252;
    border: 1px solid #4c566a;
    border-radius: 7px;
    text-align: center;
    color: #d8dee9;
    font-weight: 600;
    min-height: 22px;
}
QProgressBar::chunk {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #88c0d0, stop:1 #8fbcbb);
    border-radius: 6px;
}
QScrollArea {
    border: none;
    background-color: transparent;
}
QCheckBox {
    spacing: 8px;
}
QCheckBox::indicator {
    width: 17px;
    height: 17px;
    border-radius: 4px;
    border: 1px solid #4c566a;
    background-color: #3b4252;
}
QCheckBox::indicator:checked {
    background-color: #88c0d0;
    border-color: #88c0d0;
}
"""

CLASSIC_STYLESHEET = """
QMainWindow, QWidget {
    background-color: #d3d3cf;
    color: #000000;
    font-family: "DejaVu Sans", sans-serif;
    font-size: 12px;
}
QGroupBox {
    background-color: #e7e7e2;
    border: 2px solid #808080;
    border-radius: 0;
    margin-top: 12px;
    padding: 8px 8px 8px 8px;
    font-weight: bold;
    color: #000080;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 4px;
    background-color: #e7e7e2;
}
QLabel {
    background-color: transparent;
    color: #000000;
}
QLineEdit, QComboBox, QSpinBox {
    background-color: #ffffff;
    border: 2px outset #c0c0c0;
    border-radius: 0;
    padding: 4px 6px;
    color: #000000;
}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus {
    border: 2px solid #000080;
}
QComboBox::drop-down {
    border: none;
    width: 20px;
}
QPushButton {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #e7e7e2, stop:1 #c0c0c0);
    border: 2px outset #c0c0c0;
    border-radius: 0;
    padding: 6px 12px;
    color: #000000;
    font-weight: bold;
    min-width: 70px;
}
QPushButton:hover {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #ffffff, stop:1 #d3d3cf);
    border-color: #808080;
}
QPushButton:pressed {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #c0c0c0, stop:1 #e7e7e2);
    border: 2px inset #c0c0c0;
}
QPushButton:disabled {
    background-color: #e7e7e2;
    color: #808080;
    border: 2px outset #c0c0c0;
}
QPushButton#primaryBtn {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #00a0e8, stop:1 #0078d7);
    border: 2px outset #0078d7;
    color: #ffffff;
    font-weight: bold;
    font-size: 13px;
    padding: 8px 16px;
    min-width: 100px;
}
QPushButton#primaryBtn:hover {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #4db8ff, stop:1 #00a0e8);
}
QPushButton#dangerBtn {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #ff6b6b, stop:1 #cc0000);
    border: 2px outset #cc0000;
    color: #ffffff;
    font-weight: bold;
    padding: 8px 16px;
}
QPushButton#chipBtn {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #e7e7e2, stop:1 #c0c0c0);
    border: 2px outset #c0c0c0;
    border-radius: 0;
    padding: 2px 6px;
    font-family: monospace;
    font-weight: bold;
}
QPushButton#chipBtn:hover {
    border-color: #000080;
    background-color: #d3d3cf;
}
QSlider::groove:horizontal {
    height: 8px;
    background: #c0c0c0;
    border: 1px outset #c0c0c0;
    border-radius: 0;
}
QSlider::handle:horizontal {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #e7e7e2, stop:1 #c0c0c0);
    border: 2px outset #c0c0c0;
    width: 14px;
    height: 14px;
    margin: -3px 0;
    border-radius: 0;
}
QSlider::sub-page:horizontal {
    background: #0078d7;
}
QProgressBar {
    background-color: #c0c0c0;
    border: 2px inset #c0c0c0;
    border-radius: 0;
    text-align: center;
    color: #000000;
    font-weight: bold;
    min-height: 20px;
    text-align: center;
}
QProgressBar::chunk {
    background-color: #0078d7;
    border: 1px solid #0078d7;
}
QScrollArea {
    border: none;
    background-color: transparent;
}
QCheckBox {
    spacing: 6px;
    color: #000000;
}
QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border: 2px outset #c0c0c0;
    background-color: #ffffff;
}
QCheckBox::indicator:checked {
    background-color: #c0c0c0;
    border: 2px inset #c0c0c0;
    image: url(:/check);
}
"""

CLASSIC_DARK_STYLESHEET = """
QMainWindow, QWidget {
    background-color: #000000;
    color: #c0c0c0;
    font-family: "DejaVu Sans", sans-serif;
    font-size: 12px;
}
QGroupBox {
    background-color: #1a1a1a;
    border: 2px solid #808080;
    border-radius: 0;
    margin-top: 12px;
    padding: 8px 8px 8px 8px;
    font-weight: bold;
    color: #00a0e8;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 4px;
    background-color: #1a1a1a;
}
QLabel {
    background-color: transparent;
    color: #c0c0c0;
}
QLineEdit, QComboBox, QSpinBox {
    background-color: #0d0d0d;
    border: 2px outset #c0c0c0;
    border-radius: 0;
    padding: 4px 6px;
    color: #c0c0c0;
}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus {
    border: 2px solid #00a0e8;
}
QComboBox::drop-down {
    border: none;
    width: 20px;
}
QPushButton {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #2a2a2a, stop:1 #1a1a1a);
    border: 2px outset #c0c0c0;
    border-radius: 0;
    padding: 6px 12px;
    color: #c0c0c0;
    font-weight: bold;
    min-width: 70px;
}
QPushButton:hover {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #404040, stop:1 #2a2a2a);
    border-color: #00a0e8;
}
QPushButton:pressed {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #1a1a1a, stop:1 #2a2a2a);
    border: 2px inset #c0c0c0;
}
QPushButton:disabled {
    background-color: #1a1a1a;
    color: #606060;
    border: 2px outset #c0c0c0;
}
QPushButton#primaryBtn {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #00a0e8, stop:1 #0078d7);
    border: 2px outset #00a0e8;
    color: #ffffff;
    font-weight: bold;
    font-size: 13px;
    padding: 8px 16px;
    min-width: 100px;
}
QPushButton#primaryBtn:hover {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #4db8ff, stop:1 #00a0e8);
}
QPushButton#dangerBtn {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #ff6b6b, stop:1 #cc0000);
    border: 2px outset #cc0000;
    color: #ffffff;
    font-weight: bold;
    padding: 8px 16px;
}
QPushButton#chipBtn {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #2a2a2a, stop:1 #1a1a1a);
    border: 2px outset #c0c0c0;
    border-radius: 0;
    padding: 2px 6px;
    font-family: monospace;
    font-weight: bold;
    color: #c0c0c0;
}
QPushButton#chipBtn:hover {
    border-color: #00a0e8;
    background-color: #2a2a2a;
}
QSlider::groove:horizontal {
    height: 8px;
    background: #c0c0c0;
    border: 1px outset #c0c0c0;
    border-radius: 0;
}
QSlider::handle:horizontal {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #2a2a2a, stop:1 #1a1a1a);
    border: 2px outset #c0c0c0;
    width: 14px;
    height: 14px;
    margin: -3px 0;
    border-radius: 0;
}
QSlider::sub-page:horizontal {
    background: #00a0e8;
}
QProgressBar {
    background-color: #1a1a1a;
    border: 2px inset #c0c0c0;
    border-radius: 0;
    text-align: center;
    color: #c0c0c0;
    font-weight: bold;
    min-height: 20px;
    text-align: center;
}
QProgressBar::chunk {
    background-color: #00a0e8;
    border: 1px solid #00a0e8;
}
QScrollArea {
    border: none;
    background-color: transparent;
}
QCheckBox {
    spacing: 6px;
    color: #c0c0c0;
}
QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border: 2px outset #c0c0c0;
    background-color: #0d0d0d;
}
QCheckBox::indicator:checked {
    background-color: #c0c0c0;
    border: 2px inset #c0c0c0;
    image: url(:/check);
}
"""

CLASSIC_GTK_STYLESHEET = """
QMainWindow, QWidget {
    background-color: #eaece9;
    color: #000000;
    font-family: "Sans", sans-serif;
    font-size: 12px;
}
QGroupBox {
    background-color: #eaece9;
    border: 2px outset #c0c0c0;
    border-radius: 0;
    margin-top: 12px;
    padding: 8px 8px 8px 8px;
    font-weight: bold;
    color: #000080;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 4px;
    background-color: #eaece9;
}
QLabel {
    background-color: transparent;
    color: #000000;
}
QLineEdit, QComboBox, QSpinBox {
    background-color: #ffffff;
    border: 2px outset #c0c0c0;
    border-radius: 0;
    padding: 4px 6px;
    color: #000000;
}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus {
    border: 2px solid #000080;
}
QComboBox::drop-down {
    border: none;
    width: 20px;
}
QPushButton {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #e8e8e8, stop:1 #d0d0d0);
    border: 2px outset #c0c0c0;
    border-radius: 0;
    padding: 6px 12px;
    color: #000000;
    font-weight: bold;
    min-width: 70px;
}
QPushButton:hover {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #f0f0f0, stop:1 #e0e0e0);
    border-color: #808080;
}
QPushButton:pressed {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #d0d0d0, stop:1 #e8e8e8);
    border: 2px inset #c0c0c0;
}
QPushButton:disabled {
    background-color: #e0e0e0;
    color: #808080;
    border: 2px outset #c0c0c0;
}
QPushButton#primaryBtn {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #4da3ff, stop:1 #0078d7);
    border: 2px outset #0078d7;
    color: #ffffff;
    font-weight: bold;
    font-size: 13px;
    padding: 8px 16px;
    min-width: 100px;
}
QPushButton#primaryBtn:hover {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #6cb4ff, stop:1 #4da3ff);
}
QPushButton#dangerBtn {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #ff6b6b, stop:1 #cc0000);
    border: 2px outset #cc0000;
    color: #ffffff;
    font-weight: bold;
    padding: 8px 16px;
}
QPushButton#chipBtn {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #e8e8e8, stop:1 #d0d0d0);
    border: 2px outset #c0c0c0;
    border-radius: 0;
    padding: 2px 6px;
    font-family: monospace;
    font-weight: bold;
    color: #000000;
}
QPushButton#chipBtn:hover {
    border-color: #000080;
    background-color: #d0d0d0;
}
QSlider::groove:horizontal {
    height: 8px;
    background: #c0c0c0;
    border: 1px outset #c0c0c0;
    border-radius: 0;
}
QSlider::handle:horizontal {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #e8e8e8, stop:1 #d0d0d0);
    border: 2px outset #c0c0c0;
    width: 14px;
    height: 14px;
    margin: -3px 0;
    border-radius: 0;
}
QSlider::sub-page:horizontal {
    background: #0078d7;
}
QProgressBar {
    background-color: #c0c0c0;
    border: 2px inset #c0c0c0;
    border-radius: 0;
    text-align: center;
    color: #000000;
    font-weight: bold;
    min-height: 20px;
    text-align: center;
}
QProgressBar::chunk {
    background-color: #0078d7;
    border: 1px solid #0078d7;
}
QScrollArea {
    border: none;
    background-color: transparent;
}
QCheckBox {
    spacing: 6px;
    color: #000000;
}
QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border: 2px outset #c0c0c0;
    background-color: #ffffff;
}
QCheckBox::indicator:checked {
    background-color: #c0c0c0;
    border: 2px inset #c0c0c0;
    image: url(:/check);
}
"""

THEMES: dict[str, str] = {
    "dark": DARK_STYLESHEET,
    "light": LIGHT_STYLESHEET,
    "nord": NORD_STYLESHEET,
    "classic": CLASSIC_STYLESHEET,
    "classic_dark": CLASSIC_DARK_STYLESHEET,
    "classic_gtk": CLASSIC_GTK_STYLESHEET,
}

THEME_PREVIEW_COLORS: dict[str, dict[str, str]] = {
    "dark": {"bg": "#080a0e", "border": "#2a313c", "text": "#8b949e"},
    "light": {"bg": "#f3f4f6", "border": "#d1d5da", "text": "#6e7785"},
    "nord": {"bg": "#2e3440", "border": "#4c566a", "text": "#4c566a"},
    "classic": {"bg": "#d3d3cf", "border": "#808080", "text": "#000000"},
    "classic_dark": {"bg": "#000000", "border": "#808080", "text": "#c0c0c0"},
    "classic_gtk": {"bg": "#eaece9", "border": "#c0c0c0", "text": "#000000"},
}

def numpy_to_qimage(arr: np.ndarray) -> QtGui.QImage:
    h, w, ch = arr.shape
    bytes_per_line = ch * w
    return QtGui.QImage(arr.data, w, h, bytes_per_line, QtGui.QImage.Format.Format_RGB888).copy()


def _compose_view_image(
    raw_frame: np.ndarray, ascii_img: np.ndarray, view_mode: str, curtain_pos: float = 0.5
) -> np.ndarray:
    """Return the RGB image to display for 'ascii', 'split', 'orig', or 'curtain' view modes.

    Curtain mode: a vertical divider slides across the image.
    - curtain_pos = 0.0 (slider far left): divider at left edge -> entire image is ASCII.
    - curtain_pos = 1.0 (slider far right): divider at right edge -> entire image is original.
    Left of divider = original, right of divider = ASCII.
    """
    if view_mode == "orig":
        return raw_frame
    if view_mode == "ascii":
        return ascii_img
    if view_mode == "split":
        orig_pil = Image.fromarray(raw_frame, mode="RGB")
        target_h = ascii_img.shape[0]
        target_w = max(1, int(round(orig_pil.width * (target_h / orig_pil.height))))
        orig_resized = np.asarray(
            orig_pil.resize((target_w, target_h), Image.Resampling.BILINEAR), dtype=np.uint8
        )
        sep = np.full((target_h, 4, 3), 65, dtype=np.uint8)
        return np.concatenate([orig_resized, sep, ascii_img], axis=1)
    if view_mode == "curtain":
        h, w = ascii_img.shape[:2]
        orig_pil = Image.fromarray(raw_frame, mode="RGB")
        orig_resized = np.asarray(
            orig_pil.resize((w, h), Image.Resampling.BILINEAR), dtype=np.uint8
        )
        curtain_pos = max(0.0, min(1.0, float(curtain_pos)))
        x = int(round(w * curtain_pos))
        out = orig_resized.copy()
        # Right of divider -> ASCII; left of divider -> original
        if x < w:
            out[:, x:] = ascii_img[:, x:]
        # Draw bright vertical divider line
        line_half = 2
        l = max(0, x - line_half)
        r = min(w, x + line_half)
        if l < r:
            out[:, l:r] = 255
        return out
    return ascii_img


class PreviewLabel(QtWidgets.QLabel):
    """Aspect-preserving preview widget with drag-and-drop hint."""

    fileDropped = QtCore.Signal(str)
    curtainPositionChanged = QtCore.Signal(float)

    def __init__(self) -> None:
        super().__init__()
        self.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.setMinimumSize(480, 320)
        self.setAcceptDrops(True)
        self._pixmap: Optional[QtGui.QPixmap] = None
        self._bg_color = "#080a0e"
        self._border_color = "#2a313c"
        self._text_color = "#8b949e"
        self._curtain_pos = 0.5
        self._dragging = False
        self.set_empty_hint("")

    def set_theme_colors(self, bg: str, border: str, text: str) -> None:
        """Update preview colors to match the current theme."""
        self._bg_color = bg
        self._border_color = border
        self._text_color = text
        if self._pixmap is None:
            self.set_empty_hint(self.text())
        else:
            self.set_image_border()

    def set_empty_hint(self, text: str) -> None:
        self._pixmap = None
        self.setPixmap(QtGui.QPixmap())
        self.setStyleSheet(
            f"background-color: {self._bg_color}; border: 2px dashed {self._border_color}; "
            f"border-radius: 12px; color: {self._text_color};"
        )
        self.setText(text)

    def set_image_border(self) -> None:
        self.setStyleSheet(
            f"background-color: {self._bg_color}; border: 1px solid {self._border_color}; "
            f"border-radius: 12px;"
        )

    def set_image(self, arr: np.ndarray) -> None:
        qimg = numpy_to_qimage(arr)
        self._pixmap = QtGui.QPixmap.fromImage(qimg)
        self.set_image_border()
        self._update_scaled()

    def set_curtain_position(self, pos: float) -> None:
        """Set curtain divider position (0.0 to 1.0)."""
        self._curtain_pos = max(0.0, min(1.0, pos))

    def _update_scaled(self) -> None:
        if self._pixmap is None:
            return
        scaled = self._pixmap.scaled(
            self.size() - QtCore.QSize(8, 8),
            QtCore.Qt.AspectRatioMode.KeepAspectRatio,
            QtCore.Qt.TransformationMode.SmoothTransformation,
        )
        self.setPixmap(scaled)

    def resizeEvent(self, event: QtGui.QResizeEvent) -> None:
        super().resizeEvent(event)
        self._update_scaled()

    def mousePressEvent(self, event: QtGui.QMouseEvent) -> None:
        if event.button() == QtCore.Qt.MouseButton.LeftButton:
            self._dragging = True
            self._update_curtain_from_event(event)
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QtGui.QMouseEvent) -> None:
        if self._dragging:
            self._update_curtain_from_event(event)
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QtGui.QMouseEvent) -> None:
        if event.button() == QtCore.Qt.MouseButton.LeftButton:
            self._dragging = False
        super().mouseReleaseEvent(event)

    def _update_curtain_from_event(self, event: QtGui.QMouseEvent) -> None:
        """Compute curtain position from mouse event x-coordinate relative to pixmap."""
        if self._pixmap is None:
            return
        pixmap_rect = self.pixmap().rect()
        # Center the pixmap rect within the label (matching alignment)
        label_rect = self.rect()
        x_offset = (label_rect.width() - pixmap_rect.width()) // 2
        rel_x = event.position().x() - x_offset
        if 0 <= rel_x <= pixmap_rect.width():
            pos = rel_x / pixmap_rect.width()
            self.curtainPositionChanged.emit(pos)

    def dragEnterEvent(self, event: QtGui.QDragEnterEvent) -> None:
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event: QtGui.QDropEvent) -> None:
        urls = event.mimeData().urls()
        if urls:
            path = urls[0].toLocalFile()
            if path:
                self.fileDropped.emit(path)


class PlaybackWorker(QtCore.QThread):
    """Real-time video-to-ASCII playback inside the GUI with live filter updates & audio sync."""

    frameReady = QtCore.Signal()
    playbackEnded = QtCore.Signal(bool)
    playbackError = QtCore.Signal(str)

    def __init__(
        self,
        video_info: VideoInfo,
        config: AsciiConfig,
        view_mode: str,
        start_sec: float = 0.0,
        loop: bool = False,
        play_audio: bool = True,
    ) -> None:
        super().__init__()
        self.video_info = video_info
        self.start_sec = max(0.0, start_sec)
        self.loop = loop
        self.play_audio = play_audio

        self._cfg_lock = threading.Lock()
        self._cfg = config
        self._view_mode = view_mode
        self._cfg_dirty = True

        self._pkt_lock = threading.Lock()
        self._latest_packet: Optional[tuple[np.ndarray, np.ndarray, np.ndarray, float]] = None
        self._stop_event = threading.Event()

    def update_live_settings(self, config: AsciiConfig, view_mode: str, loop: bool) -> None:
        with self._cfg_lock:
            self._cfg = config
            self._view_mode = view_mode
            self.loop = loop
            self._cfg_dirty = True

    def stop(self) -> None:
        self._stop_event.set()

    def take_latest_packet(self) -> Optional[tuple[np.ndarray, np.ndarray, np.ndarray, float]]:
        with self._pkt_lock:
            pkt = self._latest_packet
            self._latest_packet = None
            return pkt

    def run(self) -> None:
        info = self.video_info
        in_bytes = info.width * info.height * 3
        cur_start = self.start_sec

        try:
            while not self._stop_event.is_set():
                with self._cfg_lock:
                    cfg = self._cfg
                    view_mode = self._view_mode
                    self._cfg_dirty = False

                fps = (
                    float(cfg.target_fps)
                    if cfg.target_fps and cfg.target_fps > 0
                    else (info.fps if info.fps > 0 else 24.0)
                )
                frame_period = 1.0 / max(1.0, fps)
                renderer = AsciiRenderer(info.width, info.height, cfg)

                dec_cmd = ["ffmpeg", "-v", "error", "-ss", f"{cur_start:.3f}", "-i", info.path]
                if cfg.target_fps and cfg.target_fps > 0:
                    dec_cmd += ["-vf", f"fps={fps:.4f}"]
                dec_cmd += ["-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"]

                audio_proc: Optional[subprocess.Popen] = None
                if self.play_audio and info.has_audio and shutil.which("ffplay"):
                    audio_proc = subprocess.Popen(
                        [
                            "ffplay",
                            "-nodisp",
                            "-autoexit",
                            "-ss",
                            f"{cur_start:.3f}",
                            "-loglevel",
                            "quiet",
                            info.path,
                        ],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )

                dec_proc = subprocess.Popen(dec_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                t0 = time.monotonic()
                frame_idx = 0

                try:
                    assert dec_proc.stdout is not None
                    while not self._stop_event.is_set():
                        raw = dec_proc.stdout.read(in_bytes)
                        if not raw or len(raw) < in_bytes:
                            break

                        with self._cfg_lock:
                            if self._cfg_dirty:
                                cfg = self._cfg
                                renderer = AsciiRenderer(info.width, info.height, cfg)
                                self._cfg_dirty = False
                            view_mode = self._view_mode

                        target_t = t0 + frame_idx * frame_period
                        now = time.monotonic()
                        if now - target_t <= frame_period * 1.5:
                            if now < target_t:
                                if self._stop_event.wait(target_t - now):
                                    break
                            frame = np.frombuffer(raw, dtype=np.uint8).reshape((info.height, info.width, 3)).copy()
                            ascii_img = renderer.render_frame(frame)
                            disp_img = _compose_view_image(frame, ascii_img, view_mode)
                            cur_sec = cur_start + frame_idx * frame_period
                            with self._pkt_lock:
                                self._latest_packet = (disp_img, frame, ascii_img, cur_sec)
                            self.frameReady.emit()

                        frame_idx += 1
                finally:
                    for p in (dec_proc, audio_proc):
                        if p is not None and p.poll() is None:
                            p.kill()
                            p.wait()

                if self._stop_event.is_set() or not self.loop:
                    break
                cur_start = 0.0

            self.playbackEnded.emit(not self._stop_event.is_set())
        except Exception as exc:
            self.playbackError.emit(str(exc))


class ConversionWorker(QtCore.QThread):
    progress = QtCore.Signal(int, int, float)
    finished_ok = QtCore.Signal(dict)
    failed = QtCore.Signal(str)

    def __init__(self, input_path: str, output_path: str, config: AsciiConfig, mode: str = "video"):
        super().__init__()
        self.input_path = input_path
        self.output_path = output_path
        self.config = config
        self.mode = mode  # "image" | "video" | "txt" | "ansi"
        self.cancel_event = threading.Event()

    def cancel(self) -> None:
        self.cancel_event.set()

    def run(self) -> None:
        try:
            def on_prog(curr: int, total: int, fps_speed: float) -> None:
                self.progress.emit(curr, total, fps_speed)

            if self.mode == "image":
                on_prog(0, 1, 1.0)
                res = convert_image(self.input_path, self.output_path, self.config)
                on_prog(1, 1, 1.0)
            elif self.mode == "image_from_video":
                # Video dosyasından sadece ilk kareyi alıp resim olarak kaydet
                on_prog(0, 1, 1.0)
                tmp_path: Optional[str] = None
                try:
                    frame = extract_preview_frame(self.input_path, 0.0)
                    tmp_fd, tmp_path = tempfile.mkstemp(suffix=".png")
                    os.close(tmp_fd)
                    Image.fromarray(frame, mode="RGB").save(tmp_path)
                    res = convert_image(tmp_path, self.output_path, self.config)
                finally:
                    if tmp_path and os.path.exists(tmp_path):
                        try:
                            os.unlink(tmp_path)
                        except Exception:
                            pass
                on_prog(1, 1, 1.0)
            elif self.mode == "txt":
                res = export_plain_text(
                    self.input_path,
                    self.output_path,
                    self.config,
                    progress_cb=on_prog,
                    cancel_event=self.cancel_event,
                )
            elif self.mode == "ansi":
                res = export_ansi_text(
                    self.input_path,
                    self.output_path,
                    self.config,
                    progress_cb=on_prog,
                    cancel_event=self.cancel_event,
                )
            else:
                res = convert_video(
                    self.input_path,
                    self.output_path,
                    self.config,
                    progress_cb=on_prog,
                    cancel_event=self.cancel_event,
                )
            self.finished_ok.emit(res)
        except Exception as exc:
            self.failed.emit(str(exc))


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self, initial_input: Optional[str] = None, lang: Optional[str] = None) -> None:
        super().__init__()
        self.lang: str = lang if lang in ("tr", "en") else detect_default_language()
        self.theme: str = load_theme()
        self.resize(1340, 860)
        self.setAcceptDrops(True)

        self.video_info: Optional[VideoInfo] = None
        self.current_raw_frame: Optional[np.ndarray] = None
        self.current_ascii_frame: Optional[np.ndarray] = None
        self.current_play_sec: float = 0.0
        self.worker: Optional[ConversionWorker] = None
        self.play_worker: Optional[PlaybackWorker] = None
        self._updating_slider = False
        self._was_playing_before_drag = False
        self._rebuilding_combos = False
        self.bg_color: tuple[int, int, int] = (8, 10, 14)

        self._preview_timer = QtCore.QTimer(self)
        self._preview_timer.setSingleShot(True)
        self._preview_timer.setInterval(120)
        self._preview_timer.timeout.connect(self._render_preview_now)

        self._seek_timer = QtCore.QTimer(self)
        self._seek_timer.setSingleShot(True)
        self._seek_timer.setInterval(180)
        self._seek_timer.timeout.connect(self._extract_and_preview)

        self._build_ui()
        self._apply_language()
        self._apply_theme()
        if initial_input and os.path.isfile(initial_input):
            self.load_video(initial_input)

    def tr_txt(self, key: str, **kwargs: object) -> str:
        text = TRANSLATIONS[self.lang].get(key, key)
        return text.format(**kwargs) if kwargs else text

    # ------------------------------------------------------------------
    # UI Layout
    # ------------------------------------------------------------------

    def _build_ui(self) -> None:
        central = QtWidgets.QWidget()
        self.setCentralWidget(central)
        root_layout = QtWidgets.QHBoxLayout(central)
        root_layout.setContentsMargins(12, 12, 12, 12)
        root_layout.setSpacing(12)

        # Left Panel (Scrollable Controls)
        scroll = QtWidgets.QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFixedWidth(425)
        controls_host = QtWidgets.QWidget()
        controls_layout = QtWidgets.QVBoxLayout(controls_host)
        controls_layout.setContentsMargins(0, 0, 8, 0)
        controls_layout.setSpacing(8)
        scroll.setWidget(controls_host)
        root_layout.addWidget(scroll)

        # --- Group 1: Files ---
        self.grp_files = QtWidgets.QGroupBox()
        lay_files = QtWidgets.QVBoxLayout(self.grp_files)

        self.lbl_input = QtWidgets.QLabel()
        row_in = QtWidgets.QHBoxLayout()
        self.edit_input = QtWidgets.QLineEdit()
        self.edit_input.setReadOnly(True)
        self.btn_browse_in = QtWidgets.QPushButton()
        self.btn_browse_in.clicked.connect(self._browse_input)
        row_in.addWidget(self.edit_input, 1)
        row_in.addWidget(self.btn_browse_in)
        lay_files.addWidget(self.lbl_input)
        lay_files.addLayout(row_in)

        self.lbl_output = QtWidgets.QLabel()
        row_out = QtWidgets.QHBoxLayout()
        self.edit_output = QtWidgets.QLineEdit()
        self.btn_browse_out = QtWidgets.QPushButton()
        self.btn_browse_out.clicked.connect(self._browse_output)
        row_out.addWidget(self.edit_output, 1)
        row_out.addWidget(self.btn_browse_out)
        lay_files.addWidget(self.lbl_output)
        lay_files.addLayout(row_out)

        row_fmt = QtWidgets.QHBoxLayout()
        self.lbl_format = QtWidgets.QLabel()
        self.combo_format = QtWidgets.QComboBox()
        self.combo_format.currentIndexChanged.connect(self._on_format_changed)
        row_fmt.addWidget(self.lbl_format)
        row_fmt.addWidget(self.combo_format, 1)
        lay_files.addLayout(row_fmt)
        controls_layout.addWidget(self.grp_files)

        # --- Group 2: ASCII Style & Color ---
        self.grp_style = QtWidgets.QGroupBox()
        lay_style = QtWidgets.QVBoxLayout(self.grp_style)

        self.lbl_style = QtWidgets.QLabel()
        lay_style.addWidget(self.lbl_style)
        self.combo_style = QtWidgets.QComboBox()
        for key in ASCII_STYLES:
            self.combo_style.addItem(key, key)
        self.combo_style.currentIndexChanged.connect(self._on_style_changed)
        lay_style.addWidget(self.combo_style)

        self.lbl_style_desc = QtWidgets.QLabel("")
        self.lbl_style_desc.setWordWrap(True)
        self.lbl_style_desc.setStyleSheet("color: #8b949e; font-size: 11px;")
        lay_style.addWidget(self.lbl_style_desc)

        # Single-char subpanel
        self.single_char_panel = QtWidgets.QWidget()
        lay_sc = QtWidgets.QVBoxLayout(self.single_char_panel)
        lay_sc.setContentsMargins(0, 4, 0, 4)
        row_sc = QtWidgets.QHBoxLayout()
        self.lbl_single_char = QtWidgets.QLabel()
        self.edit_single_char = QtWidgets.QLineEdit("A")
        self.edit_single_char.setMaxLength(1)
        self.edit_single_char.setFixedWidth(48)
        self.edit_single_char.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.edit_single_char.setStyleSheet("font-family: monospace; font-size: 16px; font-weight: bold;")
        self.edit_single_char.textChanged.connect(self._schedule_preview)
        row_sc.addWidget(self.lbl_single_char)
        row_sc.addWidget(self.edit_single_char)
        row_sc.addStretch()
        lay_sc.addLayout(row_sc)

        row_chips = QtWidgets.QHBoxLayout()
        row_chips.setSpacing(4)
        for ch in ["A", "#", "@", "*", "0", "X", "♥", "█"]:
            btn_ch = QtWidgets.QPushButton(ch)
            btn_ch.setObjectName("chipBtn")
            btn_ch.clicked.connect(lambda _=False, c=ch: self.edit_single_char.setText(c))
            row_chips.addWidget(btn_ch)
        lay_sc.addLayout(row_chips)
        lay_style.addWidget(self.single_char_panel)

        self.lbl_color = QtWidgets.QLabel()
        lay_style.addWidget(self.lbl_color)
        self.combo_color = QtWidgets.QComboBox()
        for key in COLOR_MODES:
            self.combo_color.addItem(key, key)
        self.combo_color.currentIndexChanged.connect(self._schedule_preview)
        lay_style.addWidget(self.combo_color)

        row_bg = QtWidgets.QHBoxLayout()
        self.lbl_bg = QtWidgets.QLabel()
        self.combo_bg = QtWidgets.QComboBox()
        self.combo_bg.addItem("space", (8, 10, 14))
        self.combo_bg.addItem("black", (0, 0, 0))
        self.combo_bg.addItem("navy", (11, 19, 32))
        self.combo_bg.addItem("matrix", (2, 13, 5))
        self.combo_bg.addItem("custom", None)
        self.combo_bg.currentIndexChanged.connect(self._on_bg_changed)
        row_bg.addWidget(self.lbl_bg)
        row_bg.addWidget(self.combo_bg, 1)
        lay_style.addLayout(row_bg)

        controls_layout.addWidget(self.grp_style)

        # --- Group 3: Grid & Filter Tuning ---
        self.grp_tune = QtWidgets.QGroupBox()
        lay_tune = QtWidgets.QVBoxLayout(self.grp_tune)

        self.slider_cols, self.lbl_cols_title, self.lbl_cols = self._add_slider(lay_tune, 40, 240, 120)
        self.slider_font, self.lbl_font_title, self.lbl_font = self._add_slider(lay_tune, 8, 26, 14)
        self.slider_contrast, self.lbl_contrast_title, self.lbl_contrast = self._add_slider(
            lay_tune, 50, 250, 115, scale=100.0
        )
        self.slider_bright, self.lbl_bright_title, self.lbl_bright = self._add_slider(lay_tune, -60, 60, 0)
        self.slider_sat, self.lbl_sat_title, self.lbl_sat = self._add_slider(lay_tune, 0, 250, 115, scale=100.0)
        self.slider_thresh, self.lbl_thresh_title, self.lbl_thresh = self._add_slider(lay_tune, 0, 80, 16)

        self.lbl_font_sel = QtWidgets.QLabel()
        lay_tune.addWidget(self.lbl_font_sel)
        self.combo_font = QtWidgets.QComboBox()
        fonts = discover_monospace_fonts()
        default_font = find_default_font()
        default_idx = 0
        for idx, (fname, fpath) in enumerate(fonts):
            self.combo_font.addItem(fname, fpath)
            if fpath == default_font:
                default_idx = idx
        if fonts:
            self.combo_font.setCurrentIndex(default_idx)
        self.combo_font.currentIndexChanged.connect(self._schedule_preview)
        lay_tune.addWidget(self.combo_font)

        row_checks = QtWidgets.QHBoxLayout()
        self.chk_invert = QtWidgets.QCheckBox()
        self.chk_invert.stateChanged.connect(self._schedule_preview)
        self.chk_scanlines = QtWidgets.QCheckBox()
        self.chk_scanlines.stateChanged.connect(self._schedule_preview)
        row_checks.addWidget(self.chk_invert)
        row_checks.addWidget(self.chk_scanlines)
        lay_tune.addLayout(row_checks)

        controls_layout.addWidget(self.grp_tune)

        # --- Group 4: Video & Audio ---
        self.grp_vid = QtWidgets.QGroupBox()
        lay_vid = QtWidgets.QVBoxLayout(self.grp_vid)

        self.chk_audio = QtWidgets.QCheckBox()
        self.chk_audio.setChecked(True)
        lay_vid.addWidget(self.chk_audio)

        row_fps = QtWidgets.QHBoxLayout()
        self.lbl_fps = QtWidgets.QLabel()
        self.combo_fps = QtWidgets.QComboBox()
        self.combo_fps.addItem("orig", None)
        self.combo_fps.addItem("15", 15.0)
        self.combo_fps.addItem("24", 24.0)
        self.combo_fps.addItem("30", 30.0)
        self.combo_fps.addItem("60", 60.0)
        row_fps.addWidget(self.lbl_fps)
        row_fps.addWidget(self.combo_fps, 1)
        lay_vid.addLayout(row_fps)
        controls_layout.addWidget(self.grp_vid)

        controls_layout.addStretch()

        # Right Panel: Top Bar + Preview + Timeline + Actions
        right_panel = QtWidgets.QVBoxLayout()
        right_panel.setSpacing(10)
        root_layout.addLayout(right_panel, 1)

        top_bar = QtWidgets.QHBoxLayout()
        self.lbl_meta = QtWidgets.QLabel()
        self.lbl_meta.setStyleSheet("color: #8b949e; font-weight: 500;")
        top_bar.addWidget(self.lbl_meta, 1)

        self.lbl_view = QtWidgets.QLabel()
        top_bar.addWidget(self.lbl_view)
        self.combo_view = QtWidgets.QComboBox()
        self.combo_view.addItem("ascii", "ascii")
        self.combo_view.addItem("split", "split")
        self.combo_view.addItem("orig", "orig")
        self.combo_view.addItem("curtain", "curtain")
        self.combo_view.currentIndexChanged.connect(self._on_view_mode_changed)
        top_bar.addWidget(self.combo_view)

        # Language selector: ONLY Turkish and English
        self.lbl_lang = QtWidgets.QLabel()
        top_bar.addWidget(self.lbl_lang)
        self.combo_lang = QtWidgets.QComboBox()
        self.combo_lang.addItem("🇹🇷  Türkçe", "tr")
        self.combo_lang.addItem("🇬🇧  English", "en")
        self.combo_lang.setCurrentIndex(0 if self.lang == "tr" else 1)
        self.combo_lang.currentIndexChanged.connect(self._on_language_changed)
        top_bar.addWidget(self.combo_lang)

        # Theme selector
        self.lbl_theme = QtWidgets.QLabel()
        top_bar.addWidget(self.lbl_theme)
        self.combo_theme = QtWidgets.QComboBox()
        self.combo_theme.addItem(self.tr_txt("theme_dark"), "dark")
        self.combo_theme.addItem(self.tr_txt("theme_light"), "light")
        self.combo_theme.addItem(self.tr_txt("theme_nord"), "nord")
        self.combo_theme.addItem(self.tr_txt("theme_classic"), "classic")
        self.combo_theme.addItem(self.tr_txt("theme_classic_gtk"), "classic_gtk")
        self.combo_theme.setCurrentIndex(
            ["dark", "light", "nord", "classic", "classic_dark", "classic_gtk"].index(self.theme)
        )
        self.combo_theme.currentIndexChanged.connect(self._on_theme_changed)
        top_bar.addWidget(self.combo_theme)

        right_panel.addLayout(top_bar)

        # Preview Canvas
        self.preview_label = PreviewLabel()
        self.preview_label.fileDropped.connect(self.load_video)
        right_panel.addWidget(self.preview_label, 1)

        # Timeline Scrubber + Live Player Controls
        timeline_row = QtWidgets.QHBoxLayout()
        self.btn_play_pause = QtWidgets.QPushButton()
        self.btn_play_pause.setEnabled(False)
        self.btn_play_pause.setMinimumWidth(105)
        self.btn_play_pause.clicked.connect(self._toggle_play_pause)

        self.btn_stop_play = QtWidgets.QPushButton("⏹")
        self.btn_stop_play.setEnabled(False)
        self.btn_stop_play.setFixedWidth(38)
        self.btn_stop_play.clicked.connect(self._stop_playback_and_rewind)

        self.chk_loop = QtWidgets.QCheckBox()
        self.chk_loop.setChecked(True)
        self.chk_loop.stateChanged.connect(self._sync_live_playback_settings)

        self.lbl_time = QtWidgets.QLabel("00:00.0 / 00:00.0")
        self.lbl_time.setStyleSheet("font-family: monospace; color: #79c0ff;")
        self.slider_seek = QtWidgets.QSlider(QtCore.Qt.Orientation.Horizontal)
        self.slider_seek.setRange(0, 1000)
        self.slider_seek.setEnabled(False)
        self.slider_seek.sliderPressed.connect(self._on_seek_pressed)
        self.slider_seek.sliderReleased.connect(self._on_seek_released)
        self.slider_seek.valueChanged.connect(self._on_seek_moved)

        timeline_row.addWidget(self.btn_play_pause)
        timeline_row.addWidget(self.btn_stop_play)
        timeline_row.addWidget(self.slider_seek, 1)
        timeline_row.addWidget(self.lbl_time)
        timeline_row.addWidget(self.chk_loop)
        right_panel.addLayout(timeline_row)

        self._space_shortcut = QtGui.QShortcut(QtGui.QKeySequence("Space"), self)
        self._space_shortcut.activated.connect(self._on_space_pressed)

        # Progress & Action Row
        self.progress_bar = QtWidgets.QProgressBar()
        self.progress_bar.setValue(0)
        right_panel.addWidget(self.progress_bar)

        # Curtain / sürgü slider (only meaningful for curtain view)
        curtain_row = QtWidgets.QHBoxLayout()
        self.lbl_curtain = QtWidgets.QLabel()
        self.lbl_curtain.setStyleSheet("color: #8b949e; font-size: 11px;")
        self.slider_curtain = QtWidgets.QSlider(QtCore.Qt.Orientation.Horizontal)
        self.slider_curtain.setRange(0, 1000)
        self.slider_curtain.setValue(500)
        self.slider_curtain.setEnabled(False)
        self.slider_curtain.valueChanged.connect(self._on_curtain_changed)
        curtain_row.addWidget(self.lbl_curtain)
        curtain_row.addWidget(self.slider_curtain, 1)
        right_panel.addLayout(curtain_row)

        action_row = QtWidgets.QHBoxLayout()
        self.btn_copy_txt = QtWidgets.QPushButton()
        self.btn_copy_txt.setEnabled(False)
        self.btn_copy_txt.clicked.connect(self._copy_ascii_text)

        self.btn_save_png = QtWidgets.QPushButton()
        self.btn_save_png.setEnabled(False)
        self.btn_save_png.clicked.connect(self._save_preview_png)

        self.btn_play_term = QtWidgets.QPushButton()
        self.btn_play_term.setEnabled(False)
        self.btn_play_term.clicked.connect(self._play_in_terminal)

        self.btn_open_out = QtWidgets.QPushButton()
        self.btn_open_out.setEnabled(False)
        self.btn_open_out.clicked.connect(self._open_output)

        self.btn_cancel = QtWidgets.QPushButton()
        self.btn_cancel.setObjectName("dangerBtn")
        self.btn_cancel.setVisible(False)
        self.btn_cancel.clicked.connect(self._cancel_conversion)

        self.btn_convert = QtWidgets.QPushButton()
        self.btn_convert.setObjectName("primaryBtn")
        self.btn_convert.setEnabled(False)
        self.btn_convert.clicked.connect(self._start_conversion)

        action_row.addWidget(self.btn_copy_txt)
        action_row.addWidget(self.btn_save_png)
        action_row.addWidget(self.btn_play_term)
        action_row.addWidget(self.btn_open_out)
        action_row.addStretch()
        action_row.addWidget(self.btn_cancel)
        action_row.addWidget(self.btn_convert)
        right_panel.addLayout(action_row)

    def _add_slider(
        self,
        parent_layout: QtWidgets.QVBoxLayout,
        min_v: int,
        max_v: int,
        default_v: int,
        scale: float = 1.0,
    ) -> tuple[QtWidgets.QSlider, QtWidgets.QLabel, QtWidgets.QLabel]:
        row = QtWidgets.QHBoxLayout()
        lbl_title = QtWidgets.QLabel()
        lbl_val = QtWidgets.QLabel()
        lbl_val.setStyleSheet("font-family: monospace; color: #79c0ff;")
        row.addWidget(lbl_title)
        row.addStretch()
        row.addWidget(lbl_val)
        parent_layout.addLayout(row)

        slider = QtWidgets.QSlider(QtCore.Qt.Orientation.Horizontal)
        slider.setRange(min_v, max_v)
        slider.setValue(default_v)
        slider.setProperty("val_scale", scale)
        slider.setProperty("val_suffix", "")

        def update_lbl(val: int) -> None:
            sc = float(slider.property("val_scale") or 1.0)
            suf = str(slider.property("val_suffix") or "")
            if sc != 1.0:
                lbl_val.setText(f"{val / sc:.2f}{suf}")
            else:
                lbl_val.setText(f"{val}{suf}")

        update_lbl(default_v)
        slider.valueChanged.connect(update_lbl)
        slider.valueChanged.connect(self._schedule_preview)
        parent_layout.addWidget(slider)
        return slider, lbl_title, lbl_val

    # ------------------------------------------------------------------
    # Localization (TR / EN only)
    # ------------------------------------------------------------------

    def _on_language_changed(self) -> None:
        new_lang = self.combo_lang.currentData()
        if new_lang in ("tr", "en") and new_lang != self.lang:
            self.lang = new_lang
            save_language(new_lang)
            self._apply_language()

    def _apply_theme(self) -> None:
        """Apply the currently selected theme stylesheet to the application."""
        app = QtWidgets.QApplication.instance()
        if app is None:
            return
        stylesheet = THEMES.get(self.theme, DARK_STYLESHEET)
        app.setStyleSheet(stylesheet)

        # Update preview label colors to match theme
        colors = THEME_PREVIEW_COLORS.get(self.theme, THEME_PREVIEW_COLORS["dark"])
        self.preview_label.set_theme_colors(colors["bg"], colors["border"], colors["text"])

    def _on_theme_changed(self) -> None:
        new_theme = self.combo_theme.currentData()
        if new_theme in ("dark", "light", "nord", "classic", "classic_dark", "classic_gtk") and new_theme != self.theme:
            self.theme = new_theme
            save_theme(new_theme)
            self._apply_theme()

    def _populate_formats_combo(self, keep_fmt: Optional[str] = None) -> None:
        self._rebuilding_combos = True
        self.combo_format.blockSignals(True)
        is_img = bool(self.video_info and self.video_info.is_image)
        cur_fmt = keep_fmt or self.combo_format.currentData()
        self.combo_format.clear()

        if is_img:
            items = [
                (self.tr_txt("fmt_png"), "png"),
                (self.tr_txt("fmt_jpg"), "jpg"),
                (self.tr_txt("fmt_webp"), "webp"),
                (self.tr_txt("fmt_txt"), "txt"),
                (self.tr_txt("fmt_ans"), "ans"),
            ]
            default_fmt = "png"
        else:
            items = [
                (self.tr_txt("fmt_mp4"), "mp4"),
                (self.tr_txt("fmt_gif"), "gif"),
                (self.tr_txt("fmt_webm"), "webm"),
                (self.tr_txt("fmt_png"), "png"),
                (self.tr_txt("fmt_jpg"), "jpg"),
                (self.tr_txt("fmt_webp"), "webp"),
                (self.tr_txt("fmt_txt"), "txt"),
                (self.tr_txt("fmt_ans"), "ans"),
            ]
            default_fmt = "mp4"

        for text, data in items:
            self.combo_format.addItem(text, data)

        idx = self.combo_format.findData(cur_fmt)
        if idx < 0:
            idx = self.combo_format.findData(default_fmt)
        self.combo_format.setCurrentIndex(max(0, idx))
        self.combo_format.blockSignals(False)
        self._rebuilding_combos = False

    def _apply_language(self) -> None:
        self._rebuilding_combos = True
        self.setWindowTitle(self.tr_txt("app_title"))

        self.grp_files.setTitle(self.tr_txt("grp_files"))
        self.lbl_input.setText(self.tr_txt("lbl_input"))
        self.edit_input.setPlaceholderText(self.tr_txt("ph_input"))
        self.btn_browse_in.setText(self.tr_txt("btn_browse"))
        self.lbl_output.setText(self.tr_txt("lbl_output"))
        self.edit_output.setPlaceholderText(self.tr_txt("ph_output"))
        self.btn_browse_out.setText(self.tr_txt("btn_save_as"))
        self.lbl_format.setText(self.tr_txt("lbl_format"))
        self._populate_formats_combo()

        self.grp_style.setTitle(self.tr_txt("grp_style"))
        self.lbl_style.setText(self.tr_txt("lbl_style"))
        self.lbl_single_char.setText(self.tr_txt("lbl_single_char"))
        self.lbl_color.setText(self.tr_txt("lbl_color"))
        self.lbl_bg.setText(self.tr_txt("lbl_bg"))

        # Update styles combo text while preserving index
        style_texts = STYLE_TEXTS[self.lang]
        for i in range(self.combo_style.count()):
            key = self.combo_style.itemData(i)
            if key in style_texts:
                self.combo_style.setItemText(i, style_texts[key][0])

        color_texts = COLOR_TEXTS[self.lang]
        for i in range(self.combo_color.count()):
            key = self.combo_color.itemData(i)
            if key in color_texts:
                self.combo_color.setItemText(i, color_texts[key])

        bg_keys = ["bg_space", "bg_black", "bg_navy", "bg_matrix", "bg_custom"]
        for i, bk in enumerate(bg_keys):
            if i < self.combo_bg.count():
                self.combo_bg.setItemText(i, self.tr_txt(bk))

        self.grp_tune.setTitle(self.tr_txt("grp_tune"))
        self.lbl_cols_title.setText(self.tr_txt("sld_cols"))
        self.slider_cols.setProperty("val_suffix", self.tr_txt("sld_cols_suf"))
        self.lbl_cols.setText(f"{self.slider_cols.value()}{self.tr_txt('sld_cols_suf')}")
        self.lbl_font_title.setText(self.tr_txt("sld_font"))
        self.slider_font.setProperty("val_suffix", self.tr_txt("sld_font_suf"))
        self.lbl_font.setText(f"{self.slider_font.value()}{self.tr_txt('sld_font_suf')}")
        self.lbl_contrast_title.setText(self.tr_txt("sld_contrast"))
        self.lbl_bright_title.setText(self.tr_txt("sld_bright"))
        self.lbl_sat_title.setText(self.tr_txt("sld_sat"))
        self.lbl_thresh_title.setText(self.tr_txt("sld_thresh"))
        self.lbl_font_sel.setText(self.tr_txt("lbl_font"))
        self.chk_invert.setText(self.tr_txt("chk_invert"))
        self.chk_scanlines.setText(self.tr_txt("chk_scanlines"))

        self.grp_vid.setTitle(self.tr_txt("grp_vid"))
        self.chk_audio.setText(self.tr_txt("chk_audio"))
        self.lbl_fps.setText(self.tr_txt("lbl_fps"))
        fps_keys = ["fps_orig", "fps_15", "fps_24", "fps_30", "fps_60"]
        for i, fk in enumerate(fps_keys):
            if i < self.combo_fps.count():
                self.combo_fps.setItemText(i, self.tr_txt(fk))

        self.lbl_view.setText(self.tr_txt("lbl_view"))
        self.lbl_curtain.setText(self.tr_txt("lbl_curtain"))
        self.lbl_lang.setText(self.tr_txt("lbl_lang"))
        self.lbl_theme.setText(self.tr_txt("lbl_theme"))
        for i, tk in enumerate(["theme_dark", "theme_light", "theme_nord", "theme_classic", "theme_classic_dark", "theme_classic_gtk"]):
            if i < self.combo_theme.count():
                self.combo_theme.setItemText(i, self.tr_txt(tk))
        for i, vk in enumerate(["view_ascii", "view_split", "view_orig", "view_curtain"]):
            self.combo_view.setItemText(i, self.tr_txt(vk))

        self.btn_play_pause.setText(
            self.tr_txt("btn_pause") if self._is_playing() else self.tr_txt("btn_play")
        )
        self.btn_stop_play.setToolTip(self.tr_txt("tip_stop"))
        self.chk_loop.setText(self.tr_txt("chk_loop"))

        self.btn_copy_txt.setText(self.tr_txt("btn_copy_txt"))
        self.btn_save_png.setText(self.tr_txt("btn_save_png"))
        self.btn_play_term.setText(self.tr_txt("btn_play_term"))
        self.btn_open_out.setText(self.tr_txt("btn_open_out"))
        self.btn_cancel.setText(self.tr_txt("btn_cancel"))
        self._update_convert_button_text()

        if self.video_info is None:
            self.lbl_meta.setText(self.tr_txt("no_media"))
            self.preview_label.set_empty_hint(self.tr_txt("drop_hint"))
            self.progress_bar.setFormat(self.tr_txt("status_ready"))
        else:
            if self.video_info.is_image:
                self.lbl_time.setText(self.tr_txt("photo_badge"))
            self._render_preview_now()

        self._update_style_desc()
        self._rebuilding_combos = False

    def _update_style_desc(self) -> None:
        style = self.combo_style.currentData() or "classic"
        desc = STYLE_TEXTS[self.lang].get(style, ("", ""))[1]
        self.lbl_style_desc.setText(desc)
        self.single_char_panel.setVisible(style == "single")

    def _update_convert_button_text(self) -> None:
        fmt = self.combo_format.currentData() or "mp4"
        if fmt == "txt":
            self.btn_convert.setText(self.tr_txt("btn_convert_txt"))
        elif self.video_info and self.video_info.is_image:
            self.btn_convert.setText(self.tr_txt("btn_convert_photo"))
        else:
            self.btn_convert.setText(self.tr_txt("btn_convert_video"))

    # ------------------------------------------------------------------
    # Drag & Drop on MainWindow
    # ------------------------------------------------------------------

    def dragEnterEvent(self, event: QtGui.QDragEnterEvent) -> None:
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event: QtGui.QDropEvent) -> None:
        urls = event.mimeData().urls()
        if urls:
            path = urls[0].toLocalFile()
            if path:
                self.load_video(path)

    # ------------------------------------------------------------------
    # Handlers & Config Builder
    # ------------------------------------------------------------------

    def _build_config(self) -> AsciiConfig:
        style = self.combo_style.currentData() or "classic"
        fmt = self.combo_format.currentData() or "mp4"
        return AsciiConfig(
            style=style,
            color_mode=self.combo_color.currentData() or "video",
            single_char=(self.edit_single_char.text() or "A")[0],
            cols=self.slider_cols.value(),
            font_size=self.slider_font.value(),
            font_path=self.combo_font.currentData(),
            contrast=self.slider_contrast.value() / 100.0,
            brightness=float(self.slider_bright.value()),
            saturation=self.slider_sat.value() / 100.0,
            invert=self.chk_invert.isChecked(),
            dark_threshold=self.slider_thresh.value(),
            bg_color=self.bg_color,
            scanlines=self.chk_scanlines.isChecked(),
            preserve_audio=self.chk_audio.isChecked(),
            target_fps=self.combo_fps.currentData(),
            output_format=fmt,
        )

    def _browse_input(self) -> None:
        path, _ = QtWidgets.QFileDialog.getOpenFileName(
            self,
            self.tr_txt("dlg_open_title"),
            os.path.expanduser("~"),
            self.tr_txt("dlg_open_filter"),
        )
        if path:
            self.load_video(path)

    def _browse_output(self) -> None:
        fmt = self.combo_format.currentData() or "mp4"
        default_dir = self.edit_output.text() or os.path.expanduser("~")
        path, _ = QtWidgets.QFileDialog.getSaveFileName(
            self,
            self.tr_txt("dlg_save_title"),
            default_dir,
            f"*.{fmt};;{self.tr_txt('dlg_all_files')}",
        )
        if path:
            self.edit_output.setText(path)

    def _suggest_output_path(self, input_path: str) -> str:
        base, _ = os.path.splitext(input_path)
        style = self.combo_style.currentData() or "ascii"
        fmt = self.combo_format.currentData() or ("png" if (self.video_info and self.video_info.is_image) else "mp4")
        return f"{base}_ascii_{style}.{fmt}"

    def _on_format_changed(self) -> None:
        if self._rebuilding_combos:
            return
        cur = self.edit_output.text().strip()
        fmt = self.combo_format.currentData() or "mp4"
        if cur:
            base, _ = os.path.splitext(cur)
            self.edit_output.setText(f"{base}.{fmt}")
        elif self.video_info:
            self.edit_output.setText(self._suggest_output_path(self.video_info.path))
        self._update_convert_button_text()

    def _on_style_changed(self) -> None:
        if self._rebuilding_combos:
            return
        self._update_style_desc()
        if self.video_info and self.edit_output.text().strip():
            self.edit_output.setText(self._suggest_output_path(self.video_info.path))
        self._schedule_preview()

    def _on_bg_changed(self) -> None:
        if self._rebuilding_combos:
            return
        val = self.combo_bg.currentData()
        if val is None:
            color = QtWidgets.QColorDialog.getColor(
                QtGui.QColor(*self.bg_color), self, self.tr_txt("dlg_bg_color")
            )
            if color.isValid():
                self.bg_color = (color.red(), color.green(), color.blue())
        else:
            self.bg_color = tuple(val)
        self._schedule_preview()

    def load_video(self, path: str) -> None:
        self._stop_playback()
        try:
            info = probe_video(path)
        except Exception as exc:
            QtWidgets.QMessageBox.critical(self, self.tr_txt("err_load_title"), str(exc))
            return

        self.video_info = info
        self.current_play_sec = 0.0
        self.edit_input.setText(path)
        self._populate_formats_combo(keep_fmt="png" if info.is_image else "mp4")
        self.edit_output.setText(self._suggest_output_path(path))

        is_vid = not info.is_image
        self.slider_seek.setEnabled(is_vid)
        self._updating_slider = True
        self.slider_seek.setValue(0)
        self._updating_slider = False
        self.btn_play_pause.setEnabled(is_vid)
        self.btn_stop_play.setEnabled(is_vid)
        self.chk_loop.setEnabled(is_vid)
        self.grp_vid.setEnabled(is_vid)
        self.btn_play_term.setEnabled(is_vid)
        self.btn_play_pause.setText(self.tr_txt("btn_play"))

        self.btn_convert.setEnabled(True)
        self.btn_save_png.setEnabled(True)
        self.btn_copy_txt.setEnabled(True)
        self.btn_open_out.setEnabled(False)
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat(self.tr_txt("status_ready"))
        self._update_convert_button_text()

        if info.is_image:
            self.lbl_time.setText(self.tr_txt("photo_badge"))
        else:
            self._update_time_label(0.0)
        self._extract_and_preview()

    def _format_ts(self, sec: float) -> str:
        m = int(sec // 60)
        s = sec % 60.0
        return f"{m:02d}:{s:04.1f}"

    def _update_time_label(self, sec: float) -> None:
        if self.video_info and self.video_info.is_image:
            self.lbl_time.setText(self.tr_txt("photo_badge"))
            return
        dur = self.video_info.duration if self.video_info else 0.0
        self.lbl_time.setText(f"{self._format_ts(sec)} / {self._format_ts(dur)}")

    def _on_space_pressed(self) -> None:
        focus = QtWidgets.QApplication.focusWidget()
        if isinstance(focus, QtWidgets.QLineEdit):
            return
        if self.video_info is not None and not self.video_info.is_image:
            self._toggle_play_pause()

    def _on_view_mode_changed(self) -> None:
        if self._rebuilding_combos:
            return
        view_mode = self.combo_view.currentData() or "ascii"
        self.slider_curtain.setEnabled(view_mode == "curtain")
        self._sync_live_playback_settings()
        if not self._is_playing():
            self._render_preview_now()

    def _on_curtain_changed(self) -> None:
        if self._is_playing():
            return
        if self.current_raw_frame is None or self.video_info is None:
            return
        curtain_pos = self.slider_curtain.value() / 1000.0
        cfg = self._build_config()
        renderer = AsciiRenderer(self.video_info.width, self.video_info.height, cfg)
        ascii_img = renderer.render_frame(self.current_raw_frame)
        self.current_ascii_frame = ascii_img
        view_mode = self.combo_view.currentData() or "ascii"
        disp_img = _compose_view_image(self.current_raw_frame, ascii_img, view_mode, curtain_pos)
        self.preview_label.set_image(disp_img)

    def _sync_live_playback_settings(self) -> None:
        if self.play_worker is not None and self.play_worker.isRunning():
            self.play_worker.update_live_settings(
                self._build_config(),
                self.combo_view.currentData() or "ascii",
                self.chk_loop.isChecked(),
            )

    def _is_playing(self) -> bool:
        return self.play_worker is not None and self.play_worker.isRunning()

    def _toggle_play_pause(self) -> None:
        if not self.video_info or self.video_info.is_image:
            return
        if self._is_playing():
            self._stop_playback()
        else:
            self._start_playback()

    def _start_playback(self) -> None:
        if not self.video_info or self.video_info.is_image:
            return
        self._stop_playback()
        dur = max(0.0, self.video_info.duration)
        start_sec = self.current_play_sec
        if dur > 0 and start_sec >= dur - 0.15:
            start_sec = 0.0
            self.current_play_sec = 0.0

        cfg = self._build_config()
        view_mode = self.combo_view.currentData() or "ascii"
        self.play_worker = PlaybackWorker(
            self.video_info,
            cfg,
            view_mode=view_mode,
            start_sec=start_sec,
            loop=self.chk_loop.isChecked(),
            play_audio=self.chk_audio.isChecked(),
        )
        self.play_worker.frameReady.connect(self._on_playback_frame)
        self.play_worker.playbackEnded.connect(self._on_playback_ended)
        self.play_worker.playbackError.connect(self._on_playback_error)
        self.play_worker.start()
        self.btn_play_pause.setText(self.tr_txt("btn_pause"))

    def _stop_playback(self) -> None:
        if self.play_worker is not None:
            if self.play_worker.isRunning():
                self.play_worker.stop()
                self.play_worker.wait(2000)
            self.play_worker = None
        self.btn_play_pause.setText(self.tr_txt("btn_play"))

    def _stop_playback_and_rewind(self) -> None:
        self._stop_playback()
        if not self.video_info or self.video_info.is_image:
            return
        self.current_play_sec = 0.0
        self._updating_slider = True
        self.slider_seek.setValue(0)
        self._updating_slider = False
        self._update_time_label(0.0)
        self._extract_and_preview()

    def _on_playback_frame(self) -> None:
        if self.play_worker is None:
            return
        pkt = self.play_worker.take_latest_packet()
        if pkt is None:
            return
        disp_img, raw_frame, ascii_img, cur_sec = pkt
        self.current_raw_frame = raw_frame
        self.current_ascii_frame = ascii_img
        self.current_play_sec = cur_sec
        self.preview_label.set_image(disp_img)

        if self.video_info and self.video_info.duration > 0:
            ratio = min(1.0, max(0.0, cur_sec / self.video_info.duration))
            self._updating_slider = True
            self.slider_seek.setValue(int(round(ratio * 1000)))
            self._updating_slider = False
        self._update_time_label(cur_sec)

    def _on_playback_ended(self, natural: bool) -> None:
        self.btn_play_pause.setText(self.tr_txt("btn_play"))
        if natural and self.video_info:
            self.current_play_sec = 0.0

    def _on_playback_error(self, msg: str) -> None:
        self._stop_playback()
        self.lbl_meta.setText(self.tr_txt("err_play", err=msg))

    def _on_seek_pressed(self) -> None:
        self._was_playing_before_drag = self._is_playing()
        if self._was_playing_before_drag:
            self._stop_playback()

    def _on_seek_released(self) -> None:
        if not self.video_info or self.video_info.is_image:
            return
        sec = (self.slider_seek.value() / 1000.0) * max(0.0, self.video_info.duration)
        self.current_play_sec = sec
        self._update_time_label(sec)
        if self._was_playing_before_drag:
            self._was_playing_before_drag = False
            self._start_playback()
        else:
            self._extract_and_preview()

    def _on_seek_moved(self) -> None:
        if self._updating_slider or not self.video_info or self.video_info.is_image:
            return
        sec = (self.slider_seek.value() / 1000.0) * max(0.0, self.video_info.duration)
        self.current_play_sec = sec
        self._update_time_label(sec)
        if not self._is_playing():
            self._seek_timer.start()

    def _extract_and_preview(self) -> None:
        if not self.video_info:
            return
        sec = 0.0 if self.video_info.is_image else (self.slider_seek.value() / 1000.0) * max(0.0, self.video_info.duration)
        self.current_play_sec = sec
        try:
            self.current_raw_frame = extract_preview_frame(self.video_info.path, sec)
            self._render_preview_now()
        except Exception as exc:
            self.lbl_meta.setText(self.tr_txt("err_preview", err=exc))

    def _schedule_preview(self) -> None:
        self._sync_live_playback_settings()
        if self._is_playing():
            return
        if self.current_raw_frame is not None:
            self._preview_timer.start()

    def _render_preview_now(self) -> None:
        if self.current_raw_frame is None or self.video_info is None:
            return
        cfg = self._build_config()
        renderer = AsciiRenderer(self.video_info.width, self.video_info.height, cfg)
        ascii_img = renderer.render_frame(self.current_raw_frame)
        self.current_ascii_frame = ascii_img

        if self.video_info.is_image:
            self.lbl_meta.setText(
                self.tr_txt(
                    "meta_photo",
                    w=self.video_info.width,
                    h=self.video_info.height,
                    codec=self.video_info.codec.upper(),
                    ow=renderer.out_w,
                    oh=renderer.out_h,
                    cols=renderer.cols,
                    rows=renderer.rows,
                )
            )
        else:
            audio_txt = self.tr_txt("audio_yes") if (self.video_info.has_audio and cfg.preserve_audio) else self.tr_txt("audio_no")
            self.lbl_meta.setText(
                self.tr_txt(
                    "meta_video",
                    w=self.video_info.width,
                    h=self.video_info.height,
                    fps=self.video_info.fps,
                    dur=self._format_ts(self.video_info.duration),
                    audio=audio_txt,
                    ow=renderer.out_w,
                    oh=renderer.out_h,
                    cols=renderer.cols,
                    rows=renderer.rows,
                )
            )

        view_mode = self.combo_view.currentData() or "ascii"
        disp_img = _compose_view_image(self.current_raw_frame, ascii_img, view_mode)
        self.preview_label.set_image(disp_img)

    # ------------------------------------------------------------------
    # Conversion & Export
    # ------------------------------------------------------------------

    def _start_conversion(self) -> None:
        if not self.video_info:
            return
        self._stop_playback()
        out_path = self.edit_output.text().strip()
        if not out_path:
            out_path = self._suggest_output_path(self.video_info.path)
            self.edit_output.setText(out_path)

        fmt = self.combo_format.currentData() or ("png" if self.video_info.is_image else "mp4")
        cfg = self._build_config()

        if fmt == "txt":
            mode = "txt"
        elif fmt == "ans":
            mode = "ansi"
        elif fmt in ("png", "jpg", "jpeg", "webp") and self.video_info is not None and not self.video_info.is_image:
            # Video girişinden resim çıkışı: sadece ilk kare
            mode = "image_from_video"
        elif self.video_info.is_image or fmt in ("png", "jpg", "jpeg", "webp"):
            mode = "image"
        else:
            mode = "video"

        self.btn_convert.setEnabled(False)
        self.btn_open_out.setEnabled(False)
        self.btn_cancel.setVisible(not self.video_info.is_image)
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat(self.tr_txt("status_starting"))

        self.worker = ConversionWorker(self.video_info.path, out_path, cfg, mode=mode)
        self.worker.progress.connect(self._on_progress)
        self.worker.finished_ok.connect(self._on_finished)
        self.worker.failed.connect(self._on_failed)
        self.worker.start()

    def _cancel_conversion(self) -> None:
        if self.worker is not None:
            self.worker.cancel()
            self.progress_bar.setFormat(self.tr_txt("status_cancelling"))

    def _on_progress(self, curr: int, total: int, fps_speed: float) -> None:
        pct = min(100, int((curr / max(1, total)) * 100))
        rem = max(0, total - curr)
        eta_sec = rem / max(0.01, fps_speed)
        self.progress_bar.setValue(pct)
        self.progress_bar.setFormat(
            self.tr_txt("prog_fmt", pct=pct, curr=curr, total=total, fps=fps_speed, eta=eta_sec)
        )

    def _on_finished(self, res: dict) -> None:
        self.btn_convert.setEnabled(True)
        self.btn_cancel.setVisible(False)
        self.btn_open_out.setEnabled(True)
        self.progress_bar.setValue(100)
        self.progress_bar.setFormat(
            self.tr_txt("done_bar", frames=res.get("frames", 0), elapsed=res.get("elapsed", 0))
        )
        QtWidgets.QMessageBox.information(
            self,
            self.tr_txt("done_title"),
            self.tr_txt(
                "done_body",
                path=res.get("output_path"),
                grid=res.get("grid"),
                elapsed=res.get("elapsed", 0),
            ),
        )

    def _on_failed(self, msg: str) -> None:
        self.btn_convert.setEnabled(True)
        self.btn_cancel.setVisible(False)
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat(self.tr_txt("status_stopped"))
        QtWidgets.QMessageBox.warning(self, self.tr_txt("err_convert_title"), msg)

    def _copy_ascii_text(self) -> None:
        if self.current_raw_frame is None or self.video_info is None:
            return
        cfg = self._build_config()
        renderer = AsciiRenderer(self.video_info.width, self.video_info.height, cfg)
        txt = renderer.render_plain_text(self.current_raw_frame)
        QtWidgets.QApplication.clipboard().setText(txt)
        QtWidgets.QMessageBox.information(
            self,
            self.tr_txt("copied_title"),
            self.tr_txt("copied_body", cols=renderer.cols, rows=renderer.rows),
        )

    def _save_preview_png(self) -> None:
        if self.current_ascii_frame is None:
            return
        base = os.path.splitext(self.video_info.path)[0] if self.video_info else os.path.expanduser("~/ascii_frame")
        path, _ = QtWidgets.QFileDialog.getSaveFileName(
            self, self.tr_txt("saved_png_title"), f"{base}_ascii_preview.png", "PNG (*.png)"
        )
        if path:
            Image.fromarray(self.current_ascii_frame, mode="RGB").save(path)
            QtWidgets.QMessageBox.information(
                self, self.tr_txt("saved_title"), self.tr_txt("saved_png_body", path=path)
            )

    def _open_output(self) -> None:
        path = self.edit_output.text().strip()
        if path and os.path.exists(path) and shutil.which("xdg-open"):
            subprocess.Popen(["xdg-open", path])

    def _play_in_terminal(self) -> None:
        if not self.video_info or self.video_info.is_image:
            return
        cfg = self._build_config()
        if getattr(sys, "frozen", False):
            cmd_prefix = [sys.executable]
        else:
            cli_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cli.py")
            cmd_prefix = [sys.executable, cli_path]

        cmd_args = cmd_prefix + [
            self.video_info.path,
            "--play",
            "--style",
            cfg.style,
            "--color",
            cfg.color_mode,
            "--char",
            cfg.single_char,
            "--cols",
            str(min(cfg.cols, 140)),
            "--contrast",
            f"{cfg.contrast:.2f}",
            "--brightness",
            f"{cfg.brightness:.0f}",
        ]
        if cfg.invert:
            cmd_args.append("--invert")

        terms = [
            ("kitty", ["kitty", "-e"]),
            ("alacritty", ["alacritty", "-e"]),
            ("wezterm", ["wezterm", "start", "--"]),
            ("gnome-terminal", ["gnome-terminal", "--"]),
            ("konsole", ["konsole", "-e"]),
            ("xfce4-terminal", ["xfce4-terminal", "-e"]),
            ("xterm", ["xterm", "-e"]),
        ]
        for exe, prefix in terms:
            if shutil.which(exe):
                if exe == "xfce4-terminal":
                    import shlex
                    subprocess.Popen([exe, "-e", shlex.join(cmd_args)])
                else:
                    subprocess.Popen(prefix + cmd_args)
                return

        import shlex
        QtWidgets.QMessageBox.information(
            self,
            self.tr_txt("term_cmd_title"),
            self.tr_txt("term_cmd_body", cmd=shlex.join(cmd_args)),
        )

    def closeEvent(self, event: QtGui.QCloseEvent) -> None:
        self._stop_playback()
        if self.worker is not None and self.worker.isRunning():
            self.worker.cancel()
            self.worker.wait(2000)
        super().closeEvent(event)


def launch_gui(initial_input: Optional[str] = None, lang: Optional[str] = None) -> int:
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(DARK_STYLESHEET)
    win = MainWindow(initial_input=initial_input, lang=lang)
    win.show()
    return app.exec()


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else None
    sys.exit(launch_gui(arg))
