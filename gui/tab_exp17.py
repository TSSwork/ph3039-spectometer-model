"""Experiment 17 Tab — Angle of Minimum Deviation (D) & Snell Curve Fitting."""

from __future__ import annotations

import csv
from collections import deque
from dataclasses import dataclass
from datetime import datetime
from typing import Deque, List, Optional, Tuple

from PySide6.QtCharts import QLineSeries, QScatterSeries
from PySide6.QtCore import QPointF, Qt, Signal
from PySide6.QtGui import QColor, QPen
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from .physics import (
    Exp17FitResult,
    PRISM_APEX_DEG,
    correct_arm_parallax,
    fit_exp17_snell,
)
from .serial_worker import SensorSample
from .theme import (
    ACCENT_CYAN,
    ACCENT_GREEN,
    ACCENT_ORANGE,
    ACCENT_PURPLE,
    badge_style,
    make_dark_chart,
)

HANDBOOK_TARGETS_DEG = (30, 40, 45, 50, 55, 60, 70)


@dataclass
class Exp17Row:
    """Single captured measurement row for Table 17.1."""

    i_deg: float
    arm_raw_deg: float
    d_corr_deg: float
    peak_a1: int
    timestamp: str


class Experiment17Tab(QWidget):
    """Live peak-finder, d-vs-i Snell graph, interactive Table 17.1, and CSV/PNG export."""

    fit_updated = Signal(object)
    beep_requested = Signal()

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._parallax_enabled = True
        self._rows: List[Exp17Row] = []
        self._last_sample: Optional[SensorSample] = None
        self._fit: Exp17FitResult = Exp17FitResult(valid=False)
        self._n_est_for_parallax: float = 1.515

        # Live arm-sweep peak-hold state for current prism angle
        self._sweep_anchor_i: Optional[float] = None
        self._sweep_trace: Deque[Tuple[float, int]] = deque(maxlen=140)
        self._peak_sample: Optional[SensorSample] = None
        self._armed_for_auto = False

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(8)

        # 1. KPI Summary Strip
        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(8)
        self.lbl_dmin = self._add_stat_card(kpi_row, "MINIMUM DEVIATION (D)", "—", ACCENT_ORANGE)
        self.lbl_im = self._add_stat_card(kpi_row, "MIN INCIDENCE (iₘ)", "—", ACCENT_CYAN)
        self.lbl_n17 = self._add_stat_card(kpi_row, "REFRACTIVE INDEX (n₁₇)", "—", ACCENT_GREEN)
        self.lbl_fit_meta = self._add_stat_card(kpi_row, "SNELL FIT QUALITY", "0 pts", ACCENT_PURPLE)
        root.addLayout(kpi_row)

        # 2. Action Bar + Handbook Target Guide
        ctrl_card = QFrame()
        ctrl_card.setObjectName("Card")
        ctrl_outer = QVBoxLayout(ctrl_card)
        ctrl_outer.setContentsMargins(10, 8, 10, 8)
        ctrl_outer.setSpacing(6)

        bar = QHBoxLayout()
        bar.setSpacing(8)

        self.btn_capture = QPushButton("Capture Peak Point (Space)")
        self.btn_capture.setObjectName("SuccessBtn")
        self.btn_capture.clicked.connect(self.capture_current_peak)

        self.btn_reset_peak = QPushButton("Reset Peak Hold")
        self.btn_reset_peak.clicked.connect(self._reset_peak_hold)

        self.chk_auto_capture = QCheckBox("Auto-Capture Peak ≥")
        self.chk_auto_capture.setToolTip(
            "Automatically logs the exact arm peak once A1 exceeds threshold and drops back down"
        )
        self.spn_threshold = QSpinBox()
        self.spn_threshold.setRange(30, 750)
        self.spn_threshold.setValue(120)
        self.spn_threshold.setSingleStep(10)
        self.spn_threshold.setFixedWidth(72)

        self.lbl_peak_readout = QLabel("Peak Hold: waiting for beam...")
        self.lbl_peak_readout.setStyleSheet(badge_style("muted"))

        bar.addWidget(self.btn_capture)
        bar.addWidget(self.btn_reset_peak)
        bar.addWidget(self.chk_auto_capture)
        bar.addWidget(self.spn_threshold)
        bar.addStretch()
        bar.addWidget(self.lbl_peak_readout)
        ctrl_outer.addLayout(bar)

        # PH 3039 Table 17.1 angle checklist pills
        guide_row = QHBoxLayout()
        guide_row.setSpacing(5)
        g_lbl = QLabel("Table 17.1 Targets:")
        g_lbl.setObjectName("Muted")
        guide_row.addWidget(g_lbl)
        self._target_badges: dict[int, QLabel] = {}
        for ang in HANDBOOK_TARGETS_DEG:
            pill = QLabel(f"{ang}°")
            pill.setStyleSheet(badge_style("muted"))
            self._target_badges[ang] = pill
            guide_row.addWidget(pill)
        guide_row.addStretch()

        self.btn_export_csv = QPushButton("Export CSV")
        self.btn_export_csv.clicked.connect(self.export_csv)
        self.btn_export_png = QPushButton("Save Graph PNG")
        self.btn_export_png.clicked.connect(self.export_graph_png)
        guide_row.addWidget(self.btn_export_csv)
        guide_row.addWidget(self.btn_export_png)
        ctrl_outer.addLayout(guide_row)
        root.addWidget(ctrl_card)

        # 3. Main Vertical Splitter: Top = Dual Live Charts, Bottom = Interactive Table 17.1
        v_split = QSplitter(Qt.Orientation.Vertical)
        v_split.setChildrenCollapsible(False)

        charts_split = QSplitter(Qt.Orientation.Horizontal)
        charts_split.setChildrenCollapsible(False)

        # Left Chart: Deviation (d) vs Angle of Incidence (i)
        self.chart_d, self.view_d, self.ax_d_x, self.ax_d_y = make_dark_chart(
            "Experiment 17: Angle of Deviation (d) vs Incidence (i)",
            "Angle of Incidence i (°)",
            "Angle of Deviation d (°)",
        )
        self.ax_d_x.setRange(20.0, 75.0)
        self.ax_d_y.setRange(30.0, 62.0)

        self.ser_fit = QLineSeries()
        self.ser_fit.setName("Snell Fit d(i)")
        self.ser_fit.setPen(QPen(QColor(ACCENT_ORANGE), 2.4))

        self.ser_pts = QScatterSeries()
        self.ser_pts.setName("Measured Points")
        self.ser_pts.setMarkerSize(10.0)
        self.ser_pts.setColor(QColor(ACCENT_CYAN))
        self.ser_pts.setBorderColor(QColor("#e0f2fe"))

        self.ser_dmin = QScatterSeries()
        self.ser_dmin.setName("Minimum (iₘ, D)")
        self.ser_dmin.setMarkerSize(13.0)
        self.ser_dmin.setColor(QColor(ACCENT_GREEN))
        self.ser_dmin.setBorderColor(QColor("#ffffff"))

        self.ser_live_cursor = QScatterSeries()
        self.ser_live_cursor.setName("Live Cursor")
        self.ser_live_cursor.setMarkerSize(10.0)
        self.ser_live_cursor.setColor(QColor("#f59e0b"))
        self.ser_live_cursor.setBorderColor(QColor("#fef3c7"))

        for ser in (self.ser_fit, self.ser_pts, self.ser_dmin, self.ser_live_cursor):
            self.chart_d.addSeries(ser)
            ser.attachAxis(self.ax_d_x)
            ser.attachAxis(self.ax_d_y)

        # Right Chart: Live Arm Peak-Finder (A1 vs arm_deg)
        self.chart_pk, self.view_pk, self.ax_pk_x, self.ax_pk_y = make_dark_chart(
            "Live Arm Slit Peak-Finder (A1 vs Arm Angle)",
            "Detector Arm Angle φ (°)",
            "Arm Photodiode A1 (net ADC)",
        )
        self.ax_pk_x.setRange(25.0, 60.0)
        self.ax_pk_y.setRange(0.0, 650.0)

        self.ser_sweep = QLineSeries()
        self.ser_sweep.setName("Live Arm Sweep")
        self.ser_sweep.setPen(QPen(QColor(ACCENT_CYAN), 2.0))

        self.ser_peak_dot = QScatterSeries()
        self.ser_peak_dot.setName("Peak Hold")
        self.ser_peak_dot.setMarkerSize(11.0)
        self.ser_peak_dot.setColor(QColor(ACCENT_GREEN))
        self.ser_peak_dot.setBorderColor(QColor("#ffffff"))

        for ser in (self.ser_sweep, self.ser_peak_dot):
            self.chart_pk.addSeries(ser)
            ser.attachAxis(self.ax_pk_x)
            ser.attachAxis(self.ax_pk_y)

        charts_split.addWidget(self.view_d)
        charts_split.addWidget(self.view_pk)
        charts_split.setSizes([640, 380])
        v_split.addWidget(charts_split)

        # Bottom Table Card
        tbl_card = QFrame()
        tbl_card.setObjectName("Card")
        t_lay = QVBoxLayout(tbl_card)
        t_lay.setContentsMargins(9, 8, 9, 8)
        t_lay.setSpacing(6)

        t_hdr = QHBoxLayout()
        t_title = QLabel("TABLE 17.1 — CAPTURED READINGS")
        t_title.setObjectName("SectionTitle")
        self.lbl_fit_status = QLabel("Sweep detector arm to find laser peak, then click Capture.")
        self.lbl_fit_status.setObjectName("Muted")
        self.btn_del_row = QPushButton("Delete Selected")
        self.btn_del_row.clicked.connect(self.delete_selected_rows)
        self.btn_clear_tbl = QPushButton("Clear Table")
        self.btn_clear_tbl.setObjectName("DangerBtn")
        self.btn_clear_tbl.clicked.connect(self.clear_table)

        t_hdr.addWidget(t_title)
        t_hdr.addSpacing(10)
        t_hdr.addWidget(self.lbl_fit_status, 1)
        t_hdr.addWidget(self.btn_del_row)
        t_hdr.addWidget(self.btn_clear_tbl)
        t_lay.addLayout(t_hdr)

        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels(
            [
                "#",
                "Incidence i (°)",
                "Arm Raw φ (°)",
                "Deviation d (°)",
                "Parallax Δ (°)",
                "Peak A1 (ADC)",
                "Timestamp",
            ]
        )
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        t_lay.addWidget(self.table)

        v_split.addWidget(tbl_card)
        v_split.setSizes([410, 220])
        root.addWidget(v_split, 1)

    @staticmethod
    def _add_stat_card(parent_layout: QHBoxLayout, title: str, initial: str, color: str) -> QLabel:
        card = QFrame()
        card.setObjectName("StatCard")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(10, 7, 10, 7)
        lay.setSpacing(2)
        lbl_t = QLabel(title)
        lbl_t.setObjectName("Muted")
        lbl_v = QLabel(initial)
        lbl_v.setObjectName("StatValue")
        lbl_v.setStyleSheet(
            f"color: {color}; font-family: 'JetBrains Mono', monospace; font-size: 16px; font-weight: 700; background: transparent;"
        )
        lay.addWidget(lbl_t)
        lay.addWidget(lbl_v)
        parent_layout.addWidget(card, 1)
        return lbl_v

    def set_parallax_enabled(self, enabled: bool) -> None:
        self._parallax_enabled = enabled
        self._recompute_all_rows_and_fit()

    def _compute_d(self, i_deg: float, arm_raw_deg: float) -> float:
        if not self._parallax_enabled:
            return arm_raw_deg
        return correct_arm_parallax(i_deg, arm_raw_deg, n_est=self._n_est_for_parallax)

    def _reset_peak_hold(self) -> None:
        self._sweep_trace.clear()
        self._peak_sample = None
        self._armed_for_auto = False
        self.ser_sweep.clear()
        self.ser_peak_dot.clear()
        self.lbl_peak_readout.setText("Peak Hold: swept reset — move arm across beam")
        self.lbl_peak_readout.setStyleSheet(badge_style("muted"))

    def on_sample(self, sample: SensorSample) -> None:
        self._last_sample = sample
        i_val = sample.prism_deg
        arm_val = sample.arm_deg
        a1 = sample.net1

        # Auto-reset arm sweep buffer if prism rotated to a new incidence angle (> 1.4 deg)
        if self._sweep_anchor_i is None or abs(i_val - self._sweep_anchor_i) > 1.4:
            self._sweep_anchor_i = i_val
            self._sweep_trace.clear()
            self._peak_sample = None
            self._armed_for_auto = False

        self._sweep_trace.append((arm_val, a1))

        # Update peak-hold tracker
        if self._peak_sample is None or a1 > self._peak_sample.net1:
            self._peak_sample = sample

        thresh = self.spn_threshold.value()
        if self._peak_sample is not None and self._peak_sample.net1 >= thresh:
            self._armed_for_auto = True
            d_pk = self._compute_d(self._peak_sample.prism_deg, self._peak_sample.arm_deg)
            self.lbl_peak_readout.setText(
                f"Peak Hold: A1={self._peak_sample.net1} @ i={self._peak_sample.prism_deg:.2f}°, d={d_pk:.2f}°"
            )
            self.lbl_peak_readout.setStyleSheet(badge_style("ok"))
            # Auto-capture trigger once beam drops below 55% of peak after crossing slit
            if self.chk_auto_capture.isChecked() and self._armed_for_auto and a1 < 0.55 * self._peak_sample.net1:
                self._commit_sample(self._peak_sample, auto=True)
                self._armed_for_auto = False
                self._peak_sample = None
        else:
            self.lbl_peak_readout.setText(
                f"Live: i={i_val:.2f}° | φ={arm_val:.2f}° | A1={a1}"
            )
            self.lbl_peak_readout.setStyleSheet(badge_style("info" if a1 > 40 else "muted"))

        # Update live cursor on d-vs-i chart
        d_live = self._compute_d(i_val, arm_val)
        self.ser_live_cursor.replace([QPointF(i_val, d_live)])
        self.ser_live_cursor.setColor(QColor(ACCENT_GREEN if a1 >= thresh else "#f59e0b"))

        # Update live arm peak-finder chart
        pts = [QPointF(ang, float(val)) for ang, val in self._sweep_trace]
        self.ser_sweep.replace(pts)
        if pts:
            xs = [p.x() for p in pts]
            ys = [p.y() for p in pts]
            xmin, xmax = min(xs), max(xs)
            pad_x = max(2.5, 0.15 * (xmax - xmin))
            self.ax_pk_x.setRange(xmin - pad_x, xmax + pad_x)
            ymax = max(220.0, max(ys) * 1.18)
            self.ax_pk_y.setRange(min(0.0, min(ys) - 10.0), ymax)
        if self._peak_sample is not None:
            self.ser_peak_dot.replace([QPointF(self._peak_sample.arm_deg, float(self._peak_sample.net1))])

    def capture_current_peak(self) -> None:
        """Capture the best arm peak-hold reading (or current reading if no peak yet)."""
        target = self._peak_sample if self._peak_sample is not None else self._last_sample
        if target is None:
            QMessageBox.information(
                self, "No Telemetry Yet", "Connect the Arduino USB or enable Demo Sim first."
            )
            return
        self._commit_sample(target, auto=False)

    def _commit_sample(self, sample: SensorSample, auto: bool) -> None:
        # Avoid duplicate auto-captures within 0.6 deg of an existing reading
        if auto:
            for row in self._rows:
                if abs(row.i_deg - sample.prism_deg) < 0.6:
                    return

        d_corr = self._compute_d(sample.prism_deg, sample.arm_deg)
        row = Exp17Row(
            i_deg=round(sample.prism_deg, 2),
            arm_raw_deg=round(sample.arm_deg, 2),
            d_corr_deg=round(d_corr, 2),
            peak_a1=sample.net1,
            timestamp=datetime.now().strftime("%H:%M:%S"),
        )
        self._rows.append(row)
        self._rows.sort(key=lambda r: r.i_deg)
        self.beep_requested.emit()
        self._recompute_all_rows_and_fit()

    def _recompute_all_rows_and_fit(self) -> None:
        # Two-pass parallax refinement using fitted n so parallax correction self-converges!
        for _ in range(2):
            for r in self._rows:
                r.d_corr_deg = round(self._compute_d(r.i_deg, r.arm_raw_deg), 2)
            fit = fit_exp17_snell([r.i_deg for r in self._rows], [r.d_corr_deg for r in self._rows])
            if fit.valid:
                self._n_est_for_parallax = fit.n_fit
            self._fit = fit

        self._refresh_table()
        self._refresh_charts_and_kpis()
        self.fit_updated.emit(self._fit)

    def _refresh_table(self) -> None:
        self.table.setRowCount(len(self._rows))
        for idx, r in enumerate(self._rows):
            delta = r.d_corr_deg - r.arm_raw_deg
            vals = [
                str(idx + 1),
                f"{r.i_deg:.2f}",
                f"{r.arm_raw_deg:.2f}",
                f"{r.d_corr_deg:.2f}",
                f"{delta:+.2f}",
                str(r.peak_a1),
                r.timestamp,
            ]
            for col, text in enumerate(vals):
                item = QTableWidgetItem(text)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(idx, col, item)

        # Update handbook Table 17.1 target pill badges
        for target_ang, pill in self._target_badges.items():
            hit = any(abs(r.i_deg - target_ang) <= 1.8 for r in self._rows)
            pill.setStyleSheet(badge_style("ok" if hit else "muted"))

    def _refresh_charts_and_kpis(self) -> None:
        pts = [QPointF(r.i_deg, r.d_corr_deg) for r in self._rows]
        self.ser_pts.replace(pts)

        if self._fit.valid:
            curve_pts = [QPointF(x, y) for x, y in zip(self._fit.curve_i, self._fit.curve_d)]
            self.ser_fit.replace(curve_pts)
            self.ser_dmin.replace([QPointF(self._fit.i_m_deg, self._fit.d_min_deg)])

            self.lbl_dmin.setText(f"{self._fit.d_min_deg:.2f}° ± {self._fit.d_min_err:.2f}°")
            self.lbl_im.setText(f"{self._fit.i_m_deg:.2f}°")
            self.lbl_n17.setText(f"{self._fit.n_fit:.4f} ± {self._fit.n_err:.4f}")
            self.lbl_fit_meta.setText(f"R²={self._fit.r_squared:.4f} ({len(self._rows)} pts)")
            self.lbl_fit_status.setText(self._fit.message)

            all_x = [p.x() for p in pts] + [p.x() for p in curve_pts]
            all_y = [p.y() for p in pts] + [p.y() for p in curve_pts]
            self.ax_d_x.setRange(max(15.0, min(all_x) - 3.0), min(82.0, max(all_x) + 3.0))
            self.ax_d_y.setRange(max(15.0, min(all_y) - 2.5), min(75.0, max(all_y) + 3.0))
        else:
            self.ser_fit.clear()
            self.ser_dmin.clear()
            self.lbl_dmin.setText("—")
            self.lbl_im.setText("—")
            self.lbl_n17.setText("—")
            self.lbl_fit_meta.setText(f"{len(self._rows)} pts")
            self.lbl_fit_status.setText(
                self._fit.message or "Capture ≥ 2 readings at different angles i to fit Snell's Law."
            )

    def delete_selected_rows(self) -> None:
        selected = sorted({idx.row() for idx in self.table.selectedIndexes()}, reverse=True)
        if not selected:
            return
        for row_idx in selected:
            if 0 <= row_idx < len(self._rows):
                del self._rows[row_idx]
        self._recompute_all_rows_and_fit()

    def clear_table(self) -> None:
        self._rows.clear()
        self._recompute_all_rows_and_fit()

    def export_csv(self) -> None:
        if not self._rows:
            QMessageBox.information(self, "Nothing to Export", "Capture at least one Exp 17 reading first.")
            return
        default_name = f"exp17_min_deviation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        path, _ = QFileDialog.getSaveFileName(self, "Export Experiment 17 CSV", default_name, "CSV Files (*.csv)")
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["# PH 3039 Experiment 17 — Minimum Deviation (D)"])
            w.writerow([f"# Prism Apex A = {PRISM_APEX_DEG:.2f} deg", f"Parallax Correction = {self._parallax_enabled}"])
            if self._fit.valid:
                w.writerow(
                    [
                        f"# Fitted D_min = {self._fit.d_min_deg:.3f} +/- {self._fit.d_min_err:.3f} deg",
                        f"i_m = {self._fit.i_m_deg:.3f} deg",
                        f"n = {self._fit.n_fit:.5f} +/- {self._fit.n_err:.5f}",
                        f"R2 = {self._fit.r_squared:.5f}",
                    ]
                )
            w.writerow(["index", "i_deg", "arm_raw_deg", "d_corrected_deg", "parallax_delta_deg", "peak_a1_adc", "timestamp"])
            for idx, r in enumerate(self._rows, start=1):
                w.writerow([idx, f"{r.i_deg:.2f}", f"{r.arm_raw_deg:.2f}", f"{r.d_corr_deg:.2f}", f"{r.d_corr_deg - r.arm_raw_deg:+.2f}", r.peak_a1, r.timestamp])
        self.lbl_fit_status.setText(f"Exported CSV → {path}")

    def export_graph_png(self) -> None:
        default_name = f"exp17_graph_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        path, _ = QFileDialog.getSaveFileName(self, "Save Experiment 17 Graph PNG", default_name, "PNG Image (*.png)")
        if not path:
            return
        pixmap = self.view_d.grab()
        pixmap.save(path, "PNG")
        self.lbl_fit_status.setText(f"Saved Graph PNG → {path}")
