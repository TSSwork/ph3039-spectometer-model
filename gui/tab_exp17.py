"""Experiment 17 Tab — Angle of Minimum Deviation (D) & Snell Curve Fitting (Light UI)."""

from __future__ import annotations

import csv
import time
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
    ACCENT_COBALT,
    ACCENT_EMERALD,
    ACCENT_LASER,
    FONT_MONO,
    TEXT_PRIMARY,
    badge_style,
    make_light_chart,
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

        self._sweep_anchor_i: Optional[float] = None
        self._sweep_trace: Deque[Tuple[float, int]] = deque(maxlen=140)
        self._peak_sample: Optional[SensorSample] = None
        self._peak_time: float = 0.0
        self._armed_for_auto = False
        self._peak_committed = False
        self._last_auto_commit_time: float = 0.0

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(12)

        # 1. Unified Metrics Ribbon (flat white strip with hairline dividers)
        ribbon = QFrame()
        ribbon.setObjectName("MetricRibbon")
        r_lay = QHBoxLayout(ribbon)
        r_lay.setContentsMargins(16, 11, 16, 11)
        r_lay.setSpacing(0)

        self.lbl_dmin = self._add_metric_cell(r_lay, "Minimum deviation (D)", "—", TEXT_PRIMARY, first=True)
        self.lbl_im = self._add_metric_cell(r_lay, "Minimum incidence (iₘ)", "—", TEXT_PRIMARY)
        self.lbl_n17 = self._add_metric_cell(r_lay, "Refractive index (n₁₇)", "—", ACCENT_COBALT)
        self.lbl_fit_meta = self._add_metric_cell(r_lay, "Snell fit quality", "0 readings", TEXT_PRIMARY)
        root.addWidget(ribbon)

        # 2. Compact Toolbar Strip (Capture + Auto-capture + Table 17.1 checklist + Export)
        toolbar = QFrame()
        toolbar.setObjectName("ToolbarStrip")
        tb_outer = QVBoxLayout(toolbar)
        tb_outer.setContentsMargins(12, 9, 12, 9)
        tb_outer.setSpacing(8)

        bar = QHBoxLayout()
        bar.setSpacing(8)

        self.btn_capture = QPushButton("Capture peak (Space)")
        self.btn_capture.setObjectName("PrimaryBtn")
        self.btn_capture.clicked.connect(self.capture_current_peak)

        self.btn_reset_peak = QPushButton("Reset peak")
        self.btn_reset_peak.clicked.connect(self._reset_peak_hold)

        self.chk_auto_capture = QCheckBox("Auto-capture ≥")
        self.chk_auto_capture.setChecked(True)
        self.chk_auto_capture.setToolTip(
            "Hands-free mode: automatically logs each peak when you sweep past or hold steady on the beam"
        )
        self.spn_threshold = QSpinBox()
        self.spn_threshold.setRange(25, 750)
        self.spn_threshold.setValue(80)
        self.spn_threshold.setSingleStep(10)
        self.spn_threshold.setFixedWidth(68)

        self.lbl_peak_readout = QLabel("Waiting for beam...")
        self.lbl_peak_readout.setStyleSheet(badge_style("muted"))

        bar.addWidget(self.btn_capture)
        bar.addWidget(self.btn_reset_peak)
        bar.addSpacing(6)
        bar.addWidget(self.chk_auto_capture)
        bar.addWidget(self.spn_threshold)
        bar.addStretch()
        bar.addWidget(self.lbl_peak_readout)
        tb_outer.addLayout(bar)

        guide_row = QHBoxLayout()
        guide_row.setSpacing(5)
        g_lbl = QLabel("Table 17.1 angles:")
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
        self.btn_export_png = QPushButton("Save graph PNG")
        self.btn_export_png.clicked.connect(self.export_graph_png)
        guide_row.addWidget(self.btn_export_csv)
        guide_row.addWidget(self.btn_export_png)
        tb_outer.addLayout(guide_row)
        root.addWidget(toolbar)

        # 3. Main Vertical Splitter: Print-ready Light Charts + Interactive Table 17.1
        v_split = QSplitter(Qt.Orientation.Vertical)
        v_split.setChildrenCollapsible(False)
        v_split.setHandleWidth(8)

        charts_split = QSplitter(Qt.Orientation.Horizontal)
        charts_split.setChildrenCollapsible(False)
        charts_split.setHandleWidth(10)

        # Left Chart: Deviation (d) vs Angle of Incidence (i)
        self.chart_d, self.view_d, self.ax_d_x, self.ax_d_y = make_light_chart(
            "Angle of deviation (d) vs incidence (i)",
            "Angle of incidence i (°)",
            "Angle of deviation d (°)",
        )
        self.ax_d_x.setRange(20.0, 75.0)
        self.ax_d_y.setRange(30.0, 62.0)

        self.ser_fit = QLineSeries()
        self.ser_fit.setName("Snell fit d(i)")
        self.ser_fit.setPen(QPen(QColor(ACCENT_COBALT), 2.3))

        self.ser_pts = QScatterSeries()
        self.ser_pts.setName("Measured")
        self.ser_pts.setMarkerSize(9.5)
        self.ser_pts.setColor(QColor("#FFFFFF"))
        self.ser_pts.setBorderColor(QColor(ACCENT_COBALT))

        self.ser_dmin = QScatterSeries()
        self.ser_dmin.setName("Minimum (iₘ, D)")
        self.ser_dmin.setMarkerSize(11.5)
        self.ser_dmin.setColor(QColor(ACCENT_LASER))
        self.ser_dmin.setBorderColor(QColor("#FFFFFF"))

        self.ser_live_cursor = QScatterSeries()
        self.ser_live_cursor.setName("Live")
        self.ser_live_cursor.setMarkerSize(9.0)
        self.ser_live_cursor.setColor(QColor("#D97706"))
        self.ser_live_cursor.setBorderColor(QColor("#FFFFFF"))

        for ser in (self.ser_fit, self.ser_pts, self.ser_dmin, self.ser_live_cursor):
            self.chart_d.addSeries(ser)
            ser.attachAxis(self.ax_d_x)
            ser.attachAxis(self.ax_d_y)

        # Right Chart: Live Arm Peak-Finder
        self.chart_pk, self.view_pk, self.ax_pk_x, self.ax_pk_y = make_light_chart(
            "Arm slit peak-finder (A1 vs arm angle)",
            "Detector arm angle φ (°)",
            "Arm photodiode A1 (net ADC)",
        )
        self.ax_pk_x.setRange(25.0, 60.0)
        self.ax_pk_y.setRange(0.0, 650.0)

        self.ser_sweep = QLineSeries()
        self.ser_sweep.setName("Arm sweep")
        self.ser_sweep.setPen(QPen(QColor("#334155"), 2.0))

        self.ser_peak_dot = QScatterSeries()
        self.ser_peak_dot.setName("Peak hold")
        self.ser_peak_dot.setMarkerSize(10.5)
        self.ser_peak_dot.setColor(QColor(ACCENT_LASER))
        self.ser_peak_dot.setBorderColor(QColor("#FFFFFF"))

        for ser in (self.ser_sweep, self.ser_peak_dot):
            self.chart_pk.addSeries(ser)
            ser.attachAxis(self.ax_pk_x)
            ser.attachAxis(self.ax_pk_y)

        charts_split.addWidget(self.view_d)
        charts_split.addWidget(self.view_pk)
        charts_split.setSizes([650, 370])
        v_split.addWidget(charts_split)

        # Bottom Table Section (flat, no redundant outer border box)
        tbl_wrap = QWidget()
        t_lay = QVBoxLayout(tbl_wrap)
        t_lay.setContentsMargins(0, 4, 0, 0)
        t_lay.setSpacing(6)

        t_hdr = QHBoxLayout()
        t_title = QLabel("Table 17.1 — Captured readings")
        t_title.setObjectName("SectionHeading")
        self.lbl_fit_status = QLabel("Sweep the detector arm across the laser beam, then press Space to capture.")
        self.lbl_fit_status.setObjectName("Muted")
        self.btn_del_row = QPushButton("Delete row")
        self.btn_del_row.clicked.connect(self.delete_selected_rows)
        self.btn_clear_tbl = QPushButton("Clear")
        self.btn_clear_tbl.setObjectName("GhostDangerBtn")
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
                "Arm raw φ (°)",
                "Deviation d (°)",
                "Parallax Δ (°)",
                "Peak A1 (ADC)",
                "Time",
            ]
        )
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        t_lay.addWidget(self.table)

        v_split.addWidget(tbl_wrap)
        v_split.setSizes([415, 225])
        root.addWidget(v_split, 1)

    @staticmethod
    def _add_metric_cell(
        parent_layout: QHBoxLayout,
        label: str,
        initial: str,
        value_color: str,
        first: bool = False,
    ) -> QLabel:
        if not first:
            div = QFrame()
            div.setObjectName("MetricDivider")
            parent_layout.addWidget(div)

        cell = QWidget()
        cell.setStyleSheet("background: transparent;")
        lay = QVBoxLayout(cell)
        lay.setContentsMargins(0 if first else 16, 0, 14, 0)
        lay.setSpacing(2)

        lbl_t = QLabel(label)
        lbl_t.setObjectName("Muted")
        lbl_v = QLabel(initial)
        lbl_v.setStyleSheet(
            f"color: {value_color}; font-family: {FONT_MONO}; font-size: 16px; font-weight: 600; background: transparent;"
        )
        lay.addWidget(lbl_t)
        lay.addWidget(lbl_v)
        parent_layout.addWidget(cell, 1)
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
        self._peak_time = 0.0
        self._armed_for_auto = False
        self._peak_committed = False
        self.ser_sweep.clear()
        self.ser_peak_dot.clear()
        self.lbl_peak_readout.setText("Peak reset — sweep arm across beam")
        self.lbl_peak_readout.setStyleSheet(badge_style("muted"))

    def next_uncaptured_target(self) -> Optional[int]:
        """Return the next Table 17.1 target angle not yet captured within ±1.8°."""
        for ang in HANDBOOK_TARGETS_DEG:
            if not any(abs(r.i_deg - ang) <= 1.8 for r in self._rows):
                return ang
        return None

    def on_sample(self, sample: SensorSample) -> None:
        self._last_sample = sample
        now = time.monotonic()
        i_val = sample.prism_deg
        arm_val = sample.arm_deg
        a1 = sample.net1
        thresh = self.spn_threshold.value()

        # If prism table moved to a new incidence angle (> 1.4 deg), flush any pending auto-peak first!
        if self._sweep_anchor_i is None or abs(i_val - self._sweep_anchor_i) > 1.4:
            if (
                self.chk_auto_capture.isChecked()
                and self._armed_for_auto
                and not self._peak_committed
                and self._peak_sample is not None
                and self._peak_sample.net1 >= thresh
            ):
                self._commit_sample(self._peak_sample, auto=True)
            self._sweep_anchor_i = i_val
            self._sweep_trace.clear()
            self._peak_sample = None
            self._peak_time = now
            self._armed_for_auto = False
            self._peak_committed = False

        self._sweep_trace.append((arm_val, a1))

        # Update peak-hold tracker
        if self._peak_sample is None or a1 > self._peak_sample.net1:
            self._peak_sample = sample
            self._peak_time = now
            if a1 >= thresh:
                self._armed_for_auto = True
                self._peak_committed = False

        if self._peak_sample is not None and self._peak_sample.net1 >= thresh:
            d_pk = self._compute_d(self._peak_sample.prism_deg, self._peak_sample.arm_deg)
            if self.chk_auto_capture.isChecked() and self._armed_for_auto and not self._peak_committed:
                passed_peak = a1 < 0.62 * self._peak_sample.net1
                steady_dwell = (now - self._peak_time) >= 0.90 and abs(arm_val - self._peak_sample.arm_deg) <= 0.85
                cooldown_ok = (now - self._last_auto_commit_time) >= 0.80
                if cooldown_ok and (passed_peak or steady_dwell):
                    committed = self._commit_sample(self._peak_sample, auto=True)
                    self._peak_committed = True
                    self._armed_for_auto = False
                    if committed:
                        self._last_auto_commit_time = now

            prefix = "Auto-saved" if self._peak_committed else "Peak"
            self.lbl_peak_readout.setText(
                f"{prefix} A1={self._peak_sample.net1}  @  i={self._peak_sample.prism_deg:.2f}°, d={d_pk:.2f}°"
            )
            self.lbl_peak_readout.setStyleSheet(badge_style("ok"))
        else:
            self.lbl_peak_readout.setText(f"Live i={i_val:.2f}°  φ={arm_val:.2f}°  A1={a1}")
            self.lbl_peak_readout.setStyleSheet(badge_style("info" if a1 > 35 else "muted"))

        d_live = self._compute_d(i_val, arm_val)
        self.ser_live_cursor.replace([QPointF(i_val, d_live)])
        self.ser_live_cursor.setColor(QColor(ACCENT_EMERALD if a1 >= thresh else "#D97706"))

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
        target = self._peak_sample if self._peak_sample is not None else self._last_sample
        if target is None:
            QMessageBox.information(
                self, "No telemetry yet", "Connect the Arduino USB or enable Demo Sim in the left sidebar first."
            )
            return
        self._commit_sample(target, auto=False)

    def _commit_sample(self, sample: SensorSample, auto: bool) -> bool:
        # Ignore straight-through zeroing (< 10 deg) during hands-free auto-capture
        if auto and abs(sample.prism_deg) < 10.0:
            return False

        d_corr = self._compute_d(sample.prism_deg, sample.arm_deg)
        now_str = datetime.now().strftime("%H:%M:%S")

        if auto:
            for existing in self._rows:
                if abs(existing.i_deg - sample.prism_deg) < 1.3:
                    # Refine existing angle only if we found a noticeably stronger peak
                    if sample.net1 > existing.peak_a1 + 8:
                        existing.i_deg = round(sample.prism_deg, 2)
                        existing.arm_raw_deg = round(sample.arm_deg, 2)
                        existing.d_corr_deg = round(d_corr, 2)
                        existing.peak_a1 = sample.net1
                        existing.timestamp = now_str
                        self.beep_requested.emit()
                        self._recompute_all_rows_and_fit()
                        return True
                    return False

        row = Exp17Row(
            i_deg=round(sample.prism_deg, 2),
            arm_raw_deg=round(sample.arm_deg, 2),
            d_corr_deg=round(d_corr, 2),
            peak_a1=sample.net1,
            timestamp=now_str,
        )
        self._rows.append(row)
        self._rows.sort(key=lambda r: r.i_deg)
        self.beep_requested.emit()
        self._recompute_all_rows_and_fit()
        return True

    def _recompute_all_rows_and_fit(self) -> None:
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
            self.lbl_fit_meta.setText(f"R² = {self._fit.r_squared:.4f}  ({len(self._rows)} pts)")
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
            self.lbl_fit_meta.setText(f"{len(self._rows)} readings")
            self.lbl_fit_status.setText(
                self._fit.message or "Capture at least 2 readings at different angles i to fit Snell's Law."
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
            QMessageBox.information(self, "Nothing to export", "Capture at least one Experiment 17 reading first.")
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
        self.lbl_fit_status.setText(f"Saved CSV → {path}")

    def export_graph_png(self) -> None:
        default_name = f"exp17_graph_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        path, _ = QFileDialog.getSaveFileName(self, "Save Experiment 17 Graph PNG", default_name, "PNG Image (*.png)")
        if not path:
            return
        pixmap = self.view_d.grab()
        pixmap.save(path, "PNG")
        self.lbl_fit_status.setText(f"Saved print-ready PNG → {path}")
