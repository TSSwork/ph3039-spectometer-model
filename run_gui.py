#!/usr/bin/env python3
"""Launch the PH 3039 LEGO Mini-Spectrometer PySide6 Desktop Studio.

Usage:
    python3 run_gui.py                  # Open GUI and pick /dev/ttyACM0 or Demo Sim
    python3 run_gui.py --port /dev/ttyACM0
    python3 run_gui.py --demo           # Start directly in virtual BK7 simulator mode
"""

from __future__ import annotations

import argparse
import sys

from PySide6.QtWidgets import QApplication

from gui.main_window import SpectrometerMainWindow


def main() -> int:
    parser = argparse.ArgumentParser(description="PH 3039 LEGO Mini-Spectrometer Studio")
    parser.add_argument("--port", default=None, help="Auto-connect to Arduino serial port (e.g. /dev/ttyACM0)")
    parser.add_argument("--demo", action="store_true", help="Start in virtual BK7 (n=1.515) demo simulator mode")
    args = parser.parse_args()

    app = QApplication(sys.argv)
    app.setApplicationName("PH 3039 Spectrometer Studio")
    win = SpectrometerMainWindow(initial_port=args.port, start_demo=args.demo)
    win.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
