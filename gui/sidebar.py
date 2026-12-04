"""Left Component Status & Live Raw Telemetry Sidebar (matches wireframe)."""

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
    """Live component diagnostics, rig controls, and raw serial console."""

    connect_requested = Signal(str)
    disconnect_requested = Signal()
    demo_toggled = Signal(bool)
    command_requested = Signal(str)
    parallax_toggled = Signal(bool)

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setObjectName("SidebarPanel")
        self.setMinimumWidth(315)
        self.setMaximumWidth(370)

        self._connected = False
        self._demo_active = False
        self._raw_paused = False
        self._pkt_count = 0
        self._rate_window_start = time.monotonic()
        self._rate_window_pkts = 0

        outer = QVBoxLayout(self)
        outer.setContentsMargins(10, 10, 10, 10)
        outer.setSpacing(8)

        # Header
        hdr = QHBoxLayout()
        title = QLabel("COMPONENT STATUS")
        title.setObjectName("SectionTitle")
        self.lbl_conn_badge = QLabel("OFFLINE")
        self.lbl_conn_badge.setStyleSheet(badge_style("muted"))
        hdr.addWidget(title)
        hdr.addStretch()
        hdr.addWidget(self.lbl_conn_badge)
        outer.addLayout(hdr)

        # Scroll area so smaller laptops never clip cards
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        inner = QWidget()
        inner.setStyleSheet("background: transparent;")
        lay = QVBoxLayout(inner)
        lay.setContentsMargins(0, 0, 2, 0)
        lay.setSpacing(8)

        # 1. USB Connection Card
        conn_card = self._make_card()
        c_lay = QVBoxLayout(conn_card)
        c_lay.setContentsMargins(9, 9, 9, 9)
        c_lay.setSpacing(6)

        port_row = QHBoxLayout()
        self.cmb_port = QComboBox()
        self.btn_refresh = QPushButton("↻")
        self.btn_refresh.setFixedWidth(32)
        self.btn_refresh.setToolTip("Refresh USB serial ports")
        self.btn_refresh.clicked.connect(self.refresh_ports)
        port_row.addWidget(self.cmb_port, 1)
        port_row.addWidget(self.btn_refresh)
        c_lay.addLayout(port_row)

        btn_row = QHBoxLayout()
        self.btn_connect = QPushButton("Connect USB")
        self.btn_connect.setObjectName("PrimaryBtn")
        self.btn_connect.clicked.connect(self._on_connect_click)

        self.btn_demo = QPushButton("Demo Sim")
        self.btn_demo.setCheckable(True)
        self.btn_demo.setToolTip("Run virtual BK7 (n=1.515) spectrometer without hardware")
        self.btn_demo.clicked.connect(self._on_demo_click)

        btn_row.addWidget(self.btn_connect, 1)
        btn_row.addWidget(self.btn_demo)
        c_lay.addLayout(btn_row)

        self.lbl_conn_detail = QLabel("Select /dev/ttyACM0 or click Demo Sim")
        self.lbl_conn_detail.setObjectName("Muted")
        self.lbl_conn_detail.setWordWrap(True)
        c_lay.addWidget(self.lbl_conn_detail)
        lay.addWidget(conn_card)

        # 2. Encoders Card (AS5600 Prism & Arm)
        enc_card = self._make_card()
        e_lay = QGridLayout(enc_card)
        e_lay.setContentsMargins(9, 9, 9, 9)
        e_lay.setHorizontalSpacing(8)
        e_lay.setVerticalSpacing(5)

        e_hdr = QLabel("MAGNETIC ENCODERS (DUAL I2C)")
        e_hdr.setObjectName("SectionTitle")
        e_lay.addWidget(e_hdr, 0, 0, 1, 3)

        # Prism row
        e_lay.addWidget(self._muted_lbl("Prism Table (A0/A3)"), 1, 0)
        self.lbl_prism_val = QLabel("0.00°")
        self.lbl_prism_val.setObjectName("BigValue")
        self.lbl_prism_val.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.lbl_prism_badge = QLabel("WAIT")
        self.lbl_prism_badge.setStyleSheet(badge_style("muted"))
        self.lbl_prism_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_prism_badge.setFixedWidth(56)
        e_lay.addWidget(self.lbl_prism_val, 1, 1)
        e_lay.addWidget(self.lbl_prism_badge, 1, 2)

        # Arm row
        e_lay.addWidget(self._muted_lbl("Detector Arm (A4/A5)"), 2, 0)
        self.lbl_arm_val = QLabel("0.00°")
        self.lbl_arm_val.setObjectName("BigValue")
        self.lbl_arm_val.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.lbl_arm_badge = QLabel("WAIT")
        self.lbl_arm_badge.setStyleSheet(badge_style("muted"))
        self.lbl_arm_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_arm_badge.setFixedWidth(56)
        e_lay.addWidget(self.lbl_arm_val, 2, 1)
        e_lay.addWidget(self.lbl_arm_badge, 2, 2)

        lay.addWidget(enc_card)

        # 3. Photodiodes Card (BPW34 A1 & A2)
        ph_card = self._make_card()
        p_lay = QVBoxLayout(ph_card)
        p_lay.setContentsMargins(9, 9, 9, 9)
        p_lay.setSpacing(6)

        p_hdr = QLabel("PHOTODIODES (LM358 + 2× BPW34)")
        p_hdr.setObjectName("SectionTitle")
        p_lay.addWidget(p_hdr)

        # Arm A1
        a1_row = QHBoxLayout()
        a1_row.addWidget(self._muted_lbl("Arm Slit A1 (Exp 17)"))
        a1_row.addStretch()
        self.lbl_a1_val = QLabel("0")
        self.lbl_a1_val.setStyleSheet("font-family: monospace; font-weight: 700; font-size: 14px;")
        self.lbl_a1_badge = QLabel("IDLE")
        self.lbl_a1_badge.setStyleSheet(badge_style("muted"))
        a1_row.addWidget(self.lbl_a1_val)
        a1_row.addWidget(self.lbl_a1_badge)
        p_lay.addLayout(a1_row)

        self.bar_a1 = QProgressBar()
        self.bar_a1.setRange(0, 800)
        self.bar_a1.setTextVisible(False)
        p_lay.addWidget(self.bar_a1)
        self.lbl_a1_raw = self._muted_lbl("L=0  D=0  (0.00 V)")
        p_lay.addWidget(self.lbl_a1_raw)

        # Sensor R A2
        a2_row = QHBoxLayout()
        a2_row.addWidget(self._muted_lbl("Sensor R A2 (Exp 18)"))
        a2_row.addStretch()
        self.lbl_a2_val = QLabel("0")
        self.lbl_a2_val.setStyleSheet("font-family: monospace; font-weight: 700; font-size: 14px;")
        self.lbl_a2_badge = QLabel("IDLE")
        self.lbl_a2_badge.setStyleSheet(badge_style("muted"))
        a2_row.addWidget(self.lbl_a2_val)
        a2_row.addWidget(self.lbl_a2_badge)
        p_lay.addLayout(a2_row)

        self.bar_a2 = QProgressBar()
        self.bar_a2.setRange(0, 800)
        self.bar_a2.setTextVisible(False)
        self.bar_a2.setStyleSheet(
            "QProgressBar::chunk { background-color: #f59e0b; border-radius: 3px; }"
        )
        p_lay.addWidget(self.bar_a2)
        self.lbl_a2_raw = self._muted_lbl("L=0  D=0  (0.00 V)")
        p_lay.addWidget(self.lbl_a2_raw)
        lay.addWidget(ph_card)

        # 4. Laser (D6), Buzzer (D7) & Calibration Card
        ctrl_card = self._make_card()
        k_lay = QVBoxLayout(ctrl_card)
        k_lay.setContentsMargins(9, 9, 9, 9)
        k_lay.setSpacing(6)

        k_hdr = QLabel("LASER (D6), BUZZER (D7) & ZERO")
        k_hdr.setObjectName("SectionTitle")
        k_lay.addWidget(k_hdr)

        laser_row = QHBoxLayout()
        self.laser_group = QButtonGroup(self)
        self.btn_l_auto = QPushButton("Auto Sub (a)")
        self.btn_l_on = QPushButton("Steady ON (1)")
        self.btn_l_off = QPushButton("OFF (0)")
        for btn, cmd in ((self.btn_l_auto, "a"), (self.btn_l_on, "1"), (self.btn_l_off, "0")):
            btn.setObjectName("ModeToggle")
            btn.setCheckable(True)
            self.laser_group.addButton(btn)
            btn.clicked.connect(lambda _chk, ch=cmd: self.command_requested.emit(ch))
            laser_row.addWidget(btn)
        self.btn_l_auto.setChecked(True)
        k_lay.addLayout(laser_row)

        self.btn_zero = QPushButton("Zero Prism & Arm (z)")
        self.btn_zero.setObjectName("PrimaryBtn")
        self.btn_zero.clicked.connect(lambda: self.command_requested.emit("z"))
        k_lay.addWidget(self.btn_zero)

        sub_row = QHBoxLayout()
        self.btn_flip_p = QPushButton("Flip i (r)")
        self.btn_flip_a = QPushButton("Flip Arm (f)")
        self.btn_beep = QPushButton("Beep (b)")
        self.btn_flip_p.clicked.connect(lambda: self.command_requested.emit("r"))
        self.btn_flip_a.clicked.connect(lambda: self.command_requested.emit("f"))
        self.btn_beep.clicked.connect(lambda: self.command_requested.emit("b"))
        sub_row.addWidget(self.btn_flip_p)
        sub_row.addWidget(self.btn_flip_a)
        sub_row.addWidget(self.btn_beep)
        k_lay.addLayout(sub_row)

        self.chk_parallax = QCheckBox("Parallax Correction (R=96 mm, s=40 mm)")
        self.chk_parallax.setChecked(True)
        self.chk_parallax.toggled.connect(self.parallax_toggled.emit)
        k_lay.addWidget(self.chk_parallax)
        lay.addWidget(ctrl_card)

        # 5. Live Raw Data Stream
        raw_card = self._make_card()
        r_lay = QVBoxLayout(raw_card)
        r_lay.setContentsMargins(9, 8, 9, 8)
        r_lay.setSpacing(5)

        r_hdr_row = QHBoxLayout()
        r_hdr = QLabel("LIVE RAW STREAM")
        r_hdr.setObjectName("SectionTitle")
        self.btn_raw_pause = QPushButton("Pause")
        self.btn_raw_pause.setCheckable(True)
        self.btn_raw_pause.setObjectName("ModeToggle")
        self.btn_raw_pause.toggled.connect(self._on_raw_pause)
        self.btn_raw_clear = QPushButton("Clear")
        self.btn_raw_clear.setObjectName("ModeToggle")
        r_hdr_row.addWidget(r_hdr)
        r_hdr_row.addStretch()
        r_hdr_row.addWidget(self.btn_raw_pause)
        r_hdr_row.addWidget(self.btn_raw_clear)
        r_lay.addLayout(r_hdr_row)

        self.txt_raw = QPlainTextEdit()
        self.txt_raw.setObjectName("RawConsole")
        self.txt_raw.setReadOnly(True)
        self.txt_raw.setMaximumBlockCount(100)
        self.txt_raw.setMinimumHeight(110)
        self.txt_raw.setMaximumHeight(165)
        self.btn_raw_clear.clicked.connect(self.txt_raw.clear)
        r_lay.addWidget(self.txt_raw)
        lay.addWidget(raw_card)

        lay.addStretch()
        scroll.setWidget(inner)
        outer.addWidget(scroll, 1)

        self.refresh_ports()

    @staticmethod
    def _make_card() -> QFrame:
        f = QFrame()
        f.setObjectName("Card")
        return f

    @staticmethod
    def _muted_lbl(text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setObjectName("Muted")
        return lbl

    def refresh_ports(self) -> None:
        current = self.cmb_port.currentData()
        self.cmb_port.clear()
        ports = list_serial_ports()
        # Show real USB/ACM ports cleanly; only include dummy ttyS* if nothing else exists
        usb_ports = [p for p in ports if "ttyS" not in p[0]]
        shown = usb_ports if usb_ports else ports
        if not shown:
            self.cmb_port.addItem("No serial ports found", "")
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
            self.lbl_conn_badge.setText("SIM LIVE" if is_demo else "USB LIVE")
            self.lbl_conn_badge.setStyleSheet(badge_style("info" if is_demo else "ok"))
        else:
            self.btn_connect.setText("Connect USB")
            self.lbl_conn_badge.setText("OFFLINE")
            self.lbl_conn_badge.setStyleSheet(badge_style("muted"))
            self.lbl_prism_badge.setText("WAIT")
            self.lbl_prism_badge.setStyleSheet(badge_style("muted"))
            self.lbl_arm_badge.setText("WAIT")
            self.lbl_arm_badge.setStyleSheet(badge_style("muted"))

    def append_raw_line(self, line: str) -> None:
        if not self._raw_paused:
            self.txt_raw.appendPlainText(line)

    def update_sample(self, sample: SensorSample) -> None:
        # Packet rate counter
        self._pkt_count += 1
        self._rate_window_pkts += 1
        now = time.monotonic()
        dt = now - self._rate_window_start
        if dt >= 1.0:
            hz = self._rate_window_pkts / dt
            tag = "SIM" if sample.source == "sim" else "USB"
            self.lbl_conn_badge.setText(f"{tag} {hz:.1f} Hz")
            self._rate_window_start = now
            self._rate_window_pkts = 0

        # Encoders
        self.lbl_prism_val.setText(f"{sample.prism_deg:+.2f}°")
        self.lbl_arm_val.setText(f"{sample.arm_deg:+.2f}°")
        self._apply_mag_badge(self.lbl_prism_badge, sample.mag1)
        self._apply_mag_badge(self.lbl_arm_badge, sample.mag2)

        # Photodiode A1 (Arm)
        self.lbl_a1_val.setText(f"{sample.net1:+d}")
        self.bar_a1.setValue(max(0, min(800, sample.net1)))
        v1 = sample.lit1 * 5.0 / 1023.0
        self.lbl_a1_raw.setText(f"L={sample.lit1}  D={sample.dark1}  ({v1:.2f} V)")
        if sample.lit1 >= 735:
            self.lbl_a1_badge.setText("SAT!")
            self.lbl_a1_badge.setStyleSheet(badge_style("warn"))
        elif sample.net1 < -20:
            self.lbl_a1_badge.setText("CHK PIN1-3")
            self.lbl_a1_badge.setStyleSheet(badge_style("err"))
        elif sample.net1 >= 120:
            self.lbl_a1_badge.setText("BEAM HIT")
            self.lbl_a1_badge.setStyleSheet(badge_style("ok"))
        else:
            self.lbl_a1_badge.setText("OK")
            self.lbl_a1_badge.setStyleSheet(badge_style("info"))

        # Photodiode A2 (Sensor R)
        self.lbl_a2_val.setText(f"{sample.net2:+d}")
        self.bar_a2.setValue(max(0, min(800, sample.net2)))
        v2 = sample.lit2 * 5.0 / 1023.0
        self.lbl_a2_raw.setText(f"L={sample.lit2}  D={sample.dark2}  ({v2:.2f} V)")
        if sample.net2 < -20:
            self.lbl_a2_badge.setText("CHK PIN5-7")
            self.lbl_a2_badge.setStyleSheet(badge_style("err"))
        elif sample.lit2 >= 735:
            self.lbl_a2_badge.setText("SAT!")
            self.lbl_a2_badge.setStyleSheet(badge_style("warn"))
        elif sample.net2 >= 180:
            self.lbl_a2_badge.setText("TIR HIGH")
            self.lbl_a2_badge.setStyleSheet(badge_style("ok"))
        else:
            self.lbl_a2_badge.setText("OK")
            self.lbl_a2_badge.setStyleSheet(badge_style("info"))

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
