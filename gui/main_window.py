"""Main Qt6 window assembling the clean light-mode workspace: stone sidebar + white Exp 17 / 18 canvas."""

from __future__ import annotations

from typing import Optional, Union

from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from .serial_worker import SensorSample, SerialWorker, SimulatedWorker
from .sidebar import ComponentStatusSidebar
from .tab_exp17 import Experiment17Tab
from .tab_exp18 import Experiment18Tab
from .theme import APP_STYLESHEET, badge_style


class SpectrometerMainWindow(QMainWindow):
    """PH 3039 LEGO Mini-Spectrometer Live Acquisition & Analysis Studio."""

    def __init__(self, initial_port: Optional[str] = None, start_demo: bool = False) -> None:
        super().__init__()
        self.setWindowTitle("PH 3039 Mini-Spectrometer Studio — Experiments 17 & 18")
        self.resize(1380, 850)
        self.setMinimumSize(1060, 680)
        self.setStyleSheet(APP_STYLESHEET)

        self._worker: Optional[Union[SerialWorker, SimulatedWorker]] = None

        central = QWidget()
        self.setCentralWidget(central)
        main_row = QHBoxLayout(central)
        main_row.setContentsMargins(0, 0, 0, 0)
        main_row.setSpacing(0)

        # Left Panel: Quiet stone-neutral sidebar separated by 1px hairline
        self.sidebar = ComponentStatusSidebar()
        main_row.addWidget(self.sidebar)

        # Right Workspace: Pure white canvas with clean segmented top switcher
        workspace = QWidget()
        right_col = QVBoxLayout(workspace)
        right_col.setContentsMargins(20, 14, 20, 16)
        right_col.setSpacing(12)

        top_bar = QHBoxLayout()
        top_bar.setSpacing(12)

        seg_track = QFrame()
        seg_track.setObjectName("SegmentedTrack")
        seg_lay = QHBoxLayout(seg_track)
        seg_lay.setContentsMargins(3, 3, 3, 3)
        seg_lay.setSpacing(3)

        self.btn_tab17 = QPushButton("Experiment 17 · Minimum Deviation (D)")
        self.btn_tab17.setObjectName("TabPill")
        self.btn_tab17.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_tab17.clicked.connect(lambda: self.select_tab(0))

        self.btn_tab18 = QPushButton("Experiment 18 · Critical Angle && Refractive Index (n)")
        self.btn_tab18.setObjectName("TabPill")
        self.btn_tab18.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_tab18.clicked.connect(lambda: self.select_tab(1))

        seg_lay.addWidget(self.btn_tab17)
        seg_lay.addWidget(self.btn_tab18)

        self.lbl_rig_tag = QLabel("Manual USB · A = 60.0° · R = 96 mm")
        self.lbl_rig_tag.setStyleSheet(badge_style("muted"))

        top_bar.addWidget(seg_track)
        top_bar.addStretch()
        top_bar.addWidget(self.lbl_rig_tag)
        right_col.addLayout(top_bar)

        self.stack = QStackedWidget()
        self.tab17 = Experiment17Tab()
        self.tab18 = Experiment18Tab()
        self.stack.addWidget(self.tab17)
        self.stack.addWidget(self.tab18)
        right_col.addWidget(self.stack, 1)

        main_row.addWidget(workspace, 1)

        # Wire signals
        self.sidebar.connect_requested.connect(self.connect_serial)
        self.sidebar.disconnect_requested.connect(self.stop_worker)
        self.sidebar.demo_toggled.connect(self.toggle_demo)
        self.sidebar.command_requested.connect(self.send_rig_command)
        self.sidebar.parallax_toggled.connect(self.tab17.set_parallax_enabled)

        self.tab17.fit_updated.connect(self.tab18.set_exp17_fit)
        self.tab17.beep_requested.connect(lambda: self.send_rig_command("b"))

        self._sc_capture = QShortcut(QKeySequence(Qt.Key.Key_Space), self)
        self._sc_capture.activated.connect(self._on_space_shortcut)

        self.select_tab(0)

        if start_demo:
            self.toggle_demo(True)
        elif initial_port:
            self.connect_serial(initial_port)

    def select_tab(self, index: int) -> None:
        self.stack.setCurrentIndex(index)
        for idx, btn in ((0, self.btn_tab17), (1, self.btn_tab18)):
            btn.setProperty("active", idx == index)
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        if isinstance(self._worker, SimulatedWorker):
            self._worker.set_demo_mode("exp17" if index == 0 else "exp18")

    def _on_space_shortcut(self) -> None:
        if self.stack.currentIndex() == 0:
            self.tab17.capture_current_peak()

    def stop_worker(self) -> None:
        if self._worker is not None:
            self._worker.stop()
            self._worker.wait(1500)
            self._worker.deleteLater()
            self._worker = None
        self.sidebar.set_connection_state(False, "Disconnected", is_demo=False)

    def connect_serial(self, port: str) -> None:
        self.stop_worker()
        worker = SerialWorker(port=port, baudrate=115200, parent=self)
        self._attach_worker(worker, is_demo=False)
        worker.start()

    def toggle_demo(self, enabled: bool) -> None:
        self.stop_worker()
        if not enabled:
            return
        worker = SimulatedWorker(n_glass=1.515, parent=self)
        worker.set_demo_mode("exp17" if self.stack.currentIndex() == 0 else "exp18")
        self._attach_worker(worker, is_demo=True)
        worker.start()

    def _attach_worker(self, worker: Union[SerialWorker, SimulatedWorker], is_demo: bool) -> None:
        self._worker = worker
        worker.sample_received.connect(self._on_sample)
        worker.raw_line_received.connect(self.sidebar.append_raw_line)
        worker.status_changed.connect(
            lambda ok, msg, demo=is_demo: self.sidebar.set_connection_state(ok, msg, is_demo=demo)
        )
        worker.error_occurred.connect(self._on_worker_error)

    def _on_sample(self, sample: SensorSample) -> None:
        self.sidebar.update_sample(sample)
        self.tab17.on_sample(sample)
        self.tab18.on_sample(sample)

    def _on_worker_error(self, msg: str) -> None:
        self.sidebar.append_raw_line(f"[ERROR] {msg}")
        QMessageBox.warning(self, "Serial Connection Error", msg)

    def send_rig_command(self, cmd: str) -> None:
        if self._worker is not None:
            self._worker.send_command(cmd)

    def closeEvent(self, event) -> None:  # noqa: N802
        self.stop_worker()
        super().closeEvent(event)
