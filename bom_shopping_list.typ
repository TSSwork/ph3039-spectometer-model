#set document(
  title: "PH 3039 Mini-Spectrometer — Parts and Shopping List (V2)",
  author: "PH 3039 Lab Project",
)

#set page(
  paper: "a4",
  margin: (x: 1.65cm, y: 1.35cm),
  footer: context [
    #set text(size: 7.7pt, fill: rgb("#6b7280"))
    PH 3039 · Manual USB-Only Mini-Spectrometer (V2 · Zero Glue)
    #h(1fr)
    Page #counter(page).display("1 / 1", both: true)
  ],
)

#set text(font: "Manrope", size: 8.6pt, fill: rgb("#1f2937"), hyphenate: false)
#set par(justify: false, leading: 0.58em, spacing: 0.72em)

#let ink = rgb("#111827")
#let muted = rgb("#6b7280")
#let accent = rgb("#255785")
#let rule-dark = rgb("#374151")
#let rule-mid = rgb("#9ca3af")
#let rule-light = rgb("#e5e7eb")
#let warn-bg = rgb("#fffbeb")
#let warn-bar = rgb("#b45309")

#let section(title) = {
  v(0.85em, weak: true)
  text(size: 10.2pt, weight: "bold", fill: accent, title)
  v(0.28em, weak: true)
}

#let clean-table(columns: auto, align: left, ..cells) = {
  set text(size: 8.0pt)
  table(
    columns: columns,
    align: align,
    inset: (x: 5.5pt, y: 3.9pt),
    stroke: (_, y) => (
      top: if y == 0 { 0.9pt + rule-dark } else if y == 1 { 0.6pt + rule-mid } else { none },
      bottom: 0.35pt + rule-light,
    ),
    ..cells,
  )
}

// ==================== HEADER ====================
#text(size: 7.6pt, weight: "semibold", fill: accent, tracking: 0.06em)[
  PH 3039 · EXPERIMENTS 17 & 18 · BILL OF MATERIALS
]
#v(0.12em)
#text(size: 14.8pt, weight: "bold", fill: ink)[
  Modular Mini-Spectrometer — Parts & Shopping List
]
#v(0.22em)
#text(size: 8.5pt, fill: muted)[
  Manual USB-only V2 build: 11 3D-printed parts (15 pieces), zero glue, zero motors, and no external batteries.
  All sensor and fastener sizes match `cad/stl_topopt/` and `arduino/04_spectrometer_full/`.
]
#v(0.32em)
#line(length: 100%, stroke: 0.6pt + rgb("#d1d5db"))

// ==================== 1. TRONIC.LK ====================
#section("1. Core Optics, Encoders & Bearings (Tronic.lk)")

#clean-table(
  columns: (2.35fr, 0.55fr, 1.1fr, 2.5fr),
  align: (left, center, left, left),
  [*Part*], [*Qty*], [*Source*], [*Role and Buying Notes*],
  [*AS5600* 12-bit magnetic encoder + Ø6×2.5 mm diametric magnet], [2], [Tronic.lk], [Reads prism angle (1:1 on `A0/A3`) and detector arm (3:1 on `A4/A5`). Power both boards at 3.3 V.],
  [*608ZZ* deep groove ball bearing (8×22×7 mm)], [2], [Tronic.lk], [Stacked inside the center collar (14 mm steel span) to keep the prism table rigid without wobble.],
  [*KY-008* 650 nm 5 mW red laser module], [1], [Tronic.lk], [Fixed collimated light source. Twist the brass lens cap gently to focus a crisp spot on the slit.],
  [*LM358* bare DIP-8 dual op-amp IC], [1], [Tronic.lk], [One chip handles both DC photodiode channels (`A1` and `A2`). Buy the bare IC, not the blue `MD0642` module.],
  [*BC547* or *2N2222* NPN transistor], [2], [Tronic.lk], [Switches the laser from Arduino `D6` for lit-minus-dark ambient subtraction (includes 1 spare).],
  [*5 V buzzer* (active or passive)], [1], [Tronic.lk], [Connects to `D7` for zeroing confirmation and peak-lock tones.],
  [*Resistors* (1/4 W): 1 kΩ, 100 kΩ], [5 ea], [Tronic.lk / local], [1 kΩ on the laser transistor base; 100 kΩ feedback resistor on each LM358 photodiode channel.],
  [*0.1 µF* ceramic capacitor], [2], [Tronic.lk / local], [Decoupling across LM358 Pin 8–Pin 4 and the 3.3 V encoder rail.],
)

// ==================== 2. DUINO.LK ====================
#section("2. Photodiodes, Wiring & M3 Fasteners (Duino.lk)")

#clean-table(
  columns: (2.35fr, 0.55fr, 1.1fr, 2.5fr),
  align: (left, center, left, left),
  [*Part*], [*Qty*], [*Source*], [*Role and Buying Notes*],
  [*BPW34* DIP-2 silicon photodiode], [3], [Duino.lk], [2 used (arm slit `A1` + Sensor R diffuser box `A2`) plus 1 spare. Do not substitute a 5 V solar panel.],
  [*DuPont jumper wires* (F–F and M–M, 20 cm)], [1 strip ea], [Duino.lk], [Female ends plug directly onto downward `AS5600` header pins underneath the two encoder covers.],
  [*JST-XH 2-pin* (2.54 mm, 15 cm) wire + header], [3 sets], [Duino.lk], [Optional plug-in leads for the laser and both `BPW34` sensors (makes breadboard teardowns cleaner).],
  [*JST-XH 4-pin* (2.54 mm, 15 cm) wire + header], [2 sets], [Duino.lk], [Optional plug-in leads for the two `AS5600` encoder buses.],
  [*M3 × 10 mm* machine screws], [5], [Duino.lk / local], [Uses 3 (2× arm slit head `06→05`, 1× laser barrel clamp `07`) plus 2 spare.],
  [*M3 × 12 mm* machine screws], [3], [Duino.lk / local], [Uses 1 (`08→08b` arm pinion). Exact length keeps the tip 1.15 mm clear of Magnet 2. Includes 2 spare.],
  [*M3 × 16 mm* machine screws], [16], [Duino.lk / local], [Uses 12 (4× encoder covers `09`, 4× corner legs `10`, 2× laser mount `07`, 2× Sensor R box `03`) plus 4 spare.],
  [*M3 × 25 mm* machine screws], [3], [Duino.lk / local], [Uses 1 (`02→02b` center shaft clamping both `608ZZ` bearings) plus 2 spare.],
  [*M3 hex nuts* (5.5 × 2.4 mm standard)], [20], [Duino.lk / local], [Uses 16 across all side-insert nut slots (6.10–6.25 mm wide for easy finger insertion) plus 4 spare.],
)

#pagebreak()

// ==================== 3. LAB, 3D PRINT & BOOKSHOP ====================
#section("3. Lab Equipment, 3D Printing & Everyday Supplies")

#clean-table(
  columns: (2.25fr, 0.6fr, 1.15fr, 2.5fr),
  align: (left, center, left, left),
  [*Item*], [*Qty*], [*Source*], [*Purpose in Assembly*],
  [*Arduino Uno R3* + USB-B cable], [1], [Lab], [Streams 115200 baud CSV to the PC app and powers the whole rig over USB 5 V / 3.3 V.],
  [*400-pt mini breadboard*], [1], [Lab], [Holds `LM358`, resistors, laser NPN transistor, buzzer, and encoder jumper distribution.],
  [*40 mm equilateral glass prism* ($A = 60 degree$)], [1], [Lab], [Drops directly into the triangular alignment pocket on `02_prism_table_gear`.],
  [*PLA filament* (1.75 mm, matte black/white/color)], [about 128 g], [3D print shop], [All 11 V2 TopOpt parts (15 pieces) at 15% gyroid infill, zero supports. One 1 kg spool prints about 7 rigs.],
  [*Double-sided foam tape*], [1 roll], [Bookshop], [Holds both `AS5600` PCBs flat inside the `09` covers before bolting them under the baseplate so they do not wobble.],
  [*Plain white A4 paper* + clear tape], [Scrap], [Bookshop / home], [One layer across Sensor R's 18 mm window as a matte diffuser, plus a 1.5 mm pinhole card at the laser front for zeroing.],
  [*White PTFE Teflon tape* (optional)], [1 roll], [Hardware / home], [2–3 smooth turns around the Ø28 mm collar reduce friction on the manual detector arm.],
  [*Black electrical tape* + 400-grit sandpaper], [1 ea], [Hardware shop], [Light-seals the back of the Sensor R box and cleans minor print seams if needed.],
)

// ==================== 4. FASTENER QUICK MAP ====================
#section("4. Exact V2 Fastener Map (17 Screws + 16 M3 Nuts, Zero Glue)")

#clean-table(
  columns: (2.2fr, 0.9fr, 0.45fr, 0.45fr, 2.5fr),
  align: (left, center, center, center, left),
  [*Joint*], [*Screw*], [*Qty*], [*Nuts*], [*Fit & Clearance Note*],
  [Prism table (`02` + `02b` through 2× `608ZZ`)], [M3 × 25], [1], [1], [Head sits flush below prism; tip stops 3.45 mm above Magnet 1.],
  [Arm pinion (`08` + `08b` hex cap)], [M3 × 12], [1], [1], [Use 12 mm only (16 mm will push Magnet 2 out of its cup).],
  [2× AS5600 encoder covers (`09` → `01`)], [M3 × 16], [4], [4], [Side-insert nut slots (6.25 × 3.2 mm); 12 mm also works.],
  [4× corner base legs (`10` → `01`)], [M3 × 16], [4], [4], [Side-insert nut slots; leaves 15.1 mm clear under covers for DuPont plugs.],
  [Laser mount (`07` → `01`) + barrel clamp], [M3 × 16 / 10], [2 + 1], [2], [2× 16 mm base flange bolts; 1× 10 mm gentle top barrel clamp.],
  [Sensor R diffuser box (`03` → `02`)], [M3 × 16], [2], [2], [Bolts through 4 mm ears and 7 mm prism table with nuts underneath.],
  [Arm slit head (`06` → `05`)], [M3 × 10], [2], [2], [Use 10 mm so tips stay flush inside the `05` underside nut pockets.],
)

// ==================== 5. PRACTICAL CHECKLIST ====================
#v(0.45em)
#block(
  width: 100%,
  fill: warn-bg,
  stroke: (left: 2.5pt + warn-bar, rest: 0.4pt + rgb("#fde68a")),
  radius: 3pt,
  inset: (x: 9pt, y: 6.5pt),
)[
  #text(size: 8.6pt, weight: "bold", fill: rgb("#92400e"))[Four Mistakes to Avoid Before Buying or Wiring]
  #v(0.18em)
  #set text(size: 8.0pt, fill: rgb("#451a03"))
  + *Buy a bare `LM358` DIP-8 IC, not the blue `MD0642` amplifier board.* The blue module is single-channel and AC-coupled, so it blocks steady DC photodiode light. A bare DIP-8 chip costs under Rs. 60 and drives both channels cleanly.
  + *Power both `AS5600` boards from Arduino 3.3 V, never 5 V.* Standard white 23 × 23 mm `AS5600` boards ship wired for 3.3 V. Tie both `VCC` pins to 3.3 V and both `DIR` pins to `GND`.
  + *Stick each `AS5600` flat inside its cover with double-sided tape before bolting.* Tape keeps the PCB seated parallel to the spinning diametric magnet so angular readings stay smooth and repeatable.
  + *Keep a 2 mm air gap between the prism base and Sensor R.* Never glue or press paper or glass flush against the prism face, or frustrated TIR will shift the measured critical angle.
]

// ==================== 6. BUDGET SUMMARY ====================
#section("5. Estimated Budget Summary (LKR — Verify Current Store Prices)")

#clean-table(
  columns: (2.75fr, 1.3fr, 2.45fr),
  align: (left, center, left),
  [*Category*], [*Est. Cost (LKR)*], [*Notes*],
  [Tronic.lk encoders, bearings, laser, LM358 & passives], [Rs. 1,600 – 2,200], [2× `AS5600`, 2× `608ZZ`, `KY-008`, bare `LM358`, NPNs, buzzer, resistors, caps.],
  [Duino.lk photodiodes, jumpers, JST-XH & M3 bolts], [Rs. 700 – 1,100], [3× `BPW34`, DuPont strips, optional JST-XH sets, M3 screws (10/12/16/25 mm) & nuts.],
  [Bookshop & hardware consumables], [Rs. 150 – 300], [Double-sided foam tape, A4 paper, black tape, sandpaper, optional Teflon tape.],
  [3D printing PLA (about 128 g TopOpt kit)], [Rs. 500 – 550], [Effective share of a roughly Rs. 4,000 / 1 kg spool (1 spool prints about 7 rigs).],
  [*Total complete Manual USB-Only V2 rig*], [*Rs. 2,950 – 4,150*], [Well under the Rs. 5,000 student lab budget, with no motors or Li-Ion cells required.],
)
