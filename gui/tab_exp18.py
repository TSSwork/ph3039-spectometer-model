"""Experiment 18 Tab — Critical Angle (c) & Refractive Index (n) via Sensor R Intensity (Light UI)."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional

from PySide6.QtCharts import QLineSeries, QScatterSeries
from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QPen
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QDoubleSpinBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPushButton,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from .physics import (
    Exp17FitResult,
    Exp18AnalysisResult,
    PRISM_APEX_DEG,
    analyze_exp18_tir,
)
from .serial_worker import SensorSample
from .theme import (
    ACCENT_COBALT,
    ACCENT_EMERALD,
    ACCENT_LASER,
    ACCENT_VIOLET,
    FONT_MONO,
    TEXT_PRIMARY,
    badge_style,
    make_light_chart,
)


@dataclass
class Exp18Point:
    """Single recorded sweep sample for Experiment 18."""

    ms: int
    i_deg: float
    net2_a2: int
    net1_a1: int
    lit2: int
    dark2: int


class Experiment18Tab(QWidget):
    """Live Sensor R (A2) intensity sweep, -dI/di knee detector, Fresnel overlay, and table."""

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._recording = True
        self._points: List[Exp18Point] = []
        self._analysis: Exp18AnalysisResult = Exp18AnalysisResult(valid=False)
        self._exp17_fit: Optional[Exp17FitResult] = None
        self._sample_divider = 0

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(12)

        # 1. Unified Metrics Ribbon
        ribbon = QFrame()
        ribbon.setObjectName("MetricRibbon")
        r_lay = QHBoxLayout(ribbon)
        r_lay.setContentsMargins(16, 11, 16, 11)
        r_lay.setSpacing(0)

        self.lbl_ic = self._add_metric_cell(r_lay, "Critical incidence (i_c)", "—", TEXT_PRIMARY, first=True)
        self.lbl_c = self._add_metric_cell(r_lay, "Critical angle (c)", "—", TEXT_PRIMARY)
        self.lbl_osr = self._add_metric_cell(r_lay, "Handbook OŜR (2c)", "—", TEXT_PRIMARY)
        self.lbl_n18 = self._add_metric_cell(r_lay, "Refractive index (n₁₈)", "—", ACCENT_COBALT)
        self.lbl_xcheck = self._add_metric_cell(r_lay, "Agreement vs Exp 17", "Pending", TEXT_PRIMARY)
        root.addWidget(ribbon)

        # 2. Compact Controls Strip
        toolbar = QFrame()
        toolbar.setObjectName("ToolbarStrip")
        c_lay = QHBoxLayout(toolbar)
        c_lay.setContentsMargins(12, 9, 12, 9)
        c_lay.setSpacing(8)

        self.btn_record = QPushButton("Pause sweep")
        self.btn_record.setObjectName("PrimaryBtn")
        self.btn_record.clicked.connect(self._toggle_recording)

        self.btn_clear = QPushButton("Clear sweep")
        self.btn_clear.setObjectName("GhostDangerBtn")
        self.btn_clear.clicked.connect(self.clear_sweep)

        self.chk_manual_ic = QCheckBox("Manual i_c cursor:")
        self.chk_manual_ic.setToolTip(
            "Override auto -dI/di detector and position the critical-angle knee cursor manually"
        )
        self.chk_manual_ic.toggled.connect(self._on_manual_toggle)

        self.spn_manual_ic = QDoubleSpinBox()
        self.spn_manual_ic.setRange(5.0, 65.0)
        self.spn_manual_ic.setSingleStep(0.1)
        self.spn_manual_ic.setDecimals(2)
        self.spn_manual_ic.setValue(29.0)
        self.spn_manual_ic.setSuffix("°")
        self.spn_manual_ic.setEnabled(False)
        self.spn_manual_ic.valueChanged.connect(lambda _v: self._reanalyze_and_refresh())

        self.lbl_sweep_badge = QLabel("Recording (0 pts)")
        self.lbl_sweep_badge.setStyleSheet(badge_style("ok"))

        self.btn_export_csv = QPushButton("Export CSV")
        self.btn_export_csv.clicked.connect(self.export_csv)
        self.btn_export_png = QPushButton("Save graph PNG")
        self.btn_export_png.clicked.connect(self.export_graph_png)

        c_lay.addWidget(self.btn_record)
        c_lay.addWidget(self.btn_clear)
        c_lay.addSpacing(8)
        c_lay.addWidget(self.chk_manual_ic)
        c_lay.addWidget(self.spn_manual_ic)
        c_lay.addStretch()
        c_lay.addWidget(self.lbl_sweep_badge)
        c_lay.addWidget(self.btn_export_csv)
        c_lay.addWidget(self.btn_export_png)
        root.addWidget(toolbar)

        # 3. Main Vertical Splitter: Print-ready Light TIR Graphs + Binned Table
        v_split = QSplitter(Qt.Orientation.Vertical)
        v_split.setChildrenCollapsible(False)
        v_split.setHandleWidth(8)

        charts_split = QSplitter(Qt.Orientation.Horizontal)
        charts_split.setChildrenCollapsible(False)
        charts_split.setHandleWidth(10)

        # Left Chart: Sensor R Intensity (A2) vs Prism Incidence Angle (i)
        self.chart_tir, self.view_tir, self.ax_tir_x, self.ax_tir_y = make_light_chart(
            "Sensor R intensity (A2, A4 diffuser) vs incidence (i)",
            "Prism incidence angle i (°)  [← TIR | Refraction →]",
            "Sensor R intensity A2 (net ADC)",
        )
        self.ax_tir_x.setRange(12.0, 52.0)
        self.ax_tir_y.setRange(0.0, 550.0)

        self.ser_raw = QScatterSeries()
        self.ser_raw.setName("Raw A2")
        self.ser_raw.setMarkerSize(5.0)
        self.ser_raw.setColor(QColor("#93C5FD"))
        self.ser_raw.setBorderColor(QColor("#60A5FA"))

        self.ser_smooth = QLineSeries()
        self.ser_smooth.setName("Smoothed")
        self.ser_smooth.setPen(QPen(QColor(ACCENT_COBALT), 2.4))

        self.ser_fresnel = QLineSeries()
        self.ser_fresnel.setName("Fresnel R(i)")
        self.ser_fresnel.setPen(QPen(QColor(ACCENT_EMERALD), 1.8, Qt.PenStyle.DashLine))

        self.ser_ic_line = QLineSeries()
        self.ser_ic_line.setName("Knee i_c")
        self.ser_ic_line.setPen(QPen(QColor(ACCENT_LASER), 1.9, Qt.PenStyle.DotLine))

        self.ser_live_dot = QScatterSeries()
        self.ser_live_dot.setName("Live")
        self.ser_live_dot.setMarkerSize(9.5)
        self.ser_live_dot.setColor(QColor("#D97706"))
        self.ser_live_dot.setBorderColor(QColor("#FFFFFF"))

        for ser in (self.ser_raw, self.ser_smooth, self.ser_fresnel, self.ser_ic_line, self.ser_live_dot):
            self.chart_tir.addSeries(ser)
            ser.attachAxis(self.ax_tir_x)
            ser.attachAxis(self.ax_tir_y)

        # Right Chart: Transition Edge Detector (-dI/di)
        self.chart_der, self.view_der, self.ax_der_x, self.ax_der_y = make_light_chart(
            "TIR transition slope (-dI/di vs i)",
            "Prism incidence angle i (°)",
            "Drop slope -dI/di (ADC/°)",
        )
        self.ax_der_x.setRange(12.0, 52.0)
        self.ax_der_y.setRange(0.0, 100.0)

        self.ser_slope = QLineSeries()
        self.ser_slope.setName("-dI/di (peak = i_c)")
        self.ser_slope.setPen(QPen(QColor(ACCENT_VIOLET), 2.1))

        self.ser_slope_peak = QScatterSeries()
        self.ser_slope_peak.setName("Detected i_c")
        self.ser_slope_peak.setMarkerSize(10.5)
        self.ser_slope_peak.setColor(QColor(ACCENT_LASER))
        self.ser_slope_peak.setBorderColor(QColor("#FFFFFF"))

        for ser in (self.ser_slope, self.ser_slope_peak):
            self.chart_der.addSeries(ser)
            ser.attachAxis(self.ax_der_x)
            ser.attachAxis(self.ax_der_y)

        charts_split.addWidget(self.view_tir)
        charts_split.addWidget(self.view_der)
        charts_split.setSizes([630, 390])
        v_split.addWidget(charts_split)

        # Bottom Table Section (flat)
        tbl_wrap = QWidget()
        t_lay = QVBoxLayout(tbl_wrap)
        t_lay.setContentsMargins(0, 4, 0, 0)
        t_lay.setSpacing(6)

        t_hdr = QHBoxLayout()
        t_title = QLabel("Angle vs intensity profile (binned)")
        t_title.setObjectName("SectionHeading")
        self.lbl_status_note = QLabel(
            "Rotate prism slowly from ~48° down to ~15° so Sensor R crosses the TIR knee."
        )
        self.lbl_status_note.setObjectName("Muted")
        t_hdr.addWidget(t_title)
        t_hdr.addSpacing(10)
        t_hdr.addWidget(self.lbl_status_note, 1)
        t_lay.addLayout(t_hdr)

        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(
            [
                "#",
                "Incidence i (°)",
                "Sensor R A2 (ADC)",
                "Normalized (%)",
                "Slope -dI/di",
                "Optical regime",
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
        v_split.setSizes([425, 215])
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
        lay.setContentsMargins(0 if first else 14, 0, 12, 0)
        lay.setSpacing(2)

        lbl_t = QLabel(label)
        lbl_t.setObjectName("Muted")
        lbl_v = QLabel(initial)
        lbl_v.setStyleSheet(
            f"color: {value_color}; font-family: {FONT_MONO}; font-size: 15px; font-weight: 600; background: transparent;"
        )
        lay.addWidget(lbl_t)
        lay.addWidget(lbl_v)
        parent_layout.addWidget(cell, 1)
        return lbl_v

    def set_exp17_fit(self, fit: Exp17FitResult) -> None:
        self._exp17_fit = fit
        self._update_crosscheck()

    def _toggle_recording(self) -> None:
        self._recording = not self._recording
        self.btn_record.setText("Pause sweep" if self._recording else "Resume sweep")
        self._update_sweep_badge()

    def _update_sweep_badge(self) -> None:
        if self._recording:
            self.lbl_sweep_badge.setText(f"Recording ({len(self._points)} pts)")
            self.lbl_sweep_badge.setStyleSheet(badge_style("ok"))
        else:
            self.lbl_sweep_badge.setText(f"Paused ({len(self._points)} pts)")
            self.lbl_sweep_badge.setStyleSheet(badge_style("warn"))

    def _on_manual_toggle(self, checked: bool) -> None:
        self.spn_manual_ic.setEnabled(checked)
        if checked and self._analysis.valid:
            self.spn_manual_ic.blockSignals(True)
            self.spn_manual_ic.setValue(round(self._analysis.i_c_deg, 2))
            self.spn_manual_ic.blockSignals(False)
        self._reanalyze_and_refresh()

    def clear_sweep(self) -> None:
        self._points.clear()
        self._analysis = Exp18AnalysisResult(valid=False)
        self.ser_raw.clear()
        self.ser_smooth.clear()
        self.ser_fresnel.clear()
        self.ser_ic_line.clear()
        self.ser_slope.clear()
        self.ser_slope_peak.clear()
        self.table.setRowCount(0)
        self.lbl_ic.setText("—")
        self.lbl_c.setText("—")
        self.lbl_osr.setText("—")
        self.lbl_n18.setText("—")
        self.lbl_status_note.setText("Sweep cleared. Rotate prism slowly across 15°–50°.")
        self._update_sweep_badge()
        self._update_crosscheck()

    def on_sample(self, sample: SensorSample) -> None:
        self.ser_live_dot.replace([QPointF(sample.prism_deg, float(sample.net2))])
        if not self._recording:
            return

        if len(self._points) >= 1500:
            self._points.pop(0)
        self._points.append(
            Exp18Point(
                ms=sample.ms,
                i_deg=sample.prism_deg,
                net2_a2=sample.net2,
                net1_a1=sample.net1,
                lit2=sample.lit2,
                dark2=sample.dark2,
            )
        )
        self._update_sweep_badge()

        self._sample_divider += 1
        if self._sample_divider >= 3 or len(self._points) < 25:
            self._sample_divider = 0
            self._reanalyze_and_refresh()

    def _reanalyze_and_refresh(self) -> None:
        if not self._points:
            return

        step = max(1, len(self._points) // 400)
        raw_pts = [QPointF(p.i_deg, float(p.net2_a2)) for p in self._points[::step]]
        self.ser_raw.replace(raw_pts)

        manual_val = self.spn_manual_ic.value() if self.chk_manual_ic.isChecked() else None
        res = analyze_exp18_tir(
            [p.i_deg for p in self._points],
            [p.net2_a2 for p in self._points],
            manual_ic_deg=manual_val,
        )
        self._analysis = res

        xs_all = [p.i_deg for p in self._points]
        ys_all = [float(p.net2_a2) for p in self._points]
        xmin, xmax = min(xs_all), max(xs_all)
        pad_x = max(2.0, 0.08 * (xmax - xmin))
        ymin = min(0.0, min(ys_all) - 15.0)
        ymax = max(160.0, max(ys_all) * 1.15)
        self.ax_tir_x.setRange(xmin - pad_x, xmax + pad_x)
        self.ax_tir_y.setRange(ymin, ymax)

        if res.binned_i:
            self.ser_smooth.replace([QPointF(x, y) for x, y in zip(res.binned_i, res.binned_intensity)])
            self.ser_slope.replace([QPointF(x, s) for x, s in zip(res.binned_i, res.binned_slope)])
            self.ax_der_x.setRange(xmin - pad_x, xmax + pad_x)
            max_slope = max(res.binned_slope) if res.binned_slope else 10.0
            self.ax_der_y.setRange(0.0, max(15.0, max_slope * 1.22))
        else:
            self.ser_smooth.clear()
            self.ser_slope.clear()

        if res.valid:
            self.ser_fresnel.replace([QPointF(x, y) for x, y in zip(res.fresnel_curve_i, res.fresnel_curve_y)])
            self.ser_ic_line.replace([QPointF(res.i_c_deg, ymin), QPointF(res.i_c_deg, ymax)])
            if res.binned_i and res.binned_slope:
                nearest = min(range(len(res.binned_i)), key=lambda idx: abs(res.binned_i[idx] - res.i_c_deg))
                self.ser_slope_peak.replace([QPointF(res.i_c_deg, res.binned_slope[nearest])])

            self.lbl_ic.setText(f"{res.i_c_deg:.2f}° ± {res.i_c_err:.2f}°")
            self.lbl_c.setText(f"{res.c_deg:.2f}°")
            self.lbl_osr.setText(f"{res.osr_deg:.2f}°")
            self.lbl_n18.setText(f"{res.n_crit:.4f} ± {res.n_err:.4f}")
            self.lbl_status_note.setText(res.message)
        else:
            self.ser_fresnel.clear()
            self.ser_ic_line.clear()
            self.ser_slope_peak.clear()
            self.lbl_ic.setText("—")
            self.lbl_c.setText("—")
            self.lbl_osr.setText("—")
            self.lbl_n18.setText("—")
            self.lbl_status_note.setText(res.message)

        self._refresh_binned_table(res)
        self._update_crosscheck()

    def _refresh_binned_table(self, res: Exp18AnalysisResult) -> None:
        if not res.binned_i:
            self.table.setRowCount(0)
            return
        stride = max(1, len(res.binned_i) // 32)
        indices = list(range(0, len(res.binned_i), stride))
        span = max(1.0, res.plateau_high - res.baseline_low)

        self.table.setRowCount(len(indices))
        for row_num, idx in enumerate(indices):
            ang = res.binned_i[idx]
            inten = res.binned_intensity[idx]
            slp = res.binned_slope[idx]
            norm_pct = max(0.0, min(100.0, 100.0 * (inten - res.baseline_low) / span))
            if res.valid:
                if abs(ang - res.i_c_deg) <= max(0.8, res.i_c_err):
                    regime = "Critical knee (i_c)"
                elif ang < res.i_c_deg:
                    regime = "Total internal reflection"
                else:
                    regime = "Refraction / partial R"
            else:
                regime = "Sweeping"

            vals = [
                str(row_num + 1),
                f"{ang:.2f}",
                f"{inten:.1f}",
                f"{norm_pct:.1f}%",
                f"{slp:.1f}",
                regime,
            ]
            for col, text in enumerate(vals):
                item = QTableWidgetItem(text)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if col == 5 and "Critical" in regime:
                    item.setForeground(QColor(ACCENT_LASER))
                elif col == 5 and "Total" in regime:
                    item.setForeground(QColor(ACCENT_EMERALD))
                self.table.setItem(row_num, col, item)

    def _update_crosscheck(self) -> None:
        if self._analysis.valid and self._exp17_fit is not None and self._exp17_fit.valid:
            diff = self._analysis.n_crit - self._exp17_fit.n_fit
            pct = 100.0 * abs(diff) / self._exp17_fit.n_fit
            self.lbl_xcheck.setText(f"Δn={diff:+.4f} ({pct:.2f}%)")
        elif self._analysis.valid:
            self.lbl_xcheck.setText("Run Exp 17")
        else:
            self.lbl_xcheck.setText("Pending")

    def export_csv(self) -> None:
        if not self._points:
            QMessageBox.information(self, "Nothing to export", "Record a Sensor R sweep first.")
            return
        default_name = f"exp18_critical_angle_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        path, _ = QFileDialog.getSaveFileName(self, "Export Experiment 18 CSV", default_name, "CSV Files (*.csv)")
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["# PH 3039 Experiment 18 — Critical Angle & Refractive Index (Sensor R / A4 Diffuser)"])
            w.writerow([f"# Prism Apex A = {PRISM_APEX_DEG:.2f} deg", f"Samples = {len(self._points)}"])
            if self._analysis.valid:
                w.writerow(
                    [
                        f"# i_c = {self._analysis.i_c_deg:.3f} +/- {self._analysis.i_c_err:.3f} deg",
                        f"c = {self._analysis.c_deg:.3f} deg",
                        f"OSR = 2c = {self._analysis.osr_deg:.3f} deg",
                        f"n = {self._analysis.n_crit:.5f} +/- {self._analysis.n_err:.5f}",
                    ]
                )
            w.writerow(["index", "ms", "i_deg", "sensr_a2_net", "arm_a1_net", "lit2", "dark2"])
            for idx, p in enumerate(self._points, start=1):
                w.writerow([idx, p.ms, f"{p.i_deg:.2f}", p.net2_a2, p.net1_a1, p.lit2, p.dark2])
        self.lbl_status_note.setText(f"Saved CSV → {path}")

    def export_graph_png(self) -> None:
        default_name = f"exp18_tir_graph_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        path, _ = QFileDialog.getSaveFileName(self, "Save Experiment 18 Graph PNG", default_name, "PNG Image (*.png)")
        if not path:
            return
        pixmap = self.view_tir.grab()
        pixmap.save(path, "PNG")
        self.lbl_status_note.setText(f"Saved print-ready PNG → {path}")
