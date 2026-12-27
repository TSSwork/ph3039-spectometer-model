#!/usr/bin/env python3
"""
Generates two publication-grade, GitHub-native SVG wiring & schematic sheets
for the PH 3039 Manual USB-Only V2 Mini-Spectrometer:

  1. schematics/system_wiring_schematic.svg  — Full IEEE/IEC circuit schematic
  2. schematics/breadboard_and_pinouts.svg   — Beginner IC/component pinouts & 400-pt breadboard guide

All pin assignments match arduino/04_spectrometer_full/04_spectrometer_full.ino verbatim.
"""

from pathlib import Path
from xml.sax.saxutils import escape

OUT_DIR = Path(__file__).resolve().parent

FONT_SANS = "'Manrope', 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

# Calm technical engineering palette (light card background works on both GitHub Light & Dark themes)
C = {
    "bg": "#FFFFFF",
    "panel": "#F8FAFC",
    "panel_stroke": "#CBD5E1",
    "ink": "#0F172A",
    "muted": "#475569",
    "subtle": "#94A3B8",
    "v5": "#DC2626",        # +5V rail (red)
    "v33": "#EA580C",       # +3.3V rail (orange)
    "gnd": "#1E293B",       # GND (dark slate)
    "i2c_p": "#2563EB",     # Prism I2C (blue)
    "i2c_a": "#7C3AED",     # Arm I2C (purple)
    "ana": "#0D9488",       # Analog photodiode out (teal)
    "dig": "#16A34A",       # Digital D6/D7 control (green)
    "warn_bg": "#FFFBEB",
    "warn_bd": "#D97706",
    "warn_fg": "#92400E",
    "uno_bg": "#0F766E",
    "uno_dk": "#115E59",
}


def svg_header(w: int, h: int, title: str) -> str:
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(title)}">
  <title>{escape(title)}</title>
  <defs>
    <style>
      .t-title {{ font-family: {FONT_SANS}; font-size: 22px; font-weight: 800; fill: {C['ink']}; }}
      .t-sub   {{ font-family: {FONT_SANS}; font-size: 12.5px; font-weight: 500; fill: {C['muted']}; }}
      .t-sec   {{ font-family: {FONT_SANS}; font-size: 13.5px; font-weight: 700; fill: {C['ink']}; }}
      .t-sec-w {{ font-family: {FONT_SANS}; font-size: 13.5px; font-weight: 700; fill: #FFFFFF; }}
      .t-lbl   {{ font-family: {FONT_SANS}; font-size: 11.5px; font-weight: 600; fill: {C['ink']}; }}
      .t-note  {{ font-family: {FONT_SANS}; font-size: 10.5px; font-weight: 500; fill: {C['muted']}; }}
      .t-mono  {{ font-family: {FONT_MONO}; font-size: 11px; font-weight: 600; fill: {C['ink']}; }}
      .t-pin   {{ font-family: {FONT_MONO}; font-size: 10.5px; font-weight: 700; }}
      .t-badge {{ font-family: {FONT_MONO}; font-size: 10px; font-weight: 700; }}
      .t-b9    {{ font-family: {FONT_MONO}; font-size: 9.4px; font-weight: 700; }}
    </style>
    <pattern id="eng-grid" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="#F1F5F9" stroke-width="1"/>
    </pattern>
    <marker id="arr-red" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="{C['v5']}"/>
    </marker>
    <marker id="arr-gnd" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="{C['gnd']}"/>
    </marker>
  </defs>
  <rect x="0" y="0" width="{w}" height="{h}" rx="12" fill="{C['bg']}" stroke="{C['panel_stroke']}" stroke-width="1.5"/>
  <rect x="16" y="74" width="{w-32}" height="{h-90}" rx="8" fill="url(#eng-grid)"/>
"""


def wire(pts: list[tuple[float, float]], color: str, width: float = 2.4, dash: str = "") -> str:
    d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return f'  <path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"{da}/>\n'


def dot(x: float, y: float, color: str, r: float = 4.0) -> str:
    return f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color}"/>\n'


def gnd_symbol(x: float, y: float, color: str = C["gnd"]) -> str:
    return (
        f'  <line x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="{y+10:.1f}" stroke="{color}" stroke-width="2.2"/>\n'
        f'  <line x1="{x-11:.1f}" y1="{y+10:.1f}" x2="{x+11:.1f}" y2="{y+10:.1f}" stroke="{color}" stroke-width="2.2"/>\n'
        f'  <line x1="{x-7:.1f}" y1="{y+15:.1f}" x2="{x+7:.1f}" y2="{y+15:.1f}" stroke="{color}" stroke-width="2.0"/>\n'
        f'  <line x1="{x-3:.1f}" y1="{y+20:.1f}" x2="{x+3:.1f}" y2="{y+20:.1f}" stroke="{color}" stroke-width="1.8"/>\n'
    )


def resistor_h(x1: float, y: float, length: float = 54.0, label: str = "", label_dy: float = -12.0, color: str = C["ink"]) -> str:
    """Standard zigzag horizontal resistor centered from x1 to x1+length."""
    x2 = x1 + length
    lead = (length - 36.0) / 2.0
    xs = x1 + lead
    pts = [
        (x1, y), (xs, y),
        (xs + 3, y - 7), (xs + 9, y + 7), (xs + 15, y - 7),
        (xs + 21, y + 7), (xs + 27, y - 7), (xs + 33, y + 7),
        (xs + 36, y), (x2, y),
    ]
    out = wire(pts, color, 2.1)
    if label:
        out += f'  <text x="{(x1+x2)/2:.1f}" y="{y+label_dy:.1f}" text-anchor="middle" class="t-mono">{escape(label)}</text>\n'
    return out


def capacitor_v(x: float, y1: float, y2: float, label: str = "", label_dx: float = 14.0) -> str:
    ym = (y1 + y2) / 2.0
    out = (
        f'  <line x1="{x:.1f}" y1="{y1:.1f}" x2="{x:.1f}" y2="{ym-4:.1f}" stroke="{C["ink"]}" stroke-width="2.0"/>\n'
        f'  <line x1="{x-10:.1f}" y1="{ym-4:.1f}" x2="{x+10:.1f}" y2="{ym-4:.1f}" stroke="{C["ink"]}" stroke-width="2.4"/>\n'
        f'  <line x1="{x-10:.1f}" y1="{ym+4:.1f}" x2="{x+10:.1f}" y2="{ym+4:.1f}" stroke="{C["ink"]}" stroke-width="2.4"/>\n'
        f'  <line x1="{x:.1f}" y1="{ym+4:.1f}" x2="{x:.1f}" y2="{y2:.1f}" stroke="{C["ink"]}" stroke-width="2.0"/>\n'
    )
    if label:
        out += f'  <text x="{x+label_dx:.1f}" y="{ym+4:.1f}" class="t-mono" fill="{C["muted"]}">{escape(label)}</text>\n'
    return out


def opamp_symbol(x: float, y_center: float, ch_label: str, pin_in_minus: str, pin_in_plus: str, pin_out: str) -> str:
    """IEEE op-amp triangle: inputs at left (x, y_center-18 = IN-, y_center+18 = IN+), output at right (x+68, y_center)."""
    y_m = y_center - 18
    y_p = y_center + 18
    x_r = x + 68
    return (
        f'  <polygon points="{x:.1f},{y_center-34:.1f} {x:.1f},{y_center+34:.1f} {x_r:.1f},{y_center:.1f}" '
        f'fill="#FFFFFF" stroke="{C["ink"]}" stroke-width="2.2" stroke-linejoin="round"/>\n'
        f'  <text x="{x+9:.1f}" y="{y_m+4:.1f}" class="t-mono" font-size="14">−</text>\n'
        f'  <text x="{x+8:.1f}" y="{y_p+4:.1f}" class="t-mono" font-size="13">+</text>\n'
        f'  <text x="{x+28:.1f}" y="{y_center+4:.1f}" text-anchor="middle" class="t-badge" fill="{C["muted"]}">{escape(ch_label)}</text>\n'
        f'  <text x="{x-8:.1f}" y="{y_m-5:.1f}" text-anchor="end" class="t-badge" fill="{C["ana"]}">P{pin_in_minus}</text>\n'
        f'  <text x="{x-8:.1f}" y="{y_p+13:.1f}" text-anchor="end" class="t-badge" fill="{C["gnd"]}">P{pin_in_plus}</text>\n'
        f'  <text x="{x_r+8:.1f}" y="{y_center-6:.1f}" class="t-badge" fill="{C["ana"]}">P{pin_out}</text>\n'
    )


def photodiode_v(x: float, y_cathode: float, y_anode: float, name: str, sub: str) -> str:
    """Vertical photodiode: cathode bar at top (connects to IN-), anode triangle pointing UP from GND -> IN-."""
    ym = (y_cathode + y_anode) / 2.0
    out = (
        f'  <line x1="{x:.1f}" y1="{y_cathode:.1f}" x2="{x:.1f}" y2="{ym-9:.1f}" stroke="{C["ink"]}" stroke-width="2.1"/>\n'
        f'  <line x1="{x-11:.1f}" y1="{ym-9:.1f}" x2="{x+11:.1f}" y2="{ym-9:.1f}" stroke="{C["ink"]}" stroke-width="2.6"/>\n'
        f'  <polygon points="{x-10:.1f},{ym+9:.1f} {x+10:.1f},{ym+9:.1f} {x:.1f},{ym-9:.1f}" fill="#E2E8F0" stroke="{C["ink"]}" stroke-width="2.0"/>\n'
        f'  <line x1="{x:.1f}" y1="{ym+9:.1f}" x2="{x:.1f}" y2="{y_anode:.1f}" stroke="{C["ink"]}" stroke-width="2.1"/>\n'
        # Incoming laser photon arrows pointing at diode
        f'  <line x1="{x-27:.1f}" y1="{ym-8:.1f}" x2="{x-15:.1f}" y2="{ym-2:.1f}" stroke="{C["v5"]}" stroke-width="1.6" marker-end="url(#arr-red)"/>\n'
        f'  <line x1="{x-27:.1f}" y1="{ym+2:.1f}" x2="{x-15:.1f}" y2="{ym+8:.1f}" stroke="{C["v5"]}" stroke-width="1.6" marker-end="url(#arr-red)"/>\n'
        f'  <text x="{x+16:.1f}" y="{ym-11:.1f}" class="t-badge" fill="{C["ink"]}">K (notch)</text>\n'
        f'  <text x="{x+16:.1f}" y="{ym+15:.1f}" class="t-badge" fill="{C["muted"]}">A (GND)</text>\n'
        f'  <text x="{x-32:.1f}" y="{ym-1:.1f}" text-anchor="end" class="t-lbl">{escape(name)}</text>\n'
        f'  <text x="{x-32:.1f}" y="{ym+13:.1f}" text-anchor="end" class="t-note">{escape(sub)}</text>\n'
    )
    return out


def npn_transistor(cx: float, cy: float) -> str:
    """Standard NPN transistor centered at (cx, cy). Base at (cx-24, cy), Collector at (cx+12, cy-22), Emitter at (cx+12, cy+22)."""
    return (
        f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="22" fill="#FFFFFF" stroke="{C["ink"]}" stroke-width="1.8"/>\n'
        f'  <line x1="{cx-24:.1f}" y1="{cy:.1f}" x2="{cx-7:.1f}" y2="{cy:.1f}" stroke="{C["ink"]}" stroke-width="2.2"/>\n'
        f'  <line x1="{cx-7:.1f}" y1="{cy-13:.1f}" x2="{cx-7:.1f}" y2="{cy+13:.1f}" stroke="{C["ink"]}" stroke-width="3.0"/>\n'
        f'  <line x1="{cx-7:.1f}" y1="{cy-6:.1f}" x2="{cx+12:.1f}" y2="{cy-18:.1f}" stroke="{C["ink"]}" stroke-width="2.2"/>\n'
        f'  <line x1="{cx+12:.1f}" y1="{cy-18:.1f}" x2="{cx+12:.1f}" y2="{cy-26:.1f}" stroke="{C["ink"]}" stroke-width="2.2"/>\n'
        f'  <line x1="{cx-7:.1f}" y1="{cy+6:.1f}" x2="{cx+12:.1f}" y2="{cy+18:.1f}" stroke="{C["ink"]}" stroke-width="2.2" marker-end="url(#arr-gnd)"/>\n'
        f'  <line x1="{cx+12:.1f}" y1="{cy+18:.1f}" x2="{cx+12:.1f}" y2="{cy+26:.1f}" stroke="{C["ink"]}" stroke-width="2.2"/>\n'
        f'  <text x="{cx-16:.1f}" y="{cy-8:.1f}" class="t-badge" fill="{C["dig"]}">B</text>\n'
        f'  <text x="{cx+20:.1f}" y="{cy-15:.1f}" class="t-badge" fill="{C["ink"]}">C</text>\n'
        f'  <text x="{cx+20:.1f}" y="{cy+20:.1f}" class="t-badge" fill="{C["gnd"]}">E</text>\n'
    )


def build_system_schematic():
    W, H = 1440, 940
    parts = [svg_header(W, H, "PH 3039 Manual USB-Only V2 Mini-Spectrometer — Full Circuit Schematic")]

    # ==================== HEADER BAR ====================
    parts.append(f"""
  <text x="28" y="34" class="t-title">PH 3039 Mini-Spectrometer (Manual USB-Only V2) — Full Circuit Schematic</text>
  <text x="28" y="55" class="t-sub">Arduino Uno R3 (100% USB Powered · Zero Motors · Zero Batteries) · Matches arduino/04_spectrometer_full/04_spectrometer_full.ino</text>
  <rect x="{W-248}" y="18" width="220" height="36" rx="6" fill="{C['warn_bg']}" stroke="{C['warn_bd']}" stroke-width="1.2"/>
  <text x="{W-138}" y="34" text-anchor="middle" class="t-badge" fill="{C['warn_fg']}">POWER RULE: AS5600 = 3.3 V ONLY</text>
  <text x="{W-138}" y="47" text-anchor="middle" class="t-note" fill="{C['warn_fg']}">LM358 &amp; KY-008 = 5 V · Common GND</text>
  <line x1="16" y1="70" x2="{W-16}" y2="70" stroke="{C['panel_stroke']}" stroke-width="1.2"/>
""")

    # ==================== 1. ARDUINO UNO R3 BLOCK (LEFT-CENTER) ====================
    ux, uy, uw, uh = 64, 240, 236, 480
    parts.append(f"""
  <!-- Arduino Uno R3 Board -->
  <rect x="{ux}" y="{uy}" width="{uw}" height="{uh}" rx="10" fill="#ECFEFF" stroke="{C['uno_bg']}" stroke-width="2.4"/>
  <rect x="{ux}" y="{uy}" width="{uw}" height="46" rx="10" fill="{C['uno_bg']}"/>
  <rect x="{ux}" y="{uy+34}" width="{uw}" height="12" fill="{C['uno_bg']}"/>
  <text x="{ux+uw/2}" y="{uy+22}" text-anchor="middle" class="t-sec-w">ARDUINO UNO R3</text>
  <text x="{ux+uw/2}" y="{uy+38}" text-anchor="middle" class="t-badge" fill="#CCFBF1">115200 BAUD USB · ATmega328P</text>

  <!-- USB-B Port -->
  <rect x="{ux-38}" y="{uy+64}" width="40" height="54" rx="4" fill="#E2E8F0" stroke="#475569" stroke-width="1.8"/>
  <text x="{ux-18}" y="{uy+89}" text-anchor="middle" class="t-badge" fill="{C['ink']}">USB</text>
  <text x="{ux-18}" y="{uy+102}" text-anchor="middle" class="t-badge" fill="{C['muted']}">TO PC</text>

  <!-- Internal Pin Group Dividers -->
  <text x="{ux+16}" y="{uy+70}" class="t-badge" fill="{C['uno_dk']}">POWER OUTPUTS</text>
  <line x1="{ux+14}" y1="{uy+168}" x2="{ux+uw-14}" y2="{uy+168}" stroke="#99F6E4" stroke-width="1.2"/>
  <text x="{ux+16}" y="{uy+186}" class="t-badge" fill="{C['uno_dk']}">ANALOG &amp; DUAL I2C</text>
  <line x1="{ux+14}" y1="{uy+374}" x2="{ux+uw-14}" y2="{uy+374}" stroke="#99F6E4" stroke-width="1.2"/>
  <text x="{ux+16}" y="{uy+392}" class="t-badge" fill="{C['uno_dk']}">DIGITAL OUTPUTS</text>
""")

    # Exact Uno Right-Edge Pin Coordinates (ordered cleanly to eliminate trunk wire crossings!)
    px = ux + uw
    pins = [
        ("3.3V", uy + 92,  C["v33"],   "Encoders VCC"),
        ("GND",  uy + 122, C["gnd"],   "Common Rail"),
        ("5V",   uy + 152, C["v5"],    "LM358 + Laser"),
        ("A0",   uy + 206, C["i2c_p"], "Prism SW SDA"),
        ("A3",   uy + 234, C["i2c_p"], "Prism SW SCL"),
        ("A4",   uy + 266, C["i2c_a"], "Arm HW SDA"),
        ("A5",   uy + 294, C["i2c_a"], "Arm HW SCL"),
        ("A1",   uy + 328, C["ana"],   "Exp 17 Arm PD"),
        ("A2",   uy + 358, C["ana"],   "Exp 18 SensR PD"),
        ("D6",   uy + 414, C["dig"],   "Laser PWM/Gate"),
        ("D7",   uy + 448, C["dig"],   "5V Buzzer"),
    ]
    pin_y = {}
    for pname, py, pcol, prole in pins:
        pin_y[pname] = py
        parts.append(
            f'  <rect x="{px-56}" y="{py-10}" width="54" height="20" rx="4" fill="#FFFFFF" stroke="{pcol}" stroke-width="1.4"/>\n'
            f'  <text x="{px-29}" y="{py+4}" text-anchor="middle" class="t-pin" fill="{pcol}">{pname}</text>\n'
            f'  <text x="{ux+16}" y="{py+4}" class="t-note">{prole}</text>\n'
            f'  <circle cx="{px}" cy="{py}" r="4.2" fill="{pcol}"/>\n'
        )

    # ==================== 2. TOP SECTION: DUAL AS5600 MAGNETIC ENCODERS ====================
    parts.append(f"""
  <!-- Subsystem Box: Dual AS5600 Magnetic Encoders -->
  <rect x="430" y="92" width="982" height="214" rx="10" fill="{C['panel']}" stroke="{C['panel_stroke']}" stroke-width="1.4"/>
  <text x="448" y="114" class="t-sec">1. DUAL AS5600 12-BIT MAGNETIC ENCODERS (SEPARATE I2C BUSES · FIXED ADDR 0x36)</text>
  <text x="448" y="130" class="t-note">Both white 23×23 mm boards share address 0x36, so firmware drives Prism on Open-Drain Software I2C (A0/A3) and Arm on Hardware I2C (A4/A5). Leave OUT &amp; GPO open.</text>
""")

    def as5600_card(x: float, y: float, title: str, subtitle: str, sda_lbl: str, scl_lbl: str, bus_col: str):
        w, h = 390, 146
        s = f"""
  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#FFFFFF" stroke="{bus_col}" stroke-width="2"/>
  <rect x="{x}" y="{y}" width="{w}" height="30" rx="8" fill="{bus_col}"/>
  <rect x="{x}" y="{y+20}" width="{w}" height="10" fill="{bus_col}"/>
  <text x="{x+12}" y="{y+19}" class="t-badge" fill="#FFFFFF">{escape(title)}</text>
  <text x="{x+w-12}" y="{y+19}" text-anchor="end" class="t-badge" fill="#E0E7FF">{escape(subtitle)}</text>
"""
        # Pins along left edge of AS5600 card
        row_specs = [
            ("VCC (3.3V)", y + 50, C["v33"]),
            ("GND + DIR",  y + 74, C["gnd"]),
            (f"SDA ({sda_lbl})", y + 98, bus_col),
            (f"SCL ({scl_lbl})", y + 122, bus_col),
        ]
        coords = {}
        for idx, (lbl, ry, col) in enumerate(row_specs):
            s += (
                f'  <circle cx="{x}" cy="{ry}" r="4.2" fill="{col}"/>\n'
                f'  <text x="{x+12}" y="{ry+4}" class="t-pin" fill="{col}">{escape(lbl)}</text>\n'
            )
            coords[idx] = (x, ry)
        # Right-side open pins & magnet note
        s += f"""
  <rect x="{x+212}" y="{y+44}" width="164" height="86" rx="6" fill="#F8FAFC" stroke="#E2E8F0" stroke-width="1"/>
  <text x="{x+222}" y="{y+62}" class="t-badge" fill="{C['muted']}">UNUSED PINS:</text>
  <text x="{x+222}" y="{y+77}" class="t-mono" fill="{C['subtle']}">OUT → Open (NC)</text>
  <text x="{x+222}" y="{y+92}" class="t-mono" fill="{C['subtle']}">GPO → Open (NC)</text>
  <text x="{x+222}" y="{y+112}" class="t-badge" fill="{C['warn_fg']}">Ø6×2.5 mm Diametric</text>
  <text x="{x+222}" y="{y+124}" class="t-note">1.75 mm air gap over IC</text>
"""
        return s, coords

    c1_svg, as1 = as5600_card(490, 146, "AS5600 #1 · PRISM TABLE", "1:1 (0.088°/step)", "A0", "A3", C["i2c_p"])
    c2_svg, as2 = as5600_card(998, 146, "AS5600 #2 · DETECTOR ARM", "3:1 (0.029°/step)", "A4", "A5", C["i2c_a"])
    parts.append(c1_svg + c2_svg)

    # Decoupling cap on 3.3V rail near AS5600 #1 (label cleanly on the LEFT so zero wire overlap!)
    parts.append(capacitor_v(456, 196, 220, "", 0))
    parts.append(f'  <text x="441" y="212" text-anchor="end" class="t-b9" fill="{C["muted"]}">0.1µF</text>\n')
    parts.append(dot(456, 196, C["v33"], 3.5))
    parts.append(dot(456, 220, C["gnd"], 3.5))

    # ==================== 3. MIDDLE SECTION: LM358 + 2x BPW34 PHOTODIODE AMPLIFIER ====================
    parts.append(f"""
  <!-- Subsystem Box: Dual BPW34 + Bare LM358 DIP-8 Amplifier -->
  <rect x="430" y="326" width="982" height="332" rx="10" fill="{C['panel']}" stroke="{C['panel_stroke']}" stroke-width="1.4"/>
  <text x="448" y="348" class="t-sec">2. DUAL PHOTODIODE AMPLIFIER — BARE LM358 DIP-8 IC + 2× BPW34 (ZERO-BIAS TRANSIMPEDANCE)</text>
  <text x="448" y="364" class="t-note">Use a bare LM358 DIP-8 IC (NOT the blue MD0642 AC-coupled board). V_out = I_photo × R_f (positive 0 to ~3.7 V). Pin 8 → +5V (+ 0.1 µF cap to Pin 4 GND).</text>
""")

    # LM358 Supply Callout Pill (top-right of panel 2)
    parts.append(f"""
  <rect x="1152" y="376" width="242" height="62" rx="6" fill="#FFFFFF" stroke="{C['v5']}" stroke-width="1.4"/>
  <text x="1164" y="394" class="t-badge" fill="{C['v5']}">LM358 POWER PINS (SHARED)</text>
  <text x="1164" y="411" class="t-mono" fill="{C['v5']}">Pin 8 (VCC) → +5V rail</text>
  <text x="1164" y="427" class="t-mono" fill="{C['gnd']}">Pin 4 (GND) → GND (+ 0.1 µF P8–P4)</text>
""")

    # --- Channel 1 (Left sub-circuit: BPW34 #1 -> LM358A -> A1) ---
    parts.append(f'  <text x="454" y="392" class="t-badge" fill="{C["ana"]}">CHANNEL 1 · EXP 17 ARM SLIT → ARDUINO A1</text>\n')
    # Photodiode #1 at x=575, cathode at y=462, anode at y=526
    parts.append(photodiode_v(575, 462, 526, "BPW34 #1", "Arm 1.2 mm slit"))
    parts.append(gnd_symbol(575, 526))
    # Op-amp #1 at x=664, y_center=480 (IN- at 462, IN+ at 498, OUT at 480)
    parts.append(opamp_symbol(664, 480, "LM358A", "2", "3", "1"))
    # Cathode -> Pin 2 (IN1-)
    parts.append(wire([(575, 462), (664, 462)], C["ink"], 2.2))
    # Pin 3 (IN1+) -> GND
    parts.append(wire([(664, 498), (636, 498), (636, 526)], C["gnd"], 2.2))
    parts.append(gnd_symbol(636, 526))
    # Feedback resistor R_f1 = 100k between Pin 2 (620, 462) and Pin 1 (758, 480)
    parts.append(dot(622, 462, C["ink"], 3.5))
    parts.append(wire([(622, 462), (622, 422), (656, 422)], C["ink"], 2.0))
    parts.append(resistor_h(656, 422, 68, "Rf1 = 100 kΩ", -10))
    parts.append(wire([(724, 422), (758, 422), (758, 480)], C["ink"], 2.0))
    parts.append(wire([(732, 480), (796, 480)], C["ana"], 2.4))
    parts.append(dot(758, 480, C["ana"], 3.8))
    parts.append(f'  <rect x="796" y="468" width="70" height="24" rx="5" fill="#F0FDFA" stroke="{C["ana"]}" stroke-width="1.5"/>\n')
    parts.append(f'  <text x="831" y="484" text-anchor="middle" class="t-pin" fill="{C["ana"]}">→ A1</text>\n')

    # --- Channel 2 (Right sub-circuit: BPW34 #2 -> LM358B -> A2) ---
    parts.append(f'  <text x="920" y="458" class="t-badge" fill="{C["ana"]}">CHANNEL 2 · EXP 18 SENSOR R → ARDUINO A2</text>\n')
    # Photodiode #2 at x=1030, cathode at y=532, anode at y=596
    parts.append(photodiode_v(1030, 532, 596, "BPW34 #2", "A4 diffuser box"))
    parts.append(gnd_symbol(1030, 596))
    # Op-amp #2 at x=1118, y_center=550 (IN- at 532, IN+ at 568, OUT at 550)
    parts.append(opamp_symbol(1118, 550, "LM358B", "6", "5", "7"))
    # Cathode -> Pin 6 (IN2-)
    parts.append(wire([(1030, 532), (1118, 532)], C["ink"], 2.2))
    # Pin 5 (IN2+) -> GND
    parts.append(wire([(1118, 568), (1090, 568), (1090, 596)], C["gnd"], 2.2))
    parts.append(gnd_symbol(1090, 596))
    # Feedback resistor R_f2 = 100k (or 220k) between Pin 6 and Pin 7
    parts.append(dot(1076, 532, C["ink"], 3.5))
    parts.append(wire([(1076, 532), (1076, 492), (1110, 492)], C["ink"], 2.0))
    parts.append(resistor_h(1110, 492, 68, "Rf2 = 100 kΩ (or 220 kΩ)", -10))
    parts.append(wire([(1178, 492), (1212, 492), (1212, 550)], C["ink"], 2.0))
    parts.append(wire([(1186, 550), (1254, 550)], C["ana"], 2.4))
    parts.append(dot(1212, 550, C["ana"], 3.8))
    parts.append(f'  <rect x="1254" y="538" width="70" height="24" rx="5" fill="#F0FDFA" stroke="{C["ana"]}" stroke-width="1.5"/>\n')
    parts.append(f'  <text x="1289" y="554" text-anchor="middle" class="t-pin" fill="{C["ana"]}">→ A2</text>\n')

    # Decoupling cap schematic note on bottom-left of Panel 2
    parts.append(f"""
  <rect x="454" y="582" width="424" height="58" rx="6" fill="{C['warn_bg']}" stroke="{C['warn_bd']}" stroke-width="1.1"/>
  <text x="466" y="601" class="t-badge" fill="{C['warn_fg']}">PHOTODIODE POLARITY &amp; GAIN TIP</text>
  <text x="466" y="617" class="t-note" fill="{C['warn_fg']}">If a channel stays at 0 ADC under the laser, simply flip the 2 BPW34 leads.</text>
  <text x="466" y="631" class="t-note" fill="{C['warn_fg']}">If dark reading sticks at ~750 ADC (~3.7 V), check Pin 5 GND and the Rf resistor.</text>
""")

    # ==================== 4. BOTTOM SECTION: KY-008 LASER SWITCH + 5V BUZZER ====================
    parts.append(f"""
  <!-- Subsystem Box: Laser Switch & Buzzer -->
  <rect x="430" y="676" width="982" height="176" rx="10" fill="{C['panel']}" stroke="{C['panel_stroke']}" stroke-width="1.4"/>
  <text x="448" y="698" class="t-sec">3. SWITCHED 650 nm LASER DRIVER (D6 + NPN) &amp; 5 V AUDIO BUZZER (D7)</text>
  <text x="448" y="714" class="t-note">NPN low-side switch isolates the ~25–30 mA KY-008 laser from Arduino D6 and enables lit-minus-dark ambient light cancellation.</text>
""")

    # KY-008 Module Box
    parts.append(f"""
  <rect x="650" y="730" width="174" height="44" rx="6" fill="#FEF2F2" stroke="{C['v5']}" stroke-width="1.8"/>
  <text x="737" y="749" text-anchor="middle" class="t-lbl" fill="{C['v5']}">KY-008 650 nm LASER</text>
  <text x="737" y="764" text-anchor="middle" class="t-mono" fill="{C['muted']}">[S]=+5V · mid=NC · [-]=C</text>
""")
    # +5V into KY-008 [S]
    parts.append(wire([(824, 752), (878, 752)], C["v5"], 2.4))
    parts.append(f'  <rect x="878" y="740" width="66" height="24" rx="5" fill="#FEF2F2" stroke="{C["v5"]}" stroke-width="1.4"/>\n')
    parts.append(f'  <text x="911" y="756" text-anchor="middle" class="t-pin" fill="{C["v5"]}">+5V</text>\n')

    # NPN Transistor Q1 below KY-008 at (620, 796)
    parts.append(npn_transistor(620, 796))
    parts.append(f'  <text x="656" y="794" class="t-lbl">Q1: BC547</text>\n')
    parts.append(f'  <text x="656" y="809" class="t-note">or 2N2222A</text>\n')
    # KY-008 [-] -> Collector (632, 770)
    parts.append(wire([(650, 752), (632, 752), (632, 770)], C["ink"], 2.2))
    # Emitter (632, 822) -> GND
    parts.append(gnd_symbol(632, 822))
    # D6 -> 1k resistor -> Base (596, 796)
    parts.append(resistor_h(512, 796, 84, "Rb = 1 kΩ", -11, C["dig"]))
    parts.append(f'  <rect x="444" y="784" width="60" height="24" rx="5" fill="#F0FDF4" stroke="{C["dig"]}" stroke-width="1.5"/>\n')
    parts.append(f'  <text x="474" y="800" text-anchor="middle" class="t-pin" fill="{C["dig"]}">D6</text>\n')
    parts.append(wire([(504, 796), (512, 796)], C["dig"], 2.4))

    # Vertical divider between Laser and Buzzer
    parts.append(f'  <line x1="996" y1="726" x2="996" y2="836" stroke="{C["panel_stroke"]}" stroke-width="1.2" stroke-dasharray="4 4"/>\n')

    # 5V Buzzer (Right side of Panel 3)
    parts.append(f"""
  <rect x="1030" y="766" width="60" height="24" rx="5" fill="#F0FDF4" stroke="{C['dig']}" stroke-width="1.5"/>
  <text x="1060" y="782" text-anchor="middle" class="t-pin" fill="{C['dig']}">D7</text>
  <circle cx="1172" cy="778" r="28" fill="#FFFFFF" stroke="{C['ink']}" stroke-width="2.2"/>
  <circle cx="1172" cy="778" r="10" fill="#1E293B"/>
  <text x="1172" y="742" text-anchor="middle" class="t-lbl">5 V BUZZER</text>
  <text x="1122" y="770" text-anchor="end" class="t-badge" fill="{C['dig']}">(+)</text>
  <text x="1206" y="770" class="t-badge" fill="{C['gnd']}">(−)</text>
  <text x="1264" y="772" class="t-note">Zero lock &amp;</text>
  <text x="1264" y="787" class="t-note">peak-find tones</text>
""")
    parts.append(wire([(1090, 778), (1144, 778)], C["dig"], 2.4))
    parts.append(wire([(1200, 778), (1232, 778), (1232, 816)], C["gnd"], 2.2))
    parts.append(gnd_symbol(1232, 816))

    # ==================== 5. MAIN TRUNK WIRING (ARDUINO UNO -> SUBSYSTEMS) ====================
    # Clean zero-crossing lanes in X = 324..418!
    # 3.3V -> AS5600 #1 & #2 VCC (y = 196)
    parts.append(wire([(px, pin_y["3.3V"]), (326, pin_y["3.3V"]), (326, 196), as1[0]], C["v33"], 2.4))
    parts.append(dot(472, 196, C["v33"], 3.8))
    parts.append(wire([(472, 196), (472, 138), (946, 138), (946, 196), as2[0]], C["v33"], 2.2))

    # GND -> Common rail UP to AS5600 #1 & #2 (GND+DIR)
    parts.append(wire([(px, pin_y["GND"]), (348, pin_y["GND"]), (348, 220), as1[1]], C["gnd"], 2.4))
    parts.append(dot(472, 220, C["gnd"], 3.5))
    parts.append(wire([(472, 220), (472, 298), (960, 298), (960, 220), as2[1]], C["gnd"], 2.0))

    # +5V -> Clean dedicated pill at x=312..368 (8px clear left of A0 at x=376 — ZERO wire crossings!)
    parts.append(wire([(px, pin_y["5V"]), (312, pin_y["5V"])], C["v5"], 2.4))
    parts.append(f'  <rect x="312" y="{pin_y["5V"]-10}" width="56" height="20" rx="4" fill="#FEF2F2" stroke="{C["v5"]}" stroke-width="1.3"/>\n')
    parts.append(f'  <text x="340" y="{pin_y["5V"]+4}" text-anchor="middle" class="t-b9" fill="{C["v5"]}">+5V BUS</text>\n')

    # A0 (Prism SDA) & A3 (Prism SCL) -> AS5600 #1 (lanes x=376, 390 — start BELOW +5V pill!)
    parts.append(wire([(px, pin_y["A0"]), (376, pin_y["A0"]), (376, as1[2][1]), as1[2]], C["i2c_p"], 2.3))
    parts.append(wire([(px, pin_y["A3"]), (390, pin_y["A3"]), (390, as1[3][1]), as1[3]], C["i2c_p"], 2.3))

    # A4 (Arm SDA) & A5 (Arm SCL) -> AS5600 #2 (routed cleanly along y=308 / 316 channel between Panel 1 and 2!)
    parts.append(wire([(px, pin_y["A4"]), (404, pin_y["A4"]), (404, 308), (972, 308), (972, as2[2][1]), as2[2]], C["i2c_a"], 2.3))
    parts.append(wire([(px, pin_y["A5"]), (416, pin_y["A5"]), (416, 316), (984, 316), (984, as2[3][1]), as2[3]], C["i2c_a"], 2.3))

    # A1 & A2 net labels cleanly beside Uno pins (avoiding tangled crossings through op-amp block)
    parts.append(wire([(px, pin_y["A1"]), (336, pin_y["A1"])], C["ana"], 2.4))
    parts.append(f'  <rect x="336" y="{pin_y["A1"]-10}" width="84" height="20" rx="4" fill="#F0FDFA" stroke="{C["ana"]}" stroke-width="1.3"/>\n')
    parts.append(f'  <text x="378" y="{pin_y["A1"]+4}" text-anchor="middle" class="t-badge" fill="{C["ana"]}">LM358 P1</text>\n')

    parts.append(wire([(px, pin_y["A2"]), (336, pin_y["A2"])], C["ana"], 2.4))
    parts.append(f'  <rect x="336" y="{pin_y["A2"]-10}" width="84" height="20" rx="4" fill="#F0FDFA" stroke="{C["ana"]}" stroke-width="1.3"/>\n')
    parts.append(f'  <text x="378" y="{pin_y["A2"]+4}" text-anchor="middle" class="t-badge" fill="{C["ana"]}">LM358 P7</text>\n')

    # D6 & D7 net tags cleanly beside Uno pins
    parts.append(wire([(px, pin_y["D6"]), (336, pin_y["D6"])], C["dig"], 2.4))
    parts.append(f'  <rect x="336" y="{pin_y["D6"]-10}" width="84" height="20" rx="4" fill="#F0FDF4" stroke="{C["dig"]}" stroke-width="1.3"/>\n')
    parts.append(f'  <text x="378" y="{pin_y["D6"]+4}" text-anchor="middle" class="t-badge" fill="{C["dig"]}">Rb 1kΩ → Q1</text>\n')

    parts.append(wire([(px, pin_y["D7"]), (336, pin_y["D7"])], C["dig"], 2.4))
    parts.append(f'  <rect x="336" y="{pin_y["D7"]-10}" width="84" height="20" rx="4" fill="#F0FDF4" stroke="{C["dig"]}" stroke-width="1.3"/>\n')
    parts.append(f'  <text x="378" y="{pin_y["D7"]+4}" text-anchor="middle" class="t-badge" fill="{C["dig"]}">Buzzer (+)</text>\n')

    # ==================== 6. BOTTOM LEGEND BAR ====================
    ly = 872
    parts.append(f'  <rect x="28" y="{ly}" width="{W-56}" height="48" rx="8" fill="{C["panel"]}" stroke="{C["panel_stroke"]}" stroke-width="1.2"/>\n')
    legend = [
        ("+5V Rail (LM358, KY-008)", C["v5"]),
        ("+3.3V Rail (AS5600 ONLY)", C["v33"]),
        ("Common GND (All Modules)", C["gnd"]),
        ("Prism SW I2C (A0/A3)", C["i2c_p"]),
        ("Arm HW I2C (A4/A5)", C["i2c_a"]),
        ("Photodiode ADC (A1/A2)", C["ana"]),
        ("Digital Control (D6/D7)", C["dig"]),
    ]
    lx = 48
    for text, col in legend:
        parts.append(f'  <line x1="{lx}" y1="{ly+24}" x2="{lx+20}" y2="{ly+24}" stroke="{col}" stroke-width="3.2" stroke-linecap="round"/>\n')
        parts.append(f'  <text x="{lx+28}" y="{ly+28}" class="t-note" fill="{C["ink"]}">{escape(text)}</text>\n')
        lx += 192

    parts.append("</svg>\n")
    out = OUT_DIR / "system_wiring_schematic.svg"
    out.write_text("".join(parts), encoding="utf-8")
    print(f"Wrote {out} ({out.stat().st_size/1024:.1f} KB)")


def build_breadboard_and_pinouts():
    W, H = 1440, 860
    parts = [svg_header(W, H, "PH 3039 Mini-Spectrometer — Component Pinouts & Breadboard Wiring Guide")]

    # ==================== HEADER ====================
    parts.append(f"""
  <text x="28" y="34" class="t-title">Component Pinouts &amp; 400-pt Breadboard Wiring Guide</text>
  <text x="28" y="55" class="t-sub">Quick bench reference to avoid the 3 most common wiring mistakes: LM358 pin numbering, BPW34 cathode notch, and BC547 vs 2N2222A leg order.</text>
  <line x1="16" y1="70" x2="{W-16}" y2="70" stroke="{C['panel_stroke']}" stroke-width="1.2"/>
""")

    # ==================== TOP ROW: 3 COMPONENT PINOUT CARDS ====================
    # --- CARD A: LM358 DIP-8 TOP VIEW (x=28..490, y=90..390) ---
    parts.append(f"""
  <rect x="28" y="90" width="460" height="300" rx="10" fill="{C['panel']}" stroke="{C['panel_stroke']}" stroke-width="1.4"/>
  <text x="46" y="114" class="t-sec">1. LM358 DIP-8 Pinout (Top View, Notch UP)</text>
  <text x="46" y="131" class="t-note">Bare 8-pin IC straddles the breadboard center trench.</text>

  <!-- IC Body -->
  <rect x="206" y="156" width="104" height="174" rx="6" fill="#1E293B" stroke="#0F172A" stroke-width="2"/>
  <path d="M 244 156 A 14 14 0 0 0 272 156" fill="#F8FAFC" stroke="#0F172A" stroke-width="1.5"/>
  <circle cx="220" cy="176" r="4.5" fill="#94A3B8"/>
  <text x="258" y="240" text-anchor="middle" class="t-sec-w">LM358</text>
  <text x="258" y="257" text-anchor="middle" class="t-badge" fill="#94A3B8">DIP-8</text>
""")
    left_pins = [
        (1, "OUT1 → Arduino A1", C["ana"]),
        (2, "IN1− ← BPW34#1, 100k", C["ink"]),
        (3, "IN1+ → GND", C["gnd"]),
        (4, "GND  → GND Rail", C["gnd"]),
    ]
    right_pins = [
        (8, "VCC  → +5V (+0.1µF)", C["v5"]),
        (7, "OUT2 → Arduino A2", C["ana"]),
        (6, "IN2− ← BPW34#2, 100k", C["ink"]),
        (5, "IN2+ → GND", C["gnd"]),
    ]
    for i, (num, txt, col) in enumerate(left_pins):
        py = 182 + i * 40
        parts.append(
            f'  <rect x="192" y="{py-7}" width="14" height="14" rx="2" fill="#CBD5E1" stroke="#475569" stroke-width="1.2"/>\n'
            f'  <text x="216" y="{py+4}" class="t-badge" fill="#E2E8F0">{num}</text>\n'
            f'  <text x="184" y="{py+4}" text-anchor="end" class="t-b9" fill="{col}">{escape(txt)}</text>\n'
        )
    for i, (num, txt, col) in enumerate(right_pins):
        py = 182 + i * 40
        parts.append(
            f'  <rect x="310" y="{py-7}" width="14" height="14" rx="2" fill="#CBD5E1" stroke="#475569" stroke-width="1.2"/>\n'
            f'  <text x="300" y="{py+4}" text-anchor="end" class="t-badge" fill="#E2E8F0">{num}</text>\n'
            f'  <text x="332" y="{py+4}" class="t-b9" fill="{col}">{escape(txt)}</text>\n'
        )
    parts.append(f'  <text x="258" y="366" text-anchor="middle" class="t-note" fill="{C["warn_fg"]}">Place 0.1 µF ceramic cap right across Pin 8 (+5V) and Pin 4 (GND).</text>\n')

    # --- CARD B: BPW34 PHOTODIODE POLARITY (x=508..932, y=90..390) ---
    parts.append(f"""
  <rect x="508" y="90" width="424" height="300" rx="10" fill="{C['panel']}" stroke="{C['panel_stroke']}" stroke-width="1.4"/>
  <text x="526" y="114" class="t-sec">2. BPW34 Photodiode Polarity (Top View)</text>
  <text x="526" y="131" class="t-note">Tiny molded corner dot/notch marks the Cathode (K).</text>

  <!-- Clear epoxy DIP-2 package -->
  <rect x="658" y="148" width="124" height="92" rx="8" fill="#FFFFFF" stroke="#64748B" stroke-width="2"/>
  <!-- Silicon active die -->
  <rect x="688" y="166" width="64" height="56" rx="3" fill="#1E293B" stroke="#0F172A" stroke-width="1.5"/>
  <rect x="695" y="173" width="50" height="42" rx="2" fill="#334155"/>
  <!-- Bond wire -->
  <line x1="720" y1="194" x2="772" y2="194" stroke="#EAB308" stroke-width="1.6"/>
  <!-- Cathode notch marker on left -->
  <circle cx="673" cy="162" r="5.5" fill="{C['v5']}"/>
  <!-- Two leads -->
  <rect x="608" y="187" width="50" height="14" rx="2" fill="#CBD5E1" stroke="#475569" stroke-width="1.5"/>
  <rect x="782" y="187" width="50" height="14" rx="2" fill="#CBD5E1" stroke="#475569" stroke-width="1.5"/>

  <text x="588" y="256" text-anchor="middle" class="t-pin" fill="{C['v5']}">CATHODE (K)</text>
  <text x="588" y="271" text-anchor="middle" class="t-note">Notch / Dot side</text>
  <text x="588" y="286" text-anchor="middle" class="t-b9" fill="{C['ana']}">→ LM358 P2 / P6</text>

  <text x="852" y="256" text-anchor="middle" class="t-pin" fill="{C['gnd']}">ANODE (A)</text>
  <text x="852" y="271" text-anchor="middle" class="t-note">Unmarked side</text>
  <text x="852" y="286" text-anchor="middle" class="t-b9" fill="{C['gnd']}">→ GND Rail</text>

  <rect x="526" y="302" width="388" height="70" rx="6" fill="{C['warn_bg']}" stroke="{C['warn_bd']}" stroke-width="1.1"/>
  <text x="538" y="322" class="t-badge" fill="{C['warn_fg']}">FAST POLARITY CHECK (02_test_laser_photocells.ino)</text>
  <text x="538" y="340" class="t-note" fill="{C['warn_fg']}">• Shine the KY-008 laser onto the silicon die.</text>
  <text x="538" y="356" class="t-note" fill="{C['warn_fg']}">• If ADC reading stays 0, flip the two BPW34 leads (zero risk of damage).</text>
""")

    # --- CARD C: BC547 vs 2N2222A PINOUT (x=952..1412, y=90..390) ---
    parts.append(f"""
  <rect x="952" y="90" width="460" height="300" rx="10" fill="{C['panel']}" stroke="{C['panel_stroke']}" stroke-width="1.4"/>
  <text x="970" y="114" class="t-sec">3. NPN Transistor Pinouts (Flat Face Toward You)</text>
  <text x="970" y="131" class="t-note">BC547 and 2N2222A have REVERSED Collector/Emitter legs!</text>
""")

    def draw_to92(cx: float, cy: float, model: str, legs: tuple[str, str, str]):
        s = f"""
  <rect x="{cx-48}" y="{cy}" width="96" height="68" rx="6" fill="#1E293B" stroke="#0F172A" stroke-width="2"/>
  <text x="{cx}" y="{cy+30}" text-anchor="middle" class="t-sec-w">{escape(model)}</text>
  <text x="{cx}" y="{cy+48}" text-anchor="middle" class="t-badge" fill="#94A3B8">FLAT FACE</text>
"""
        xs = [cx - 28, cx, cx + 28]
        cols = {"C": C["v5"], "B": C["dig"], "E": C["gnd"]}
        roles = {"C": "KY-008 [−]", "B": "1kΩ → D6", "E": "GND"}
        for x, leg in zip(xs, legs):
            col = cols[leg]
            s += (
                f'  <rect x="{x-3}" y="{cy+68}" width="6" height="44" fill="#CBD5E1" stroke="#475569" stroke-width="1.2"/>\n'
                f'  <circle cx="{x}" cy="{cy+124}" r="12" fill="#FFFFFF" stroke="{col}" stroke-width="1.8"/>\n'
                f'  <text x="{x}" y="{cy+128}" text-anchor="middle" class="t-pin" fill="{col}">{leg}</text>\n'
            )
        s += f'  <text x="{cx}" y="{cy+156}" text-anchor="middle" class="t-mono" fill="{C["ink"]}">Left → Right: {legs[0]} · {legs[1]} · {legs[2]}</text>\n'
        s += f'  <text x="{cx}" y="{cy+174}" text-anchor="middle" class="t-note">C={roles["C"]} · B={roles["B"]} · E={roles["E"]}</text>\n'
        return s

    parts.append(draw_to92(1070, 158, "BC547", ("C", "B", "E")))
    parts.append(f'  <line x1="1182" y1="156" x2="1182" y2="352" stroke="{C["panel_stroke"]}" stroke-width="1.2" stroke-dasharray="4 4"/>\n')
    parts.append(draw_to92(1294, 158, "2N2222A", ("E", "B", "C")))

    # ==================== BOTTOM FULL-WIDTH: 400-PT BREADBOARD + STEP-BY-STEP MAP ====================
    parts.append(f"""
  <rect x="28" y="410" width="1384" height="422" rx="10" fill="{C['panel']}" stroke="{C['panel_stroke']}" stroke-width="1.4"/>
  <text x="46" y="434" class="t-sec">4. Practical 400-pt Mini Breadboard Layout &amp; Bench Wiring Checklist</text>
  <text x="46" y="451" class="t-note">Keep the 3.3 V encoder wires completely separate from the breadboard's +5 V rail. Female–Female DuPont jumpers plug straight onto downward AS5600 header pins.</text>

  <!-- Breadboard Body -->
  <rect x="64" y="476" width="840" height="316" rx="12" fill="#FFFFFF" stroke="#94A3B8" stroke-width="2"/>
  <!-- Top +5V / GND power rails -->
  <line x1="112" y1="500" x2="876" y2="500" stroke="{C['v5']}" stroke-width="3"/>
  <text x="102" y="504" text-anchor="end" class="t-pin" fill="{C['v5']}">+5V</text>
  <line x1="112" y1="522" x2="876" y2="522" stroke="{C['i2c_p']}" stroke-width="3"/>
  <text x="102" y="526" text-anchor="end" class="t-pin" fill="{C['gnd']}">GND</text>

  <!-- Center DIP trench -->
  <rect x="86" y="624" width="796" height="22" rx="4" fill="#E2E8F0"/>
  <text x="512" y="639" text-anchor="middle" class="t-badge" fill="#64748B">BREADBOARD CENTER TRENCH (STRADDLE LM358)</text>

  <!-- Bottom 3.3V / GND rail -->
  <line x1="112" y1="744" x2="876" y2="744" stroke="{C['v33']}" stroke-width="3"/>
  <text x="102" y="748" text-anchor="end" class="t-pin" fill="{C['v33']}">3.3V</text>
  <line x1="112" y1="766" x2="876" y2="766" stroke="{C['i2c_p']}" stroke-width="3"/>
  <text x="102" y="770" text-anchor="end" class="t-pin" fill="{C['gnd']}">GND</text>
  <text x="484" y="784" text-anchor="middle" class="t-badge" fill="{C['v33']}">TIE TOP GND RAIL TO BOTTOM GND RAIL — NEVER TIE +5V TO 3.3V</text>

  <!-- Zone 1: LM358 DIP-8 + Feedback Resistors + 0.1uF Cap -->
  <rect x="136" y="592" width="154" height="84" rx="6" fill="#1E293B" stroke="#0F172A" stroke-width="2"/>
  <text x="213" y="629" text-anchor="middle" class="t-sec-w">LM358 DIP-8</text>
  <text x="213" y="647" text-anchor="middle" class="t-b9" fill="#CBD5E1">Top: P8..P5 · Bot: P1..P4</text>
  <!-- 100k feedback resistors above & below -->
  <rect x="136" y="544" width="82" height="24" rx="4" fill="#FEF3C7" stroke="#D97706" stroke-width="1.4"/>
  <text x="177" y="560" text-anchor="middle" class="t-b9" fill="#92400E">100k P7–P6</text>
  <rect x="136" y="694" width="82" height="24" rx="4" fill="#FEF3C7" stroke="#D97706" stroke-width="1.4"/>
  <text x="177" y="710" text-anchor="middle" class="t-b9" fill="#92400E">100k P1–P2</text>
  <rect x="228" y="544" width="62" height="24" rx="4" fill="#FFEDD5" stroke="#EA580C" stroke-width="1.4"/>
  <text x="259" y="560" text-anchor="middle" class="t-b9" fill="#9A3412">0.1 µF</text>
  <text x="213" y="584" text-anchor="middle" class="t-note">Ch 2 (A2) + P8 +5V</text>
  <text x="213" y="730" text-anchor="middle" class="t-note">Ch 1 (A1) + P3/P4 GND</text>

  <!-- Zone 2: Photodiode JST / Jumper Plugs -->
  <rect x="336" y="546" width="144" height="62" rx="6" fill="#F0FDFA" stroke="{C['ana']}" stroke-width="1.6"/>
  <text x="408" y="568" text-anchor="middle" class="t-badge" fill="{C['ana']}">BPW34 #2 (Sensor R)</text>
  <text x="408" y="585" text-anchor="middle" class="t-note">K → LM358 P6 · A → GND</text>
  <text x="408" y="599" text-anchor="middle" class="t-note">2-pin JST / twisted pair</text>

  <rect x="336" y="662" width="144" height="62" rx="6" fill="#F0FDFA" stroke="{C['ana']}" stroke-width="1.6"/>
  <text x="408" y="684" text-anchor="middle" class="t-badge" fill="{C['ana']}">BPW34 #1 (Arm Slit)</text>
  <text x="408" y="701" text-anchor="middle" class="t-note">K → LM358 P2 · A → GND</text>
  <text x="408" y="715" text-anchor="middle" class="t-note">2-pin JST / twisted pair</text>

  <!-- Zone 3: KY-008 NPN Switch -->
  <rect x="526" y="546" width="160" height="62" rx="6" fill="#FEF2F2" stroke="{C['v5']}" stroke-width="1.6"/>
  <text x="606" y="568" text-anchor="middle" class="t-badge" fill="{C['v5']}">KY-008 LASER PLUG</text>
  <text x="606" y="585" text-anchor="middle" class="t-note">[S] → +5V Rail</text>
  <text x="606" y="599" text-anchor="middle" class="t-note">[−] → NPN Collector (C)</text>

  <rect x="526" y="662" width="160" height="62" rx="6" fill="#F0FDF4" stroke="{C['dig']}" stroke-width="1.6"/>
  <text x="606" y="684" text-anchor="middle" class="t-badge" fill="{C['dig']}">BC547 / 2N2222 + 1kΩ</text>
  <text x="606" y="701" text-anchor="middle" class="t-note">D6 → 1kΩ → Base (B)</text>
  <text x="606" y="715" text-anchor="middle" class="t-note">Emitter (E) → GND Rail</text>

  <!-- Zone 4: 5V Buzzer -->
  <rect x="726" y="584" width="132" height="102" rx="8" fill="#F8FAFC" stroke="#475569" stroke-width="1.8"/>
  <circle cx="792" cy="624" r="24" fill="#1E293B"/>
  <circle cx="792" cy="624" r="7" fill="#64748B"/>
  <text x="792" y="666" text-anchor="middle" class="t-badge" fill="{C['ink']}">5 V BUZZER</text>
  <text x="792" y="680" text-anchor="middle" class="t-note">(+)→D7 · (−)→GND</text>

  <!-- Right-side Quick Verification Table -->
  <rect x="932" y="476" width="456" height="316" rx="10" fill="#FFFFFF" stroke="{C['panel_stroke']}" stroke-width="1.5"/>
  <text x="952" y="502" class="t-sec">Step-by-Step Bring-Up Order (Arduino Sketches)</text>
  <line x1="952" y1="514" x2="1368" y2="514" stroke="#E2E8F0" stroke-width="1.2"/>

  <text x="952" y="540" class="t-pin" fill="{C['dig']}">STEP 1 · arduino/01_test_laser</text>
  <text x="952" y="557" class="t-note">Wire KY-008 + 1 kΩ + NPN on D6. Send '1' at 115200 baud to focus dot.</text>

  <text x="952" y="592" class="t-pin" fill="{C['ana']}">STEP 2 · arduino/02_test_laser_photocells</text>
  <text x="952" y="609" class="t-note">Add bare LM358 + 2× BPW34 + 100 kΩ. Confirm A1 &amp; A2 rise under laser.</text>
  <text x="952" y="624" class="t-note">Dark baseline should sit near 0–20 ADC (not saturated at ~750 ADC).</text>

  <text x="952" y="659" class="t-pin" fill="{C['i2c_p']}">STEP 3 · arduino/03_test_dual_as5600</text>
  <text x="952" y="676" class="t-note">Plug both AS5600s onto 3.3 V + GND/DIR + A0/A3 (Prism) &amp; A4/A5 (Arm).</text>
  <text x="952" y="691" class="t-note">Verify both report ONLINE [OK] with magnet status OK as you turn them.</text>

  <text x="952" y="726" class="t-pin" fill="{C['ink']}">STEP 4 · arduino/04_spectrometer_full + run_gui.py</text>
  <text x="952" y="743" class="t-note">Upload main firmware, connect buzzer on D7, then launch python3 run_gui.py.</text>
  <text x="952" y="766" class="t-badge" fill="{C['warn_fg']}">NOTE: If Prism &amp; Arm readings swap, swap the A0/A3 and A4/A5 wire pairs.</text>
""")

    parts.append("</svg>\n")
    out = OUT_DIR / "breadboard_and_pinouts.svg"
    out.write_text("".join(parts), encoding="utf-8")
    print(f"Wrote {out} ({out.stat().st_size/1024:.1f} KB)")


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    build_system_schematic()
    build_breadboard_and_pinouts()


if __name__ == "__main__":
    main()
