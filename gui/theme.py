"""Clean daylight-first laboratory theme & QtCharts factory for PH 3039 Studio.

Design system:
  - Two-surface light architecture: quiet stone sidebar (#F6F7F8) + pure white canvas (#FFFFFF)
  - Hairline borders (#E5E7EB) instead of nested boxes or heavy drop shadows
  - Typography: Adwaita Sans (UI) + Geist Mono (tabular data, angles, ADC counts)
  - Restrained palette: deep ink (#18181B) primary actions, optical cobalt (#1D4ED8)
    and 650 nm laser crimson (#DC2626) reserved for scientific plots & critical thresholds.
"""

from __future__ import annotations

from PySide6.QtCharts import QChart, QChartView, QValueAxis
from PySide6.QtCore import QMargins, Qt
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen

# Neutral light surfaces
BG_CANVAS = "#FFFFFF"
BG_SIDEBAR = "#F6F7F8"
BG_SUBTLE = "#F1F3F5"
BG_INPUT = "#FFFFFF"
BORDER_HAIRLINE = "#E5E7EB"
BORDER_STRONG = "#D1D5DB"

# Ink hierarchy (never absolute #000000)
TEXT_PRIMARY = "#17191C"
TEXT_SECONDARY = "#4B5563"
TEXT_MUTED = "#6B7280"

# Restrained semantic & optical-plot accents
ACCENT_INK = "#18181B"
ACCENT_COBALT = "#1D4ED8"
ACCENT_LASER = "#DC2626"
ACCENT_EMERALD = "#059669"
ACCENT_AMBER = "#B45309"
ACCENT_VIOLET = "#6D28D9"

FONT_UI = '"Adwaita Sans", "Cantarell", "DejaVu Sans", sans-serif'
FONT_MONO = '"Geist Mono", "JetBrains Mono", "Adwaita Mono", monospace'

APP_STYLESHEET = f"""
QMainWindow, QWidget {{
    background-color: {BG_CANVAS};
    color: {TEXT_PRIMARY};
    font-family: {FONT_UI};
    font-size: 13px;
}}

QFrame#SidebarPanel {{
    background-color: {BG_SIDEBAR};
    border: none;
    border-right: 1px solid {BORDER_HAIRLINE};
}}

QScrollArea, QWidget#SidebarScrollContent {{
    border: none;
    background-color: transparent;
}}

QFrame#SectionDivider {{
    background-color: {BORDER_HAIRLINE};
    max-height: 1px;
    min-height: 1px;
    border: none;
}}

QFrame#MetricRibbon {{
    background-color: {BG_CANVAS};
    border: 1px solid {BORDER_HAIRLINE};
    border-radius: 8px;
}}

QFrame#MetricDivider {{
    background-color: {BORDER_HAIRLINE};
    max-width: 1px;
    min-width: 1px;
    border: none;
}}

QFrame#ToolbarStrip {{
    background-color: {BG_SIDEBAR};
    border: 1px solid {BORDER_HAIRLINE};
    border-radius: 8px;
}}

QFrame#ChartSurface {{
    background-color: {BG_CANVAS};
    border: 1px solid {BORDER_HAIRLINE};
    border-radius: 8px;
}}

QFrame#SegmentedTrack {{
    background-color: {BG_SUBTLE};
    border: 1px solid {BORDER_HAIRLINE};
    border-radius: 8px;
}}

QLabel#SidebarHeading {{
    color: {TEXT_PRIMARY};
    font-size: 13px;
    font-weight: 700;
    background: transparent;
}}

QLabel#SectionHeading {{
    color: {TEXT_SECONDARY};
    font-size: 12px;
    font-weight: 600;
    background: transparent;
}}

QLabel#MonoValue {{
    color: {TEXT_PRIMARY};
    font-family: {FONT_MONO};
    font-size: 15px;
    font-weight: 600;
    background: transparent;
}}

QLabel#Muted {{
    color: {TEXT_MUTED};
    font-size: 11px;
    background: transparent;
}}

QPushButton {{
    background-color: {BG_CANVAS};
    color: {TEXT_PRIMARY};
    border: 1px solid {BORDER_STRONG};
    border-radius: 6px;
    padding: 5px 11px;
    font-weight: 500;
}}

QPushButton:hover {{
    background-color: #F9FAFB;
    border-color: #9CA3AF;
}}

QPushButton:pressed {{
    background-color: {BG_SUBTLE};
}}

QPushButton:disabled {{
    color: #9CA3AF;
    background-color: #F9FAFB;
    border-color: {BORDER_HAIRLINE};
}}

QPushButton#PrimaryBtn {{
    background-color: {ACCENT_INK};
    color: #FFFFFF;
    border: 1px solid {ACCENT_INK};
    font-weight: 600;
}}

QPushButton#PrimaryBtn:hover {{
    background-color: #27272A;
    border-color: #27272A;
}}

QPushButton#PrimaryBtn:pressed {{
    background-color: #3F3F46;
}}

QPushButton#AccentBtn {{
    background-color: {ACCENT_COBALT};
    color: #FFFFFF;
    border: 1px solid {ACCENT_COBALT};
    font-weight: 600;
}}

QPushButton#AccentBtn:hover {{
    background-color: #1E40AF;
}}

QPushButton#GhostDangerBtn {{
    background-color: {BG_CANVAS};
    color: #B91C1C;
    border: 1px solid #FECACA;
    font-weight: 500;
}}

QPushButton#GhostDangerBtn:hover {{
    background-color: #FEF2F2;
    border-color: #FCA5A5;
}}

QPushButton#TabPill {{
    background-color: transparent;
    color: {TEXT_SECONDARY};
    border: none;
    border-radius: 6px;
    padding: 6px 16px;
    font-size: 13px;
    font-weight: 600;
}}

QPushButton#TabPill:hover {{
    color: {TEXT_PRIMARY};
}}

QPushButton#TabPill[active="true"] {{
    background-color: {BG_CANVAS};
    color: {TEXT_PRIMARY};
    border: 1px solid {BORDER_HAIRLINE};
}}

QPushButton#ModeToggle {{
    background-color: {BG_CANVAS};
    color: {TEXT_SECONDARY};
    border: 1px solid {BORDER_STRONG};
    border-radius: 5px;
    padding: 4px 8px;
    font-size: 11px;
    font-weight: 500;
}}

QPushButton#ModeToggle:hover {{
    background-color: #F9FAFB;
    color: {TEXT_PRIMARY};
}}

QPushButton#ModeToggle:checked {{
    background-color: {ACCENT_INK};
    color: #FFFFFF;
    border: 1px solid {ACCENT_INK};
    font-weight: 600;
}}

QComboBox, QDoubleSpinBox, QSpinBox {{
    background-color: {BG_INPUT};
    color: {TEXT_PRIMARY};
    border: 1px solid {BORDER_STRONG};
    border-radius: 6px;
    padding: 4px 8px;
}}

QComboBox:focus, QDoubleSpinBox:focus, QSpinBox:focus {{
    border-color: {ACCENT_COBALT};
}}

QComboBox::drop-down {{
    border: none;
    width: 22px;
}}

QSpinBox::up-button, QSpinBox::down-button,
QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {{
    background-color: transparent;
    border: none;
    width: 16px;
}}

QComboBox QAbstractItemView {{
    background-color: {BG_CANVAS};
    color: {TEXT_PRIMARY};
    border: 1px solid {BORDER_STRONG};
    selection-background-color: #EFF6FF;
    selection-color: {TEXT_PRIMARY};
}}

QProgressBar {{
    background-color: #E5E7EB;
    border: none;
    border-radius: 3px;
    height: 6px;
}}

QProgressBar::chunk {{
    background-color: {ACCENT_COBALT};
    border-radius: 3px;
}}

QTableWidget {{
    background-color: {BG_CANVAS};
    alternate-background-color: #FAFBFD;
    color: {TEXT_PRIMARY};
    gridline-color: #F0F2F5;
    border: 1px solid {BORDER_HAIRLINE};
    border-radius: 8px;
    selection-background-color: #EFF6FF;
    selection-color: {TEXT_PRIMARY};
    font-family: {FONT_MONO};
    font-size: 12px;
}}

QHeaderView::section {{
    background-color: {BG_SIDEBAR};
    color: {TEXT_SECONDARY};
    border: none;
    border-bottom: 1px solid {BORDER_HAIRLINE};
    border-right: 1px solid #F0F2F5;
    padding: 7px 8px;
    font-family: {FONT_UI};
    font-weight: 600;
    font-size: 11px;
}}

QPlainTextEdit#RawConsole {{
    background-color: {BG_CANVAS};
    color: #334155;
    border: 1px solid {BORDER_HAIRLINE};
    border-radius: 6px;
    font-family: {FONT_MONO};
    font-size: 10.5px;
    padding: 4px;
}}

QCheckBox {{
    spacing: 7px;
    color: {TEXT_PRIMARY};
    background: transparent;
}}

QSplitter::handle {{
    background-color: transparent;
}}

QScrollBar:vertical {{
    background: transparent;
    width: 8px;
    margin: 2px;
}}

QScrollBar::handle:vertical {{
    background: #D1D5DB;
    border-radius: 4px;
    min-height: 24px;
}}

QScrollBar::handle:vertical:hover {{
    background: #9CA3AF;
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}
"""


def make_light_chart(
    title: str, x_label: str, y_label: str
) -> tuple[QChart, QChartView, QValueAxis, QValueAxis]:
    """Create a crisp, print-ready daylight QtCharts figure."""
    chart = QChart()
    chart.setTitle(title)
    chart.setBackgroundBrush(QBrush(QColor(BG_CANVAS)))
    chart.setPlotAreaBackgroundBrush(QBrush(QColor("#FAFBFC")))
    chart.setPlotAreaBackgroundVisible(True)
    chart.setBackgroundRoundness(0.0)
    chart.setMargins(QMargins(10, 8, 12, 6))

    title_font = QFont("Adwaita Sans", 10, QFont.Weight.DemiBold)
    chart.setTitleFont(title_font)
    chart.setTitleBrush(QBrush(QColor(TEXT_PRIMARY)))

    chart.legend().setVisible(True)
    chart.legend().setAlignment(Qt.AlignmentFlag.AlignBottom)
    chart.legend().setLabelColor(QColor(TEXT_SECONDARY))
    chart.legend().setFont(QFont("Adwaita Sans", 9))

    axis_x = QValueAxis()
    axis_y = QValueAxis()
    label_font = QFont("Geist Mono", 8)
    title_axis_font = QFont("Adwaita Sans", 9, QFont.Weight.Medium)

    for ax, label in ((axis_x, x_label), (axis_y, y_label)):
        ax.setTitleText(label)
        ax.setTitleBrush(QBrush(QColor(TEXT_SECONDARY)))
        ax.setTitleFont(title_axis_font)
        ax.setLabelsBrush(QBrush(QColor(TEXT_MUTED)))
        ax.setLabelsFont(label_font)
        ax.setLinePen(QPen(QColor("#CBD5E1"), 1))
        ax.setGridLinePen(QPen(QColor("#E9EDF2"), 1, Qt.PenStyle.SolidLine))

    chart.addAxis(axis_x, Qt.AlignmentFlag.AlignBottom)
    chart.addAxis(axis_y, Qt.AlignmentFlag.AlignLeft)

    view = QChartView(chart)
    view.setRenderHint(QPainter.RenderHint.Antialiasing)
    view.setStyleSheet(
        f"background-color: {BG_CANVAS}; border: 1px solid {BORDER_HAIRLINE}; border-radius: 8px;"
    )
    return chart, view, axis_x, axis_y


def badge_style(kind: str) -> str:
    """Muted washed-pastel status badges (editorial utilitarian minimalism)."""
    palette = {
        "ok": ("#EDF7EE", "#BBE5C0", "#1E6631"),
        "warn": ("#FEF7E0", "#F5D98B", "#8A5A00"),
        "err": ("#FDECEC", "#F5BDBD", "#9F2F2D"),
        "info": ("#EBF5FF", "#BADBFB", "#1E5AA8"),
        "muted": ("#EEF0F3", "#DDE1E6", "#525866"),
    }
    bg, border, fg = palette.get(kind, palette["muted"])
    return (
        f"background-color: {bg}; border: 1px solid {border}; color: {fg};"
        "border-radius: 10px; padding: 2px 8px; font-size: 10.5px; font-weight: 600;"
    )
