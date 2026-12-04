"""Live geometric 60° prism orientation indicator & independent Prism/Arm zeroing strip."""

from __future__ import annotations

import math
from typing import Optional

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPainterPath, QPen, QPolygonF
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from .physics import ray_trace_prism
from .theme import (
    ACCENT_COBALT,
    ACCENT_EMERALD,
    ACCENT_LASER,
    BORDER_HAIRLINE,
    FONT_MONO,
    TEXT_MUTED,
    TEXT_PRIMARY,
    badge_style,
)


class PrismDiagramCanvas(QWidget):
    """Crisp vector top-down diagram of the rotating 60° glass prism & live laser path."""

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._i_deg: float = 0.0
        self._arm_deg: float = 0.0
        self._n_glass: float = 1.515
        self.setFixedSize(136, 78)

    def set_angles(self, i_deg: float, arm_deg: float, n_glass: float = 1.515) -> None:
        self._i_deg = i_deg
        self._arm_deg = arm_deg
        self._n_glass = n_glass
        self.update()

    def paintEvent(self, _event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)

        w, h = self.width(), self.height()
        # Subtle instrument background
        p.setPen(QPen(QColor(BORDER_HAIRLINE), 1))
        p.setBrush(QBrush(QColor("#FAFBFC")))
        p.drawRoundedRect(QRectF(0.5, 0.5, w - 1.0, h - 1.0), 7.0, 7.0)

        # Origin (prism entry face AB midpoint)
        ox, oy = 52.0, h * 0.50
        side = 36.0
        h_tri = 0.5 * math.sqrt(3.0) * side

        # Rotate prism by +i_deg in Qt screen coordinates (y-down matches -i_rad in math frame!)
        i_rad = math.radians(self._i_deg)
        ci, si = math.cos(i_rad), math.sin(i_rad)

        def to_screen(lx: float, ly: float) -> QPointF:
            # Math (lx, ly) rotated by -i -> world (wx, wy); screen y = oy - wy
            wx = lx * ci + ly * si
            wy = -lx * si + ly * ci
            return QPointF(ox + wx, oy - wy)

        # Equilateral triangle vertices in prism-local frame (face AB on x=0, y in [-s/2, +s/2])
        v_a = to_screen(0.0, +side / 2.0)
        v_b = to_screen(0.0, -side / 2.0)
        v_c = to_screen(h_tri, 0.0)

        # Draw face AB normal (dashed slate line passing through origin)
        n_back = to_screen(-22.0, 0.0)
        n_fwd = to_screen(+20.0, 0.0)
        p.setPen(QPen(QColor("#94A3B8"), 1.0, Qt.PenStyle.DashLine))
        p.drawLine(n_back, n_fwd)

        # Draw glass prism body
        tri = QPolygonF([v_a, v_b, v_c])
        p.setPen(QPen(QColor("#334155"), 1.4))
        p.setBrush(QBrush(QColor("#DBEAFE")))
        p.drawPolygon(tri)

        # Incident 650 nm laser beam from left along +X to origin
        p.setPen(QPen(QColor(ACCENT_LASER), 2.0))
        p.drawLine(QPointF(6.0, oy), QPointF(ox, oy))

        # Incidence angle arc between incoming ray (180 deg) and outward normal
        if abs(self._i_deg) > 1.5 and abs(self._i_deg) < 88.0:
            arc_r = 16.0
            arc_rect = QRectF(ox - arc_r, oy - arc_r, 2 * arc_r, 2 * arc_r)
            p.setPen(QPen(QColor(ACCENT_COBALT), 1.4))
            # Qt angles are in 1/16 deg CCW from +X; incoming ray is at 180 deg
            p.drawArc(arc_rect, int(180 * 16), int(-self._i_deg * 16))

        # Trace internal & emergent / TIR ray inside diagram
        if 0.5 < abs(self._i_deg) < 85.0:
            sign = 1.0 if self._i_deg >= 0 else -1.0
            rt = ray_trace_prism(abs(self._i_deg), n=self._n_glass, prism_side_mm=side)
            r1 = math.radians(rt["r1_deg"])
            denom = math.cos(r1) + math.sqrt(3.0) * math.sin(r1)
            t_ac = h_tri / denom if abs(denom) > 1e-6 else side * 0.5
            p2 = to_screen(t_ac * math.cos(r1), sign * t_ac * math.sin(r1))
            p.setPen(QPen(QColor(ACCENT_LASER), 1.6))
            p.drawLine(QPointF(ox, oy), p2)

            if rt["is_tir"]:
                # Draw bright TIR internal reflection downward toward Sensor R
                refl_ang = sign * math.radians(-60.0 - rt["r1_deg"])
                p3 = to_screen(
                    t_ac * math.cos(r1) + 24.0 * math.cos(refl_ang),
                    sign * t_ac * math.sin(r1) + 24.0 * math.sin(refl_ang),
                )
                p.setPen(QPen(QColor("#D97706"), 1.8))
                p.drawLine(p2, p3)
            elif rt["dev_deg"] is not None:
                d_rad = sign * math.radians(rt["dev_deg"])
                p_exit = QPointF(p2.x() + 44.0 * math.cos(d_rad), p2.y() + 44.0 * math.sin(d_rad))
                p.setPen(QPen(QColor(ACCENT_LASER), 1.7))
                p.drawLine(p2, p_exit)

        # Pivot dot at (ox, oy)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(QColor("#18181B")))
        p.drawEllipse(QPointF(ox, oy), 2.3, 2.3)

        # Small label in corner
        p.setPen(QColor(TEXT_MUTED))
        p.setFont(QFont("Adwaita Sans", 7))
        p.drawText(QRectF(4, 3, w - 8, 12), Qt.AlignmentFlag.AlignRight, "60° Prism")


class LivePrismAngleBar(QFrame):
    """Intuitive live prism-angle readout bar with visual prism diagram & 1-click Zero Prism."""

    zero_prism_requested = Signal()
    zero_arm_requested = Signal()

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setObjectName("MetricRibbon")

        lay = QHBoxLayout(self)
        lay.setContentsMargins(12, 8, 12, 8)
        lay.setSpacing(14)

        # Visual rotating prism schematic
        self.diagram = PrismDiagramCanvas()
        lay.addWidget(self.diagram)

        # Big clear Prism Incidence Angle readout
        prism_col = QVBoxLayout()
        prism_col.setSpacing(1)
        lbl_p_title = QLabel("Prism table angle (i)")
        lbl_p_title.setObjectName("Muted")
        self.lbl_prism_big = QLabel("0.00°")
        self.lbl_prism_big.setStyleSheet(
            f"color: {TEXT_PRIMARY}; font-family: {FONT_MONO}; font-size: 24px; font-weight: 700; background: transparent;"
        )
        self.lbl_prism_hint = QLabel("Align laser reflection back to pinhole, then click Set prism = 0°")
        self.lbl_prism_hint.setObjectName("Muted")
        prism_col.addWidget(lbl_p_title)
        prism_col.addWidget(self.lbl_prism_big)
        prism_col.addWidget(self.lbl_prism_hint)
        lay.addLayout(prism_col, 1)

        # Vertical divider
        div = QFrame()
        div.setObjectName("MetricDivider")
        lay.addWidget(div)

        # Live Detector Arm readout
        arm_col = QVBoxLayout()
        arm_col.setSpacing(1)
        lbl_a_title = QLabel("Detector arm (φ)")
        lbl_a_title.setObjectName("Muted")
        self.lbl_arm_big = QLabel("0.00°")
        self.lbl_arm_big.setStyleSheet(
            f"color: {TEXT_PRIMARY}; font-family: {FONT_MONO}; font-size: 20px; font-weight: 600; background: transparent;"
        )
        self.lbl_regime_pill = QLabel("Straight-through")
        self.lbl_regime_pill.setStyleSheet(badge_style("muted"))
        arm_col.addWidget(lbl_a_title)
        arm_col.addWidget(self.lbl_arm_big)
        arm_col.addWidget(self.lbl_regime_pill, 0, Qt.AlignmentFlag.AlignLeft)
        lay.addLayout(arm_col)

        # Quick independent zero buttons
        btn_col = QVBoxLayout()
        btn_col.setSpacing(5)
        self.btn_zero_prism = QPushButton("Set prism = 0°")
        self.btn_zero_prism.setObjectName("PrimaryBtn")
        self.btn_zero_prism.setToolTip(
            "Reset ONLY the prism table angle i to 0.00° (keeps your detector arm zero intact)"
        )
        self.btn_zero_prism.clicked.connect(self.zero_prism_requested.emit)

        self.btn_zero_arm = QPushButton("Set arm = 0°")
        self.btn_zero_arm.setToolTip(
            "Reset ONLY the detector arm angle φ to 0.00° (keeps your prism table zero intact)"
        )
        self.btn_zero_arm.clicked.connect(self.zero_arm_requested.emit)

        btn_col.addWidget(self.btn_zero_prism)
        btn_col.addWidget(self.btn_zero_arm)
        lay.addLayout(btn_col)

    def update_live(
        self,
        i_deg: float,
        arm_deg: float,
        next_target_deg: Optional[int] = None,
        n_est: float = 1.515,
    ) -> None:
        self.diagram.set_angles(i_deg, arm_deg, n_glass=n_est)
        self.lbl_prism_big.setText(f"{i_deg:+.2f}°" if i_deg < -0.05 else f"{abs(i_deg):.2f}°")
        self.lbl_arm_big.setText(f"{arm_deg:+.2f}°" if arm_deg < -0.05 else f"{abs(arm_deg):.2f}°")

        # Helpful live rotation cue
        if abs(i_deg) < 1.0:
            self.lbl_prism_hint.setText("At 0° reference — rotate prism table to begin measuring angles")
        elif next_target_deg is not None:
            diff = next_target_deg - i_deg
            if abs(diff) <= 1.2:
                self.lbl_prism_hint.setText(f"On target {next_target_deg}° — sweep detector arm across beam")
            else:
                direction = "increase i" if diff > 0 else "decrease i"
                self.lbl_prism_hint.setText(
                    f"Next Table 17.1 target: {next_target_deg}°  ({direction} by {abs(diff):.1f}°)"
                )
        else:
            self.lbl_prism_hint.setText("All 7 handbook angles captured — add fine points near iₘ if desired")

        # Live optical regime pill
        if abs(i_deg) < 1.5:
            self.lbl_regime_pill.setText("Normal / 0° ref")
            self.lbl_regime_pill.setStyleSheet(badge_style("muted"))
        else:
            rt = ray_trace_prism(abs(i_deg), n=n_est)
            if rt["is_tir"]:
                self.lbl_regime_pill.setText("TIR region (Exp 18)")
                self.lbl_regime_pill.setStyleSheet(badge_style("warn"))
            else:
                self.lbl_regime_pill.setText("Transmitting (Exp 17)")
                self.lbl_regime_pill.setStyleSheet(badge_style("ok"))
