"""Threaded Arduino USB serial worker and realistic live simulator for PH 3039."""

from __future__ import annotations

import math
import queue
import random
import re
import time
from dataclasses import dataclass
from typing import List, Optional, Tuple

import serial
from serial.tools import list_ports
from PySide6.QtCore import QThread, Signal

from .physics import ray_trace_prism

MAG_CODE_MAP = {
    0: ("ERR", "I2C Error"),
    1: ("NONE", "No Magnet"),
    2: ("LOW", "Magnet Weak"),
    3: ("HIGH", "Magnet Strong"),
    4: ("OK", "Magnet OK"),
}

TAG_TO_MAG_CODE = {
    "ERR": 0,
    "NONE": 1,
    "LOW": 2,
    "HIGH": 3,
    "OK": 4,
}

_HUMAN_RE = re.compile(
    r"i=([\-0-9.]+)\s+deg\s+\[(\w+)\].*?arm=([\-0-9.]+)\s+deg\s+\[(\w+)\].*?Arm\(A1\)=([\-0-9]+).*?SensR\(A2\)=([\-0-9]+)"
)


@dataclass
class SensorSample:
    """Single 10 Hz telemetry packet from ``04_spectrometer_full.ino``."""

    ms: int
    prism_deg: float
    arm_deg: float
    net1: int
    net2: int
    lit1: int
    dark1: int
    lit2: int
    dark2: int
    mag1: int
    mag2: int
    raw_line: str = ""
    source: str = "serial"


def list_serial_ports() -> List[Tuple[str, str]]:
    """Return available serial ports as [(device, description)], Arduino ports first."""
    ports = list(list_ports.comports())
    items: List[Tuple[str, str]] = []
    for p in ports:
        desc = p.description or "Serial Port"
        items.append((p.device, f"{p.device} — {desc}"))

    def _priority(item: Tuple[str, str]) -> Tuple[int, str]:
        dev, desc = item
        low = (dev + " " + desc).lower()
        if "ttyacm" in low or "arduino" in low:
            return (0, dev)
        if "ttyusb" in low or "ch340" in low or "ftdi" in low:
            return (1, dev)
        return (2, dev)

    items.sort(key=_priority)
    return items


def parse_firmware_line(line: str) -> Optional[SensorSample]:
    """Parse either CSV ``DATA,...`` or human-readable fallback lines."""
    s = line.strip()
    if not s:
        return None

    if s.startswith("DATA,"):
        parts = s.split(",")
        if len(parts) >= 12:
            try:
                return SensorSample(
                    ms=int(parts[1]),
                    prism_deg=float(parts[2]),
                    arm_deg=float(parts[3]),
                    net1=int(parts[4]),
                    net2=int(parts[5]),
                    lit1=int(parts[6]),
                    dark1=int(parts[7]),
                    lit2=int(parts[8]),
                    dark2=int(parts[9]),
                    mag1=int(parts[10]),
                    mag2=int(parts[11]),
                    raw_line=s,
                    source="serial",
                )
            except ValueError:
                return None

    m = _HUMAN_RE.search(s)
    if m:
        try:
            net1 = int(m.group(5))
            net2 = int(m.group(6))
            return SensorSample(
                ms=int(time.monotonic() * 1000) & 0x7FFFFFFF,
                prism_deg=float(m.group(1)),
                arm_deg=float(m.group(3)),
                net1=net1,
                net2=net2,
                lit1=max(0, net1),
                dark1=0,
                lit2=max(0, net2),
                dark2=0,
                mag1=TAG_TO_MAG_CODE.get(m.group(2), 0),
                mag2=TAG_TO_MAG_CODE.get(m.group(4), 0),
                raw_line=s,
                source="serial",
            )
        except ValueError:
            return None

    return None


class SerialWorker(QThread):
    """Dedicated background thread reading Arduino Uno CSV telemetry at 115200 baud."""

    sample_received = Signal(object)
    raw_line_received = Signal(str)
    status_changed = Signal(bool, str)
    error_occurred = Signal(str)

    def __init__(self, port: str, baudrate: int = 115200, parent=None) -> None:
        super().__init__(parent)
        self.port = port
        self.baudrate = baudrate
        self._stop_flag = False
        self._cmd_queue: "queue.Queue[str]" = queue.Queue()

    def send_command(self, cmd: str) -> None:
        """Enqueue a single-character command ('z', 'c', 'a', '1', '0', 'r', 'f', 'b')."""
        if cmd:
            self._cmd_queue.put(cmd)

    def stop(self) -> None:
        self._stop_flag = True

    def run(self) -> None:
        ser: Optional[serial.Serial] = None
        try:
            self.status_changed.emit(False, f"Opening {self.port}...")
            ser = serial.Serial(self.port, self.baudrate, timeout=0.15)
            # Arduino Uno resets on DTR open; wait briefly before enabling CSV mode
            t_end = time.monotonic() + 1.8
            while time.monotonic() < t_end and not self._stop_flag:
                if ser.in_waiting:
                    banner = ser.readline().decode("utf-8", errors="replace").strip()
                    if banner:
                        self.raw_line_received.emit(banner)
                else:
                    time.sleep(0.05)

            if self._stop_flag:
                return

            ser.reset_input_buffer()
            ser.write(b"c")
            ser.flush()
            self.status_changed.emit(True, f"Connected: {self.port} @ {self.baudrate}")

            human_streak = 0
            while not self._stop_flag:
                # Drain any queued outgoing commands
                while not self._cmd_queue.empty():
                    cmd = self._cmd_queue.get_nowait()
                    ser.write(cmd.encode("ascii", errors="ignore"))
                    ser.flush()

                raw_bytes = ser.readline()
                if not raw_bytes:
                    continue
                line = raw_bytes.decode("utf-8", errors="replace").strip()
                if not line:
                    continue

                self.raw_line_received.emit(line)
                sample = parse_firmware_line(line)
                if sample is not None:
                    self.sample_received.emit(sample)
                    if not line.startswith("DATA,"):
                        human_streak += 1
                        if human_streak >= 3:
                            ser.write(b"c")
                            ser.flush()
                            human_streak = 0
                    else:
                        human_streak = 0

        except serial.SerialException as exc:
            self.error_occurred.emit(f"Serial error on {self.port}: {exc}")
        except Exception as exc:
            self.error_occurred.emit(f"Unexpected serial error: {exc}")
        finally:
            if ser is not None and ser.is_open:
                try:
                    ser.close()
                except Exception:
                    pass
            self.status_changed.emit(False, "Disconnected")


class SimulatedWorker(QThread):
    """Virtual BK7 (n = 1.515) spectrometer for offline UI testing and classroom demos."""

    sample_received = Signal(object)
    raw_line_received = Signal(str)
    status_changed = Signal(bool, str)
    error_occurred = Signal(str)

    def __init__(self, n_glass: float = 1.515, parent=None) -> None:
        super().__init__(parent)
        self.n_glass = n_glass
        self._stop_flag = False
        self._mode = "exp17"  # "exp17" or "exp18"
        self._laser_mode = "a"  # 'a', '1', '0'
        self._sign_prism = 1.0
        self._sign_arm = 1.0
        self._zero_prism = 0.0
        self._zero_arm = 0.0
        self._t0 = time.monotonic()

    def set_demo_mode(self, mode: str) -> None:
        if mode in ("exp17", "exp18"):
            self._mode = mode

    def send_command(self, cmd: str) -> None:
        c = cmd.strip().lower()[:1]
        if c in ("a", "1", "0"):
            self._laser_mode = c
        elif c == "r":
            self._sign_prism *= -1.0
        elif c == "f":
            self._sign_arm *= -1.0
        elif c == "z":
            self._zero_prism = 0.0
            self._zero_arm = 0.0
            self.raw_line_received.emit("ACK,ZERO (Simulator)")
        elif c == "b":
            self.raw_line_received.emit("ACK,BEEP (Simulator)")

    def stop(self) -> None:
        self._stop_flag = True

    def run(self) -> None:
        self.status_changed.emit(True, f"Demo Simulator (BK7 n={self.n_glass:.3f})")
        rng = random.Random(3039)
        exp17_stops = [35.0, 40.0, 45.0, 49.2, 53.0, 60.0, 68.0]
        step_idx = 0

        while not self._stop_flag:
            now = time.monotonic()
            elapsed = now - self._t0
            ms = int(elapsed * 1000)

            if self._mode == "exp17":
                # Dwell 4.5s per prism angle while sweeping detector arm across emergent peak
                dwell = 4.5
                stop_num = int(elapsed // dwell) % len(exp17_stops)
                phase = (elapsed % dwell) / dwell
                prism_true = exp17_stops[stop_num] + rng.gauss(0.0, 0.03)
                rt = ray_trace_prism(prism_true, n=self.n_glass)
                target_arm = rt["arm_deg"] if rt["arm_deg"] is not None else 40.0
                # Smooth triangle sweep ±6 deg around target peak
                tri = 1.0 - abs(2.0 * phase - 1.0)
                arm_true = target_arm - 6.0 + 12.0 * tri
            else:
                # Continuous slow sweep from 46 deg down to 16 deg and back (period 14s)
                period = 14.0
                phase = (elapsed % period) / period
                tri = 1.0 - abs(2.0 * phase - 1.0)
                prism_true = 46.0 - 30.0 * tri
                arm_true = 35.0

            rt = ray_trace_prism(prism_true, n=self.n_glass)
            laser_on = self._laser_mode != "0"

            # Arm BPW34 (A1): narrow Gaussian peak (sigma ~ 0.65 deg from 1.2 mm slit)
            dark1 = int(round(12 + rng.gauss(0, 1.5)))
            if laser_on and rt["arm_deg"] is not None:
                delta_arm = arm_true - rt["arm_deg"]
                peak_sig = 540.0 * rt["transmitted_fraction"] * math.exp(-0.5 * (delta_arm / 0.65) ** 2)
            else:
                peak_sig = 0.0
            net1 = int(round(max(0.0, peak_sig + 14.0 + rng.gauss(0, 2.5)))) if laser_on else 0
            lit1 = dark1 + net1

            # Sensor R BPW34 (A2): Fresnel reflection broadened slightly by A4 paper diffuser
            dark2 = int(round(14 + rng.gauss(0, 1.5)))
            if laser_on:
                refl_avg = sum(
                    ray_trace_prism(prism_true + off, n=self.n_glass)["reflected_r_fraction"]
                    for off in (-0.75, -0.35, 0.0, 0.35, 0.75)
                ) / 5.0
                net2 = int(round(max(0.0, 10.0 + 460.0 * refl_avg + rng.gauss(0, 3.5))))
            else:
                net2 = 0
            lit2 = dark2 + net2

            p_out = self._sign_prism * (prism_true - self._zero_prism)
            a_out = self._sign_arm * (arm_true - self._zero_arm)
            raw = (
                f"DATA,{ms},{p_out:.2f},{a_out:.2f},{net1},{net2},"
                f"{lit1},{dark1},{lit2},{dark2},4,4"
            )
            sample = SensorSample(
                ms=ms,
                prism_deg=round(p_out, 2),
                arm_deg=round(a_out, 2),
                net1=net1,
                net2=net2,
                lit1=lit1,
                dark1=dark1,
                lit2=lit2,
                dark2=dark2,
                mag1=4,
                mag2=4,
                raw_line=raw,
                source="sim",
            )
            self.raw_line_received.emit(raw)
            self.sample_received.emit(sample)
            step_idx += 1
            time.sleep(0.10)

        self.status_changed.emit(False, "Simulator Stopped")
