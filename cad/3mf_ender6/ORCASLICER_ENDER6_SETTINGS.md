# Creality Ender-6 OrcaSlicer Settings Guide (PH 3039 Spectrometer V2)

## 1. File Format Quick Guide: `.stl` vs `.3mf` vs `.gcode`

| Format | What it contains | What to do with it |
|---|---|---|
| **`.stl`** (`cad/stl_topopt/`) | Single part mesh only (no bed layout or slicer settings) | Load individual parts if re-printing one piece |
| **`.3mf`** (`cad/3mf_ender6/`) | **All 15 pieces (11 distinct parts) pre-arranged on 3 Ender-6 `250 × 250 mm` plates** (`2×` unified cradles, `4×` feet, flat at `Z = 0`) + per-object OrcaSlicer overrides | **Open in OrcaSlicer**, select your lab's **Creality Ender-6 PLA** profile, apply the settings below, and click **Slice** |
| **`.gcode`** | Printer-specific motion, temperatures, Bowden retraction, and start/end macros | Always slice `.gcode` yourself inside OrcaSlicer using the printer's exact profile |

---

## 2. Keep Supports Completely OFF (`Enable support = OFF`)

Every part is verified for zero-support flat printing:
- **4 parts (`01`, `02`, `08`, `10`)** have virtually zero overhang and sit flat at `Z = 0`.
- **7 parts (`02b`, `03`, `05`, `06`, `07`, `08b`, `09`)** only contain short self-bridging openings (`1.2 mm` optical slit, `6.10–6.25 mm` side-insert M3 hex nut slots, `Ø6.35 mm` magnet pockets, `Ø6.9 mm` laser barrel ring, `13.4 mm` diffuser window bar).
- Auto-generated supports plug up the M3 nut slots and the `1.2 mm` optical slit. Turn **Enable support OFF** and let OrcaSlicer's bridging (`100%` cooling fan, `Bridge speed = 25 mm/s`) handle every slot cleanly.

---

## 3. Recommended OrcaSlicer Settings (`0.4 mm` nozzle, Generic PLA)

| OrcaSlicer Tab | Setting | Recommended Value | Why |
|---|---|---|---|
| **Quality** | **Layer height** | Plate 1: **`0.24 mm`**<br>Plate 2 & 3: **`0.20 mm`** | Cuts baseplate print time while keeping gear teeth, slit, and M3 holes crisp |
| **Quality** | **Wall generator** | **`Arachne`** | Adapts line width smoothly on gear teeth and TopOpt ribs |
| **Quality** | **Seam position** | **`Aligned`** (or `Back`) | Keeps seams off gear contact faces and the optical slit |
| **Strength** | **Wall loops** | Plate 1 & 3: **`2`** (`3` on `10_base_foot`, `4` on `02b` & `08b`)<br>Plate 2: **`3`** | Walls carry most of the bending and gear-tooth load |
| **Strength** | **Top / Bottom shells** | **`3` top / `3` bottom** | Rigid enough without wasting hours on thick solid skins |
| **Strength** | **Top / Bottom pattern** | **`Monotonic Line`** / **`Monotonic`** | Flat prism deck and clean protractor ticks |
| **Strength** | **Sparse infill** | **`15%` Gyroid** *(or `Cross Hatch`)* | Isotropic stiffness with no nozzle-crossing bumps |
| **Speed** | **Outer / Inner wall** | **`65 mm/s`** / **`100 mm/s`** | Clean dimensional fit for `608ZZ` bearings and gear mesh |
| **Speed** | **Bridge** | **`25 mm/s`** *(fan `100%`)* | Clean, sag-free nut slots and diffuser bar |
| **Support** | **Enable support** | **OFF** | Zero supports needed on any part |
| **Others** | **Brim type** | Plate 1: **`5 mm` Outer brim**<br>Plate 2: **No brim**<br>Plate 3: **`5 mm` Outer brim** (on `02b`) | Prevents corner lift on the baseplate and anchors the tall shaft pin |

---

## 4. Folder Layout: `individual/` vs `group/`

### `cad/3mf_ender6/individual/` (11 files — recommended for strongest layer bonding)

| Individual `.3mf` File | Qty | Layer Height | Walls | Brim | Supports |
|---|---:|---:|---:|---|---|
| `01_unified_baseplate.3mf` | **1** | `0.24 mm` | `2` | `5 mm` outer | OFF |
| `02_prism_table_gear.3mf` | **1** | `0.20 mm` | `3` | None | OFF |
| `02b_center_shaft_pin.3mf` | **1** | `0.20 mm` | `4` | `5 mm` outer | OFF |
| `03_sensor_r_diffuser_box.3mf` | **1** | `0.20 mm` | `2` | None | OFF |
| `05_manual_detector_arm.3mf` | **1** | `0.20 mm` | `3` | None | OFF |
| `06_arm_slit_head.3mf` | **1** | `0.20 mm` | `2` | None | OFF |
| `07_laser_mount_block.3mf` | **1** | `0.20 mm` | `2` | None | OFF |
| `08_arm_encoder_pinion.3mf` | **1** | `0.20 mm` | `3` | None | OFF |
| `08b_pinion_retention_cap.3mf` | **1** | `0.20 mm` | `4` | None | OFF |
| `09_as5600_cradle.3mf` | **2** | `0.20 mm` | `2` | None | OFF |
| `10_base_foot.3mf` | **4** | `0.20 mm` | `3` | None | OFF |

> Tip for batching `4× 10_base_foot` or `2× 09_as5600_cradle` on one bed: switch **Others → Special mode → Print sequence** to **`By object`** for stronger layer adhesion and zero travel stringing.

### `cad/3mf_ender6/group/` (3 pre-arranged `250 × 250 mm` plates)
1. `group/plate1_baseplate_ender6.3mf` — `01_unified_baseplate` (1 piece) · `5 mm` outer brim
2. `group/plate2_gears_and_arm_ender6.3mf` — `02_prism_table_gear`, `05_manual_detector_arm`, `08_arm_encoder_pinion` (3 pieces) · No brim
3. `group/plate3_mounts_cradles_feet_ender6.3mf` — `07_laser_mount_block`, `06_arm_slit_head`, `03_sensor_r_diffuser_box`, `2× 09_as5600_cradle`, `4× 10_base_foot`, `02b_center_shaft_pin`, `08b_pinion_retention_cap` (11 pieces) · `5 mm` outer brim on `02b`
