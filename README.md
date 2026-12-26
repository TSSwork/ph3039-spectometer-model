# lego_Spectometer_for_nic_parc_17_18

A compact, modular **"LEGO-style" 3D-printable mini-spectrometer** designed for **PH 3039** (Sri Lankan A/L & University Physics Practicals **No. 17** and **No. 18**):

1. **Experiment 17 — Angle of Minimum Deviation ($D$):** Measures deviation $d$ vs. angle of incidence $i$ across an equilateral glass prism ($A = 60^\circ$) to obtain $D_{\min}$ and compute $n_{\min} = \dfrac{\sin\left(\frac{A + D_{\min}}{2}\right)}{\sin(A/2)}$ (plus full Snell's-law nonlinear curve fit).
2. **Experiment 18 — Refractive Index by Critical Angle ($c$):** Sweeps $i$ smoothly using a `28BYJ-48` stepper motor while a plate-mounted diffuser photodiode (**Sensor R**) detects the total internal reflection (TIR) knee at $i_c$, yielding an independent measurement $n_{\text{crit}} = \sqrt{1 + \left(\frac{\sin i_c + \cos A}{\sin A}\right)^2}$ on the exact same prism and laser wavelength.

---

## Interactive Previews (Open Offline in Any Browser)

- **[`spectrometer_3d_viewer.html`](./spectrometer_3d_viewer.html)** — Interactive **Three.js 3D CAD Explorer** with exploded LEGO assembly view, live 3:1 gear kinematics, visible `AS5600` spinning N/S diametric magnets (`2.0 mm` air gap), live 3D laser ray tracing, and full non-printed electronics & wiring harness visualization.
- **[`prism_rig_design_report.html`](./prism_rig_design_report.html)** — Standalone interactive 2D optical simulator (Exp 17 & Exp 18 synchronized curves) and full design rationale report (printable to PDF).

---

## Repository Structure

```text
.
├── README.md
├── spectrometer_3d_viewer.html   # Interactive Three.js 3D CAD & wiring explorer
├── prism_rig_design_report.html  # Interactive 2D optics simulator + design report
├── refractive index and.pdf      # Practical handbook reference (Experiments 17 & 18)
└── cad/
    ├── build_spectrometer.py     # Parametric build123d CAD generator (all 13 V2 parts, 0 glue, 0 spacers)
    ├── build_topopt.py           # 2D Q4 SIMP FEA topology optimization generator (cad/stl_topopt/)
    ├── build_3mf_plates.py       # Ender-6 3-plate .3mf + grouped .stl plate packager
    ├── generate_viewer.py        # Packs build123d meshes into spectrometer_3d_viewer.html
    ├── assembly_meshes.json      # Generated Three.js mesh bundle
    ├── stl/                      # 13 standard watertight, flat-printable STL files (Anet A8 / Ender-6)
    ├── stl_topopt/               # 13 SIMP topology-optimized lightweight STL files (faster print, drop-in compatible)
    ├── 3mf_ender6/               # Ready-to-slice Ender-6 individual & 3-plate .3mf bundles + OrcaSlicer guide
    └── step/                     # 13 editable STEP CAD files
```

---

## Modular 3D-Printed "LEGO" Parts (V2 — 13 Watertight STLs, 17 Printed Pieces, Zero Glue)

All optical components mount to **one unified flat baseplate** so the Laser, Prism mid-height, Sensor R diffuser window, and Manual Arm slit stay permanently co-planar at **`Z_BEAM = 34.0 mm`** (zero leveling screws required). All parts are pre-oriented flat at `Z = 0` and fit on a standard **Anet A8 (`220 × 220 mm`)** or **Creality Ender-6 (`250 × 250 mm`)** bed.

| STL File | Qty | Dimensions (mm) | Purpose |
|---|---:|---|---|
| `01_unified_baseplate.stl` | 1 | `196.0 × 180.0 × 19.0` | Sculpted lightweight 4 mm baseplate with TopOpt truss cutouts (`0%` overhang), stationary Ø28 mm arm collar, dual `608ZZ` seat, top-drop-in `28BYJ-48` opening, degree ticks, widened `Y = ±16.5 mm` KY-008 holes |
| `02_prism_table_gear.stl` | 1 | `99.7 × 99.7 × 10.5` | Lightened 48T (`m = 2.0`) geared prism deck + 40 mm prism pocket + flush top `M3 × 25` counterbore + `Ø11.2 mm` inner-race clamp pad |
| `02b_center_shaft_pin.stl` | 1 | `11.4 × 11.4 × 29.0` | `Ø7.85 mm` sleeve through **dual `608ZZ`** bearings + `Ø11.4 mm` lower shoulder w/ open side-insert M3 hex nut slot (`Z = -7.2..-4.0 mm`) & removable Magnet #1 pocket (`1.75 mm` over `AS5600 #1`) |
| `03_sensor_r_diffuser_box.stl` | 1 | `40.0 × 23.0 × 18.0` | Fixed `2.0 mm` air gap beside prism base (`u = 27 mm` from vertex $B$); 18 mm white paper diffuser window → 1× `BPW34 #2` + outward rear wire spout |
| `04_stepper_pinion.stl` | 1 | `35.7 × 35.7 × 15.5` | 16T (`m = 2.0`) pinion pressing onto `28BYJ-48` 5 mm Double-D shaft (`3:1` drive ratio) |
| `05_manual_detector_arm.stl` | 1 | `129.4 × 56.8 × 6.0` | Hand-guided arm pivoting on Ø28 mm collar + 36T `3:1` gear sector + pointer + easy `6.10 mm` underside M3 hex nut pockets |
| `06_arm_slit_head.stl` | 1 | `25.0 × 36.0 × 36.5` | 1.2 mm vertical slit + `BPW34 #1` housing at `Z_BEAM = 34 mm` + outward rear wire spout |
| `07_laser_mount_block.stl` | 1 | `24.0 × 42.0 × 41.0` | Closed `Ø6.9 mm` front barrel ring + pinhole slot + wide **`16.2 mm` open-top/open-back bay** clearing the `15 × 24 mm` KY-008 PCB & vertical driver circuit |
| `08_arm_encoder_pinion.stl` | 1 | `27.6 × 27.6 × 11.6` | 12T (`m = 2.0`) pinion driven `3:1` by arm sector; flush top `M3 × 12` counterbore & bottom anti-rotation lugs (0 glue!) |
| `08b_pinion_retention_cap.stl` | 1 | `14.6 × 16.9 × 8.1` | Screw-on hex cap keying onto `08` lugs under baseplate w/ side-insert M3 hex nut slot + removable Magnet #2 pocket (`1.75 mm` over `AS5600 #2`) |
| `09_as5600_cradle.stl` | 2 | `28.4 × 47.0 × 14.9` | **Unified plug-and-play cradle (print 2× identical, 0 spacers!)** with generous `6.25 × 3.2 mm` side-insert M3 hex nut slots & straight downward DuPont header slots |
| `10_base_foot.stl` | 4 | `16.4 × 16.4 × 30.0` | Corner stand-off feet w/ easy `6.25 × 3.2 mm` side-insert M3 nut slots (`15.1 mm` clear under both `AS5600` cradles for DuPont plugs) |
| `11_stepper_under_cradle.stl` | 1 | `45.0 × 34.0 × 12.5` | Anti-vibration bottom support cup clamping the `28BYJ-48` body from underneath via the same 2× `M3 × 25 mm` ear bolts |

**Recommended Anet A8 / Ender-6 print settings:** PLA, `0.2 mm` layer height (`0.24 mm` OK for Plate 1 baseplate), `3` walls (`4` walls on `02b_center_shaft_pin`), `15%` gyroid infill, **no supports** (use a `5 mm` outer brim on Plate 1 & Plate 3, no brim on Plate 2 gears). Total estimated PLA mass across all 17 printed pieces: **~139 g** (~14% of a 1 kg spool).

---

## M3 Fastener & Nut Hardware List (V2 — Zero Glue)

All M3 holes are `Ø3.50 mm` and all M3 hex nut slots are `6.10–6.25 mm` AF × `3.0–3.2 mm` for easy finger insertion (standard M3 hex nuts: `5.5 mm` AF, `2.4 mm` thick).

| Joint | Screw Size | Qty | M3 Hex Nuts | Clearance / Notes |
|---|---|---:|---:|---|
| Prism Table (`02` + `02b` across dual `608ZZ`) | **`M3 × 25 mm`** | 1 | 1 | Head flush below prism; tip stops `3.45 mm` above Magnet #1 |
| Arm Encoder Pinion (`08` + `08b`) | **`M3 × 12 mm`** | 1 | 1 | **Exact length!** Stops `1.15 mm` above Magnet #2 (do not use `16 mm`) |
| 2× Unified AS5600 Cradles (`09` → `01`) | **`M3 × 16 mm`** *(or `12 mm`)* | 4 | 4 | Side-insert nut slots (`6.25 × 3.2 mm`), `100%` nut engagement |
| 4× Corner Feet (`10` → `01`) | **`M3 × 16 mm`** | 4 | 4 | Side-insert nut slots (`6.25 × 3.2 mm`) |
| Fixed Laser Mount (`07` → `01`) + Barrel Clamp | **`M3 × 16 mm`** + **`M3 × 10 mm`** | 2 + 1 | 2 | `2× 16 mm` on flange (`6 + 4 mm`), `1× 10 mm` gentle top barrel clamp |
| Sensor R Diffuser Box (`03` → `02`) | **`M3 × 16 mm`** | 2 | 2 | Through `4 mm` box ears + `7 mm` prism table + nut underneath |
| Arm Slit Head (`06` → `05`) | **`M3 × 10 mm`** | 2 | 2 | **Exact length!** Engages captive nut in `05` while staying clear of baseplate |
| Stepper `28BYJ-48` + Under-Cradle (`11`) *(optional)* | **`M3 × 25 mm`** | 2 | 2 | Clamps motor ears → baseplate → captive nuts in `11` |
| **Total (Full Kit / Manual-Only)** | **4 standard lengths** | **19** *(17)* | **18** *(16)* | `3× M3×10`, `1× M3×12`, `12× M3×16`, `3× M3×25` + `18× M3 nuts` |

---

## Hardware BOM & Wiring Architecture (Target < Rs. 5,000 LKR)

| Component | Qty | Role |
|---|---:|---|
| `28BYJ-48` 5V Stepper + `ULN2003` driver | 1 | Drives prism table via `3:1` printed gear (built-in `JST-XH 5P`) |
| `AS5600` Magnetic Encoder + Ø6×2.5 mm diametric magnet | 2 | **Power at `3.3V` from Arduino `3.3V` pin!** `#1` prism angle (I2C `A4/A5`); `#2` manual arm angle (Analog `OUT` → `A0`, `3:1` geared) |
| `BPW34` Silicon Photodiode | 2 | `#1` Arm slit detector (Exp 17); `#2` Sensor R diffuser box (Exp 18) |
| `LM358` DIP-8 Dual Op-Amp IC + resistors/caps | 1 | 2-channel DC photodiode amplifier on breadboard (`A1`, `A2`) |
| `KY-008` 650 nm 5 mW Red Laser Module | 1 | Fixed collimated source switched via `D6` + NPN transistor (ambient cancellation) |
| `5V` Buzzer | 1 | Audio peak-lock & sweep alert (`D7`) |
| `608ZZ` Deep Groove Ball Bearing (`8×22×7 mm`) | 2 | Stacked vertically inside the `15 mm` center collar (`14 mm` dual-bearing column → zero prism table wobble) |
| `LM2596` / `Mini360` 5V Buck Converter + `2× 18650` casing | 1 | Steps `7.4–8.4V` battery pack down to `5.0V` exclusively for `ULN2003` (common `GND` only; Arduino logic runs cleanly on USB `5V`) |
| `JST-XH 2.54 mm` Connector Sets + M3×10/12/16/25 screws & M3 nuts | 4× 2P, 2× 4P; 19 screws, 18 nuts | Plug-and-play LEGO wire harness & zero-glue bolted assembly (see M3 Fastener Table above) |

---

## Desktop Live-Graphing GUI (PySide6 / Qt6)

Real-time acquisition and analysis app for `arduino/04_spectrometer_full/04_spectrometer_full.ino` (115200 baud CSV stream on a dedicated `QThread`, live `QtCharts` graphing, Snell & TIR solvers, and CSV/PNG export):

```bash
python3 run_gui.py                  # Open GUI and connect to /dev/ttyACM0
python3 run_gui.py --port /dev/ttyACM0
python3 run_gui.py --demo           # Virtual BK7 (n=1.515) demo mode without hardware
```

- **Left Sidebar:** Live health & raw stream for both `AS5600` encoders (`A0/A3`, `A4/A5`), both `BPW34` photodiodes (`A1`, `A2`), laser modes (`a`/`1`/`0`), buzzer (`b`), zero (`z`), sign flips (`r`/`f`), and parallax correction toggle (`R = 96 mm`, `s = 40 mm`).
- **Experiment 17 Tab:** Live arm slit peak-finder (`A1` vs arm angle), live deviation `d` vs `i` Snell nonlinear fit (`D_min`, `i_m`, `n_17 ± Δn`), interactive Table 17.1 with target checklist, and CSV/PNG export.
- **Experiment 18 Tab:** Live Sensor R (`A2`, A4 diffuser) intensity vs `i`, Fresnel reflectance overlay, `-dI/di` TIR knee edge detector (plus manual `i_c` cursor override), exact `c`, `OSR = 2c`, `n_18 ± Δn`, Exp 17 cross-check, binned table, and CSV/PNG export.

---

## Regenerating the Parametric CAD & 3D Viewer

Requires Python 3.10–3.12 with `build123d`, `trimesh`, and `numpy`:

```bash
python3.12 -m venv .venv_cad
.venv_cad/bin/pip install build123d trimesh numpy
.venv_cad/bin/python cad/build_spectrometer.py
.venv_cad/bin/python cad/generate_viewer.py
```
