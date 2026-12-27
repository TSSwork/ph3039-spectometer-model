# Modular 3D-Printed Mini-Spectrometer (PH 3039 · Experiments 17 & 18)

An open-source, 3D-printable manual mini-spectrometer built for **PH 3039** (Sri Lankan A/L and University Physics Practicals **No. 17** and **No. 18**). The entire V2 kit prints in about **128 g of PLA** with zero supports, bolts together with **zero glue**, and runs off a **single Arduino Uno USB cable** (no motors, no external batteries) for roughly **Rs. 3,000–4,200 LKR**.

1. **Experiment 17 — Minimum Deviation ($D$):** Sweeps the prism incidence angle $i$ across an equilateral glass prism ($A = 60^\circ$) while tracking the exit beam on a manual detector arm, fitting Snell's law and $n = \dfrac{\sin((A + D_{\min})/2)}{\sin(A/2)}$.
2. **Experiment 18 — Critical Angle ($c$):** Sweeps $i$ continuously while a plate-mounted diffuser photodiode (**Sensor R**) monitors the base-face reflection for the total internal reflection (TIR) knee at $i_c$, yielding an independent check $n = \sqrt{1 + \left(\frac{\sin i_c + \cos A}{\sin A}\right)^2}$ on the same prism and laser wavelength.

---

## Interactive Offline Previews & Shopping List

Open any of these directly in a browser (no server needed):

- **[`bom_shopping_list.pdf`](./bom_shopping_list.pdf)** — Printable 2-page shopping list, Sri Lankan suppliers, exact M3 fastener map, and buying checklist (source: [`bom_shopping_list.typ`](./bom_shopping_list.typ)).
- **[`schematics/system_wiring_schematic.svg`](./schematics/system_wiring_schematic.svg)** & **[`schematics/breadboard_and_pinouts.svg`](./schematics/breadboard_and_pinouts.svg)** — Full circuit schematic, `LM358`/`BPW34`/`BC547` pinouts, and 400-pt breadboard wiring guide.
- **[`spectrometer_3d_viewer.html`](./spectrometer_3d_viewer.html)** — Interactive Three.js 3D CAD explorer with exploded assembly view, TopOpt/Standard toggle, live laser ray tracing, and USB-only wiring layout.
- **[`prism_rig_design_report.html`](./prism_rig_design_report.html)** — Interactive 2D Snell/TIR ray-tracing simulator and design rationale.

---

## Repository Layout

```text
.
├── README.md                          # Build, wiring, firmware, and software guide
├── bom_shopping_list.pdf              # Printable 2-page Manual USB-Only V2 BOM
├── bom_shopping_list.typ              # Typst source (Manrope font)
├── spectrometer_3d_viewer.html        # Interactive 3D CAD viewer (Manual USB-Only V2)
├── prism_rig_design_report.html       # Interactive 2D optical simulator & design notes
├── run_gui.py                         # Desktop live-graphing studio launcher (PySide6)
├── arduino/                           # Step-by-step Arduino Uno sketches (each in its own
│   ├── 01_test_laser/                 #   matching folder, as required by Arduino IDE/CLI)
│   ├── 02_test_laser_photocells/
│   ├── 03_test_dual_as5600/
│   └── 04_spectrometer_full/          # Main firmware (115200 baud CSV + human monitor)
├── gui/                               # PySide6 / Qt6 acquisition, Snell/TIR fits & export
├── cad/
│   ├── build_spectrometer.py          # Parametric build123d generator (11 parts, 15 pieces)
│   ├── build_topopt.py                # 2D SIMP FEA topology optimization generator
│   ├── build_3mf_plates.py            # Ender-6 .3mf & grouped print-shop .stl packager
│   ├── generate_viewer.py             # Generates spectrometer_3d_viewer.html
│   ├── stl/                           # 11 watertight standard STLs (flat at Z = 0)
│   ├── stl_topopt/                    # 11 SIMP lightweight STLs (~128 g total PLA)
│   ├── stl_topopt_group/              # 3 grouped print-shop STL plates + PRINT_SHOP_NOTE.txt
│   ├── 3mf_ender6/                    # OrcaSlicer .3mf individual & 3-plate bundles + guide
│   └── step/                          # 11 editable STEP CAD files
├── schematics/                        # Circuit schematic, IC pinouts & breadboard SVGs
│   ├── system_wiring_schematic.svg    # Full Arduino Uno + dual AS5600 + LM358 + KY-008 schematic
│   ├── breadboard_and_pinouts.svg     # LM358 DIP-8, BPW34, BC547/2N2222A & 400-pt breadboard guide
│   └── generate_schematics.py         # Deterministic SVG schematic generator
└── reports/                           # PH 3039 Typst lab report, study guide & handbook PDF
```

---

## Quick Start (Zero to First Measurement)

### 1. 3D Print the 11 Parts (15 Pieces, Zero Supports)

All parts sit flat at `Z = 0`, fit any `220 × 220 mm` bed (Anet A8 / Ender-3 / Ender-6), and require **no supports** (`Enable support = OFF`, `15%` gyroid infill, `0.20 mm` layers, `0.24 mm` OK for the baseplate):

- Sending to a print shop? Hand over the 3 files in [`cad/stl_topopt_group/`](./cad/stl_topopt_group/) together with [`PRINT_SHOP_NOTE.txt`](./cad/stl_topopt_group/PRINT_SHOP_NOTE.txt).
- Slicing yourself in OrcaSlicer? Open the pre-arranged `.3mf` files in [`cad/3mf_ender6/`](./cad/3mf_ender6/) and follow [`ORCASLICER_ENDER6_SETTINGS.md`](./cad/3mf_ender6/ORCASLICER_ENDER6_SETTINGS.md).

### 2. Bolt Together in Order (Zero Glue)

Assemble in this exact sequence so nothing blocks the next part:

1. **Detector arm & pinion:** Slide `05_manual_detector_arm` over the baseplate's central collar, drop `08_arm_encoder_pinion` from above, key `08b_pinion_retention_cap` (with Magnet #2) underneath, and bolt with **`1× M3 × 12 mm`** + side M3 nut.
2. **Bearings & prism table:** Press two stacked `608ZZ` bearings into the center collar, slide `02b_center_shaft_pin` (with Magnet #1 + side M3 nut) up through the bearing bores, seat `02_prism_table_gear` on top, and clamp with **`1× M3 × 25 mm`** (flush counterbore).
3. **Encoders & covers:** Stick both `AS5600` PCBs flat inside the two identical `09_as5600_cradle` covers with double-sided foam tape so they cannot wobble, insert 4 side M3 nuts, and bolt both covers under the baseplate (`4× M3 × 16 mm`).
4. **Corner legs:** Insert 4 side M3 nuts into the four `10_base_foot` legs and bolt to the baseplate corners (`4× M3 × 16 mm`), leaving `15.1 mm` clear underneath for DuPont plugs.
5. **Top optics:** Bolt `07_laser_mount_block` (`2× M3 × 16 mm`, `1× M3 × 10 mm` gentle barrel clamp), `06_arm_slit_head` (`2× M3 × 10 mm`), and `03_sensor_r_diffuser_box` (`2× M3 × 16 mm`, tape one layer of plain white A4 paper across the `18 mm` slot).

### 3. Wire to Arduino Uno (100% USB Powered)

#### Full Circuit Schematic

![PH 3039 Mini-Spectrometer Full Circuit Schematic](./schematics/system_wiring_schematic.svg)

#### Component Pinouts & 400-pt Breadboard Layout

![Component Pinouts and Breadboard Wiring Guide](./schematics/breadboard_and_pinouts.svg)

| Subsystem | Arduino Uno Pins | Critical Notes |
|---|---|---|
| **AS5600 #1 (Prism Table, 1:1)** | `VCC → 3.3V`, `GND/DIR → GND`, `SDA → A0`, `SCL → A3` | Software I2C (open-drain, **power at 3.3 V only**) |
| **AS5600 #2 (Arm Pinion, 3:1)** | `VCC → 3.3V`, `GND/DIR → GND`, `SDA → A4`, `SCL → A5` | Hardware I2C (**power at 3.3 V only**) |
| **LM358 DIP-8 + 2× BPW34** | `Pin 8 → 5V`, `Pins 3/4/5 → GND`, `Pin 1 → A1`, `Pin 7 → A2` | `100 kΩ` feedback on both channels; `0.1 µF` cap across Pins 8–4 |
| **KY-008 Laser (650 nm)** | `+5V → [S]`, `[-] → NPN C`, `D6 → 1 kΩ → NPN B`, `NPN E → GND` | Switched via `BC547` / `2N2222` for lit-minus-dark ambient subtraction |
| **5 V Buzzer** | `(+) → D7`, `(-) → GND` | Zeroing and peak-lock tones |

### 4. Upload Firmware & Test Step-by-Step

Verify each subsystem in order with Arduino IDE or `arduino-cli` (`115200` baud):

```bash
arduino-cli compile --fqbn arduino:avr:uno arduino/01_test_laser
arduino-cli compile --fqbn arduino:avr:uno arduino/02_test_laser_photocells
arduino-cli compile --fqbn arduino:avr:uno arduino/03_test_dual_as5600
arduino-cli compile --fqbn arduino:avr:uno arduino/04_spectrometer_full
arduino-cli upload  -p /dev/ttyACM0 --fqbn arduino:avr:uno arduino/04_spectrometer_full
```

### 5. Launch the Desktop Studio (PySide6 / Qt6)

```bash
pip install PySide6 pyserial numpy scipy
python3 run_gui.py                  # Auto-connects to Arduino Uno (115200 baud)
python3 run_gui.py --port /dev/ttyACM0
python3 run_gui.py --demo           # Virtual BK7 glass (n = 1.515) demo mode without hardware
```

---

## 3D-Printed Parts List (11 Parts · 15 Pieces Total)

All optical axes sit co-planar at **`Z_BEAM = 34.0 mm`** on one unified baseplate (no leveling screws needed).

| STL File (`cad/stl_topopt/`) | Qty | Dimensions (mm) | Purpose |
|---|---:|---|---|
| `01_unified_baseplate.stl` | 1 | `196.0 × 180.0 × 19.0` | TopOpt truss baseplate, stationary `Ø28 mm` collar, dual `608ZZ` seat, protractor ticks |
| `02_prism_table_gear.stl` | 1 | `99.7 × 99.7 × 10.5` | Hand-turned 48T prism deck, `40 mm` prism pocket, flush `M3 × 25` counterbore & inner-race pad |
| `02b_center_shaft_pin.stl` | 1 | `11.4 × 11.4 × 29.0` | `Ø7.85 mm` dual-`608ZZ` sleeve, `Ø11.4 mm` lower shoulder with side M3 nut slot & Magnet #1 cup |
| `03_sensor_r_diffuser_box.stl` | 1 | `40.0 × 23.0 × 18.0` | Fixed `2.0 mm` air gap beside prism base; `18 mm` A4 diffuser window → `BPW34 #2` |
| `05_manual_detector_arm.stl` | 1 | `129.4 × 56.8 × 6.0` | Hand-guided arm pivoting on collar + 36T `3:1` gear sector + pointer + underside M3 nut pockets |
| `06_arm_slit_head.stl` | 1 | `25.0 × 36.0 × 36.5` | `1.2 mm` vertical slit + `BPW34 #1` mount at `Z = 34 mm` + rear wire spout |
| `07_laser_mount_block.stl` | 1 | `24.0 × 42.0 × 41.0` | `Ø6.9 mm` barrel ring + pinhole card slot + `16.2 mm` open rear bay for `KY-008` PCB & driver |
| `08_arm_encoder_pinion.stl` | 1 | `27.6 × 27.6 × 11.6` | 12T `3:1` pinion with flush `M3 × 12` counterbore and anti-rotation drive lugs |
| `08b_pinion_retention_cap.stl` | 1 | `14.6 × 16.9 × 8.1` | Screw-on hex cap keying onto `08` lugs with side M3 nut slot & Magnet #2 cup |
| `09_as5600_cradle.stl` | 2 | `28.4 × 47.0 × 14.9` | Unified `14.9 mm` encoder cover (2× identical, zero spacers) with side M3 nut slots & `1.75 mm` gap |
| `10_base_foot.stl` | 4 | `16.4 × 16.4 × 30.0` | Corner legs with side M3 nut slots (`15.1 mm` clearance under encoder covers) |

---

## M3 Fastener Summary (17 Screws + 16 Hex Nuts)

All through-holes are `Ø3.50 mm` and all side-insert hex nut slots are `6.10–6.25 mm` wide for easy finger insertion.

| Joint | Screw | Qty | M3 Nuts | Notes |
|---|---|---:|---:|---|
| Prism table (`02` + `02b` through `2× 608ZZ`) | `M3 × 25 mm` | 1 | 1 | Head flush below prism; tip stops `3.45 mm` above Magnet #1 |
| Arm encoder pinion (`08` + `08b`) | `M3 × 12 mm` | 1 | 1 | Exact length — stops `1.15 mm` above Magnet #2 (do not use `16 mm`) |
| 2× AS5600 covers (`09` → `01`) | `M3 × 16 mm` | 4 | 4 | Side-insert nut slots (`12 mm` also fits) |
| 4× corner legs (`10` → `01`) | `M3 × 16 mm` | 4 | 4 | Side-insert nut slots |
| Laser mount (`07` → `01`) + barrel clamp | `M3 × 16 mm` + `M3 × 10 mm` | 2 + 1 | 2 | `2× 16 mm` flange bolts; `1× 10 mm` gentle top barrel clamp |
| Sensor R diffuser box (`03` → `02`) | `M3 × 16 mm` | 2 | 2 | Bolts through `4 mm` ears and `7 mm` prism deck |
| Arm slit head (`06` → `05`) | `M3 × 10 mm` | 2 | 2 | Exact length — stays clear of baseplate underneath |
| **Total** | **4 standard lengths** | **17** | **16** | `3× M3×10`, `1× M3×12`, `12× M3×16`, `1× M3×25` + `16× M3 nuts` |

---

## Regenerating the Parametric CAD & 3D Viewer

Requires Python 3.10–3.12 with `build123d`, `trimesh`, `numpy`, and `scipy`:

```bash
python3.12 -m venv .venv_cad
.venv_cad/bin/pip install build123d trimesh numpy scipy
.venv_cad/bin/python cad/build_spectrometer.py
.venv_cad/bin/python cad/build_topopt.py
.venv_cad/bin/python cad/build_3mf_plates.py
.venv_cad/bin/python cad/generate_viewer.py
```
