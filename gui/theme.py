"""Unified dark laboratory theme & QtCharts helpers for PH 3039 Spectrometer Studio."""

from __future__ import annotations

from PySide6.QtCharts import QChart, QChartView, QValueAxis
from PySide6.QtCore import Qt
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen

BG_WINDOW = "#0f1318"
BG_PANEL = "#151b23"
BG_CARD = "#1b232e"
BG_INPUT = "#10151c"
BORDER_SUBTLE = "#2a3545"
BORDER_ACCENT = "#e07a3f"

TEXT_PRIMARY = "#edf2f7"
TEXT_MUTED = "#8b9ab0"

ACCENT_ORANGE = "#e07a3f"
ACCENT_CYAN = "#38bdf8"
ACCENT_GREEN = "#22c55e"
ACCENT_AMBER = "#f59e0b"
ACCENT_RED = "#ef4444"
ACCENT_PURPLE = "#a78bfa"

APP_STYLESHEET = f"""
QMainWindow, QWidget {{
    background-color: {BG_WINDOW};
    color: {TEXT_PRIMARY};
    font-family: "Inter", "Cantarell", "Noto Sans", sans-serif;
    font-size: 13px;
}}

QFrame#OuterPanel, QFrame#SidebarPanel, QFrame#ContentPanel {{
    background-color: {BG_PANEL};
    border: 1px solid {BORDER_SUBTLE};
    border-radius: 12px;
}}

QFrame#Card {{
    background-color: {BG_CARD};
    border: 1px solid {BORDER_SUBTLE};
    border-radius: 9px;
}}

QFrame#StatCard {{
    background-color: {BG_CARD};
    border: 1px solid {BORDER_SUBTLE};
    border-radius: 9px;
}}

QLabel#SectionTitle {{
    color: {ACCENT_ORANGE};
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.6px;
    background: transparent;
}}

QLabel#BigValue {{
    color: {TEXT_PRIMARY};
    font-family: "JetBrains Mono", "Fira Code", "DejaVu Sans Mono", monospace;
    font-size: 18px;
    font-weight: 700;
    background: transparent;
}}

QLabel#StatValue {{
    color: {ACCENT_CYAN};
    font-family: "JetBrains Mono", "Fira Code", "DejaVu Sans Mono", monospace;
    font-size: 16px;
    font-weight: 700;
    background: transparent;
}}

QLabel#Muted {{
    color: {TEXT_MUTED};
    font-size: 11px;
    background: transparent;
}}

QPushButton {{
    background-color: #202a37;
    color: {TEXT_PRIMARY};
    border: 1px solid {BORDER_SUBTLE};
    border-radius: 7px;
    padding: 6px 12px;
    font-weight: 600;
}}

QPushButton:hover {{
    background-color: #293647;
    border-color: #465872;
}}

QPushButton:pressed {{
    background-color: #19222d;
}}

QPushButton:disabled {{
    color: #5b697d;
    background-color: #161c24;
    border-color: #202834;
}}

QPushButton#PrimaryBtn {{
    background-color: {ACCENT_ORANGE};
    color: #0f1318;
    border: 1px solid #f0955e;
    font-weight: 700;
}}

QPushButton#PrimaryBtn:hover {{
    background-color: #ea8c54;
}}

QPushButton#SuccessBtn {{
    background-color: #15803d;
    color: #ffffff;
    border: 1px solid #22c55e;
    font-weight: 700;
}}

QPushButton#SuccessBtn:hover {{
    background-color: #16a34a;
}}

QPushButton#DangerBtn {{
    background-color: #7f1d1d;
    color: #fecaca;
    border: 1px solid #ef4444;
}}

QPushButton#DangerBtn:hover {{
    background-color: #991b1b;
}}

QPushButton#TabPill {{
    background-color: {BG_PANEL};
    color: {TEXT_MUTED};
    border: 1.5px solid {BORDER_SUBTLE};
    border-radius: 10px;
    padding: 9px 20px;
    font-size: 14px;
    font-weight: 700;
}}

QPushButton#TabPill:hover {{
    color: {TEXT_PRIMARY};
    border-color: #556782;
}}

QPushButton#TabPill[active="true"] {{
    background-color: #241913;
    color: #ffb07c;
    border: 1.5px solid {ACCENT_ORANGE};
}}

QPushButton#ModeToggle {{
    padding: 4px 8px;
    font-size: 11px;
}}

QPushButton#ModeToggle:checked {{
    background-color: #2b1d14;
    color: #ffb07c;
    border: 1px solid {ACCENT_ORANGE};
}}

QComboBox, QDoubleSpinBox, QSpinBox {{
    background-color: {BG_INPUT};
    color: {TEXT_PRIMARY};
    border: 1px solid {BORDER_SUBTLE};
    border-radius: 6px;
    padding: 5px 8px;
}}

QProgressBar {{
    background-color: {BG_INPUT};
    border: 1px solid {BORDER_SUBTLE};
    border-radius: 4px;
    height: 10px;
    text-align: center;
    font-size: 10px;
}}

QProgressBar::chunk {{
    background-color: {ACCENT_CYAN};
    border-radius: 3px;
}}

QTableWidget {{
    background-color: {BG_INPUT};
    alternate-background-color: #151c26;
    color: {TEXT_PRIMARY};
    gridline-color: #242f3e;
    border: 1px solid {BORDER_SUBTLE};
    border-radius: 8px;
    selection-background-color: #2c435e;
    font-family: "JetBrains Mono", "Fira Code", "DejaVu Sans Mono", monospace;
    font-size: 12px;
}}

QHeaderView::section {{
    background-color: #1c2430;
    color: #cbd5e1;
    border: none;
    border-bottom: 1px solid {BORDER_SUBTLE};
    border-right: 1px solid #242f3e;
    padding: 6px 8px;
    font-weight: 700;
    font-size: 11px;
}}

QPlainTextEdit#RawConsole {{
    background-color: #0b0e13;
    color: #93c5fd;
    border: 1px solid {BORDER_SUBTLE};
    border-radius: 7px;
    font-family: "JetBrains Mono", "Fira Code", "DejaVu Sans Mono", monospace;
    font-size: 11px;
}}

QCheckBox {{
    spacing: 7px;
    background: transparent;
}}

QSlider::groove:horizontal {{
    height: 6px;
    background: #202a37;
    border-radius: 3px;
}}

QSlider::handle:horizontal {{
    background: {ACCENT_ORANGE};
    border: 1px solid #ffd4b8;
    width: 14px;
    margin: -4px 0;
    border-radius: 7px;
}}

QScrollArea, QWidget#SidebarScrollContent {{
    border: none;
    background: transparent;
}}
"""


def make_dark_chart(title: str, x_label: str, y_label: str) -> tuple[QChart, QChartView, QValueAxis, QValueAxis]:
    """Create a styled dark-mode QtCharts figure ready for live 60 FPS updates."""
    chart = QChart()
    chart.setTitle(title)
    chart.setBackgroundBrush(QBrush(QColor(BG_CARD)))
    chart.setPlotAreaBackgroundBrush(QBrush(QColor("#11161e")))
    chart.setPlotAreaBackgroundVisible(True)
    chart.setBackgroundRoundness(8.0)

    title_font = QFont("Inter", 10, QFont.Weight.Bold)
    chart.setTitleFont(title_font)
    chart.setTitleBrush(QBrush(QColor(TEXT_PRIMARY)))

    chart.legend().setVisible(True)
    chart.legend().setAlignment(Qt.AlignmentFlag.AlignBottom)
    chart.legend().setLabelColor(QColor("#cbd5e1"))
    chart.legend().setFont(QFont("Inter", 9))

    axis_x = QValueAxis()
    axis_y = QValueAxis()
    label_font = QFont("JetBrains Mono", 8)
    title_axis_font = QFont("Inter", 9, QFont.Weight.DemiBold)

    for ax, label in ((axis_x, x_label), (axis_y, y_label)):
        ax.setTitleText(label)
        ax.setTitleBrush(QBrush(QColor("#cbd5e1")))
        ax.setTitleFont(title_axis_font)
        ax.setLabelsBrush(QBrush(QColor(TEXT_MUTED)))
        ax.setLabelsFont(label_font)
        ax.setLinePen(QPen(QColor("#334155"), 1))
        ax.setGridLinePen(QPen(QColor("#1e293b"), 1, Qt.PenStyle.DashLine))

    chart.addAxis(axis_x, Qt.AlignmentFlag.AlignBottom)
    chart.addAxis(axis_y, Qt.AlignmentFlag.AlignLeft)

    view = QChartView(chart)
    view.setRenderHint(QPainter.RenderHint.Antialiasing)
    view.setStyleSheet("background: transparent; border: none;")
    return chart, view, axis_x, axis_y


def badge_style(kind: str) -> str:
    """Return pill stylesheet for OK / WARN / ERR / INFO status badges."""
    palette = {
        "ok": ("#052e16", "#22c55e", "#4ade80"),
        "warn": ("#422006", "#f59e0b", "#fcd34d"),
        "err": ("#450a0a", "#ef4444", "#fca5a5"),
        "info": ("#0c4a6e", "#38bdf8", "#7dd3fc"),
        "muted": ("#1e293b", "#475569", "#94a3b8"),
    }
    bg, border, fg = palette.get(kind, palette["muted"])
    return (
        f"background-color: {bg}; border: 1px solid {border}; color: {fg};"
        "border-radius: 5px; padding: 2px 7px; font-size: 11px; font-weight: 700;"
    )
