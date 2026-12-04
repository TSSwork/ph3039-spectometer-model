"""Clean light-mode left Component Status & Live Telemetry Sidebar.

Uses flat stone-neutral sections separated by 1px hairlines (zero nested cards).
"""

from __future__ import annotations

import time
from typing import Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QButtonGroup,
    QCheckBox,
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from .serial_worker import MAG_CODE_MAP, SensorSample, list_serial_ports
from .theme import badge_style


class ComponentStatusSidebar(QFrame):
    """Live component diagnostics, rig controls, and collapsible raw serial stream."""

    connect_requested = Signal(str)
    disconnect_requested = Signal()
    demo_toggled = Signal(bool)
    command_requested = Signal(str)
    parallax_toggled = Signal(bool)

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setObjectName("SidebarPanel")
        self.setMinimumWidth(308)
        self.setMaximumWidth(352)

        self._connected = False
        self._demo_active = False
        self._raw_paused = False
        self._rate_window_start = time.monotonic()
        self._rate_window_pkts = 0

        outer = QVBoxLayout(self)
        outer.setContentsMargins(16, 14, 16, 14)
        outer.setSpacing(10)

        # Header
        hdr = QHBoxLayout()
        title = QLabel("Hardware Status")
        title.setObjectName("SidebarHeading")
        self.lbl_conn_badge = QLabel("Offline")
        self.lbl_conn_badge.setStyleSheet(badge_style("muted"))
        hdr.addWidget(title)
        hdr.addStretch()
        hdr.addWidget(self.lbl_conn_badge)
        outer.addLayout(hdr)
        outer.addWidget(self._divider())

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        inner = QWidget()
        inner.setObjectName("SidebarScrollContent")
        lay = QVBoxLayout(inner)
        lay.setContentsMargins(0, 2, 4, 4)
        lay.setSpacing(12)

        # 1. Connection
        lay.addWidget(self._section_label("Connection"))
        port_row = QHBoxLayout()
        port_row.setSpacing(6)
        self.cmb_port = QComboBox()
        self.btn_refresh = QPushButton("↻")
        self.btn_refresh.setFixedWidth(30)
        self.btn_refresh.setToolTip("Refresh USB serial ports")
        self.btn_refresh.clicked.connect(self.refresh_ports)
        port_row.addWidget(self.cmb_port, 1)
        port_row.addWidget(self.btn_refresh)
        lay.addLayout(port_row)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(6)
        self.btn_connect = QPushButton("Connect USB")
        self.btn_connect.setObjectName("PrimaryBtn")
        self.btn_connect.clicked.connect(self._on_connect_click)

        self.btn_demo = QPushButton("Demo Sim")
        self.btn_demo.setCheckable(True)
        self.btn_demo.setToolTip("Simulate a live BK7 glass prism (n = 1.515) without hardware")
        self.btn_demo.clicked.connect(self._on_demo_click)

        btn_row.addWidget(self.btn_connect, 1)
        btn_row.addWidget(self.btn_demo)
        lay.addLayout(btn_row)

        self.lbl_conn_detail = self._muted_lbl("Select /dev/ttyACM0 or enable Demo Sim")
        self.lbl_conn_detail.setWordWrap(True)
        lay.addWidget(self.lbl_conn_detail)

        lay.addWidget(self._divider())

        # 2. Magnetic Encoders
        lay.addWidget(self._section_label("Magnetic encoders (I2C)"))
        enc_grid = QGridLayout()
        enc_grid.setContentsMargins(0, 0, 0, 0)
        enc_grid.setHorizontalSpacing(8)
        enc_grid.setVerticalSpacing(7)

        enc_grid.addWidget(self._muted_lbl("Prism table  A0/A3"), 0, 0)
        self.lbl_prism_val = QLabel("0.00°")
        self.lbl_prism_val.setObjectName("MonoValue")
        self.lbl_prism_val.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.lbl_prism_badge = QLabel("Wait")
        self.lbl_prism_badge.setStyleSheet(badge_style("muted"))
        self.lbl_prism_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_prism_badge.setFixedWidth(56)
        enc_grid.addWidget(self.lbl_prism_val, 0, 1)
        enc_grid.addWidget(self.lbl_prism_badge, 0, 2)

        enc_grid.addWidget(self._muted_lbl("Detector arm  A4/A5"), 1, 0)
        self.lbl_arm_val = QLabel("0.00°")
        self.lbl_arm_val.setObjectName("MonoValue")
        self.lbl_arm_val.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.lbl_arm_badge = QLabel("Wait")
        self.lbl_arm_badge.setStyleSheet(badge_style("muted"))
        self.lbl_arm_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_arm_badge.setFixedWidth(56)
        enc_grid.addWidget(self.lbl_arm_val, 1, 1)
        enc_grid.addWidget(self.lbl_arm_badge, 1, 2)
        lay.addLayout(enc_grid)

        lay.addWidget(self._divider())

        # 3. Photodiodes
        lay.addWidget(self._section_label("Photodiodes (LM358 + BPW34)"))

        # Arm A1
        a1_row = QHBoxLayout()
        a1_row.addWidget(self._muted_lbl("Arm slit A1"))
        a1_row.addStretch()
        self.lbl_a1_val = QLabel("0")
        self.lbl_a1_val.setObjectName("MonoValue")
        self.lbl_a1_badge = QLabel("Idle")
        self.lbl_a1_badge.setStyleSheet(badge_style("muted"))
        a1_row.addWidget(self.lbl_a1_val)
        a1_row.addWidget(self.lbl_a1_badge)
        lay.addLayout(a1_row)

        self.bar_a1 = QProgressBar()
        self.bar_a1.setRange(0, 800)
        self.bar_a1.setTextVisible(False)
        lay.addWidget(self.bar_a1)
        self.lbl_a1_raw = self._muted_lbl("L=0  D=0  (0.00 V)")
        lay.addWidget(self.lbl_a1_raw)

        # Sensor R A2
        a2_row = QHBoxLayout()
        a2_row.addWidget(self._muted_lbl("Sensor R diffuser A2"))
        a2_row.addStretch()
        self.lbl_a2_val = QLabel("0")
        self.lbl_a2_val.setObjectName("MonoValue")
        self.lbl_a2_badge = QLabel("Idle")
        self.lbl_a2_badge.setStyleSheet(badge_style("muted"))
        a2_row.addWidget(self.lbl_a2_val)
        a2_row.addWidget(self.lbl_a2_badge)
        lay.addLayout(a2_row)

        self.bar_a2 = QProgressBar()
        self.bar_a2.setRange(0, 800)
        self.bar_a2.setTextVisible(False)
        self.bar_a2.setStyleSheet(
            "QProgressBar::chunk { background-color: #DC2626; border-radius: 3px; }"
        )
        lay.addWidget(self.bar_a2)
        self.lbl_a2_raw = self._muted_lbl("L=0  D=0  (0.00 V)")
        lay.addWidget(self.lbl_a2_raw)

        lay.addWidget(self._divider())

        # 4. Laser, Buzzer & Calibration
        lay.addWidget(self._section_label("Laser (D6) & calibration"))

        laser_row = QHBoxLayout()
        laser_row.setSpacing(5)
        self.laser_group = QButtonGroup(self)
        self.btn_l_auto = QPushButton("Auto sub")
        self.btn_l_on = QPushButton("Steady ON")
        self.btn_l_off = QPushButton("Off")
        for btn, cmd in ((self.btn_l_auto, "a"), (self.btn_l_on, "1"), (self.btn_l_off, "0")):
            btn.setObjectName("ModeToggle")
            btn.setCheckable(True)
            self.laser_group.addButton(btn)
            btn.clicked.connect(lambda _chk, ch=cmd: self.command_requested.emit(ch))
            laser_row.addWidget(btn)
        self.btn_l_auto.setChecked(True)
        lay.addLayout(laser_row)

        self.btn_zero = QPushButton("Zero prism && arm (z)")
        self.btn_zero.setObjectName("PrimaryBtn")
        self.btn_zero.clicked.connect(lambda: self.command_requested.emit("z"))
        lay.addWidget(self.btn_zero)

        sub_row = QHBoxLayout()
        sub_row.setSpacing(5)
        self.btn_flip_p = QPushButton("Flip i")
        self.btn_flip_a = QPushButton("Flip arm")
        self.btn_beep = QPushButton("Beep")
        self.btn_flip_p.setToolTip("Invert prism angle sign (r)")
        self.btn_flip_a.setToolTip("Invert detector arm angle sign (f)")
        self.btn_beep.setToolTip("Test D7 buzzer (b)")
        self.btn_flip_p.clicked.connect(lambda: self.command_requested.emit("r"))
        self.btn_flip_a.clicked.connect(lambda: self.command_requested.emit("f"))
        self.btn_beep.clicked.connect(lambda: self.command_requested.emit("b"))
        sub_row.addWidget(self.btn_flip_p)
        sub_row.addWidget(self.btn_flip_a)
        sub_row.addWidget(self.btn_beep)
        lay.addLayout(sub_row)

        self.chk_parallax = QCheckBox("Parallax correction (R = 96 mm)")
        self.chk_parallax.setChecked(True)
        self.chk_parallax.toggled.connect(self.parallax_toggled.emit)
        lay.addWidget(self.chk_parallax)

        lay.addWidget(self._divider())

        # 5. Raw Serial Stream
        r_hdr_row = QHBoxLayout()
        r_hdr_row.addWidget(self._section_label("Raw serial stream"))
        r_hdr_row.addStretch()
        self.btn_raw_pause = QPushButton("Pause")
        self.btn_raw_pause.setCheckable(True)
        self.btn_raw_pause.setObjectName("ModeToggle")
        self.btn_raw_pause.toggled.connect(self._on_raw_pause)
        self.btn_raw_clear = QPushButton("Clear")
        self.btn_raw_clear.setObjectName("ModeToggle")
        r_hdr_row.addWidget(self.btn_raw_pause)
        r_hdr_row.addWidget(self.btn_raw_clear)
        lay.addLayout(r_hdr_row)

        self.txt_raw = QPlainTextEdit()
        self.txt_raw.setObjectName("RawConsole")
        self.txt_raw.setReadOnly(True)
        self.txt_raw.setMaximumBlockCount(100)
        self.txt_raw.setMinimumHeight(96)
        self.txt_raw.setMaximumHeight(140)
        self.txt_raw.setPlaceholderText("Incoming DATA,... telemetry will appear here")
        self.btn_raw_clear.clicked.connect(self.txt_raw.clear)
        lay.addWidget(self.txt_raw)

        lay.addStretch()
        scroll.setWidget(inner)
        outer.addWidget(scroll, 1)

        self.refresh_ports()

    @staticmethod
    def _divider() -> QFrame:
        line = QFrame()
        line.setObjectName("SectionDivider")
        return line

    @staticmethod
    def _section_label(text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setObjectName("SectionHeading")
        return lbl

    @staticmethod
    def _muted_lbl(text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setObjectName("Muted")
        return lbl

    def refresh_ports(self) -> None:
        current = self.cmb_port.currentData()
        self.cmb_port.clear()
        ports = list_serial_ports()
        usb_ports = [p for p in ports if "ttyS" not in p[0]]
        shown = usb_ports if usb_ports else ports
        if not shown:
            self.cmb_port.addItem("No USB serial ports", "")
        else:
            for dev, label in shown:
                self.cmb_port.addItem(label, dev)
        if current:
            idx = self.cmb_port.findData(current)
            if idx >= 0:
                self.cmb_port.setCurrentIndex(idx)

    def _on_connect_click(self) -> None:
        if self._connected and not self._demo_active:
            self.disconnect_requested.emit()
            return
        port = self.cmb_port.currentData()
        if port:
            self.connect_requested.emit(port)

    def _on_demo_click(self, checked: bool) -> None:
        self._demo_active = checked
        self.demo_toggled.emit(checked)

    def _on_raw_pause(self, paused: bool) -> None:
        self._raw_paused = paused
        self.btn_raw_pause.setText("Resume" if paused else "Pause")

    def set_connection_state(self, connected: bool, message: str, is_demo: bool = False) -> None:
        self._connected = connected
        self._demo_active = is_demo and connected
        self.btn_demo.blockSignals(True)
        self.btn_demo.setChecked(self._demo_active)
        self.btn_demo.blockSignals(False)

        self.lbl_conn_detail.setText(message)
        if connected:
            self.btn_connect.setText("Disconnect" if not is_demo else "Connect USB")
            self.lbl_conn_badge.setText("Sim live" if is_demo else "USB live")
            self.lbl_conn_badge.setStyleSheet(badge_style("info" if is_demo else "ok"))
        else:
            self.btn_connect.setText("Connect USB")
            self.lbl_conn_badge.setText("Offline")
            self.lbl_conn_badge.setStyleSheet(badge_style("muted"))
            self.lbl_prism_badge.setText("Wait")
            self.lbl_prism_badge.setStyleSheet(badge_style("muted"))
            self.lbl_arm_badge.setText("Wait")
            self.lbl_arm_badge.setStyleSheet(badge_style("muted"))

    def append_raw_line(self, line: str) -> None:
        if not self._raw_paused:
            self.txt_raw.appendPlainText(line)

    def update_sample(self, sample: SensorSample) -> None:
        self._rate_window_pkts += 1
        now = time.monotonic()
        dt = now - self._rate_window_start
        if dt >= 1.0:
            hz = self._rate_window_pkts / dt
            tag = "Sim" if sample.source == "sim" else "USB"
            self.lbl_conn_badge.setText(f"{tag} {hz:.0f} Hz")
            self._rate_window_start = now
            self._rate_window_pkts = 0

        self.lbl_prism_val.setText(f"{sample.prism_deg:+.2f}°")
        self.lbl_arm_val.setText(f"{sample.arm_deg:+.2f}°")
        self._apply_mag_badge(self.lbl_prism_badge, sample.mag1)
        self._apply_mag_badge(self.lbl_arm_badge, sample.mag2)

        # Photodiode A1
        self.lbl_a1_val.setText(f"{sample.net1:+d}")
        self.bar_a1.setValue(max(0, min(800, sample.net1)))
        v1 = sample.lit1 * 5.0 / 1023.0
        self.lbl_a1_raw.setText(f"L={sample.lit1}  D={sample.dark1}  ({v1:.2f} V)")
        if sample.lit1 >= 735:
            self.lbl_a1_badge.setText("Saturated")
            self.lbl_a1_badge.setStyleSheet(badge_style("warn"))
        elif sample.net1 < -20:
            self.lbl_a1_badge.setText("Check pin 1–3")
            self.lbl_a1_badge.setStyleSheet(badge_style("err"))
        elif sample.net1 >= 120:
            self.lbl_a1_badge.setText("Beam hit")
            self.lbl_a1_badge.setStyleSheet(badge_style("ok"))
        else:
            self.lbl_a1_badge.setText("OK")
            self.lbl_a1_badge.setStyleSheet(badge_style("muted"))

        # Photodiode A2
        self.lbl_a2_val.setText(f"{sample.net2:+d}")
        self.bar_a2.setValue(max(0, min(800, sample.net2)))
        v2 = sample.lit2 * 5.0 / 1023.0
        self.lbl_a2_raw.setText(f"L={sample.lit2}  D={sample.dark2}  ({v2:.2f} V)")
        if sample.net2 < -20:
            self.lbl_a2_badge.setText("Check pin 5–7")
            self.lbl_a2_badge.setStyleSheet(badge_style("err"))
        elif sample.lit2 >= 735:
            self.lbl_a2_badge.setText("Saturated")
            self.lbl_a2_badge.setStyleSheet(badge_style("warn"))
        elif sample.net2 >= 180:
            self.lbl_a2_badge.setText("TIR high")
            self.lbl_a2_badge.setStyleSheet(badge_style("ok"))
        else:
            self.lbl_a2_badge.setText("OK")
            self.lbl_a2_badge.setStyleSheet(badge_style("muted"))

    @staticmethod
    def _apply_mag_badge(label: QLabel, code: int) -> None:
        tag, tip = MAG_CODE_MAP.get(code, ("ERR", "Unknown"))
        label.setText(tag)
        label.setToolTip(tip)
        if code == 4:
            label.setStyleSheet(badge_style("ok"))
        elif code in (2, 3):
            label.setStyleSheet(badge_style("warn"))
        else:
            label.setStyleSheet(badge_style("err"))
