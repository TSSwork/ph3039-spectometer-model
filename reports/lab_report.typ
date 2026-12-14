#set page(paper: "a4", margin: (x: 1.8cm, y: 1.55cm))
#set text(size: 9.1pt, font: "Manrope", fill: rgb("#1f2937"), hyphenate: false)
#set par(justify: false, leading: 0.62em, spacing: 0.85em)
#set heading(numbering: "1.1")

#show heading.where(level: 1): it => {
  v(0.85em, weak: true)
  text(size: 10.6pt, weight: "bold", fill: rgb("#255785"), it)
  v(0.35em, weak: true)
}
#show heading.where(level: 2): it => {
  v(0.55em, weak: true)
  text(size: 9.4pt, weight: "semibold", fill: rgb("#374151"), it)
  v(0.25em, weak: true)
}
#show figure.caption: set text(size: 7.9pt, fill: rgb("#6b7280"))
#show figure.where(kind: table): set figure.caption(position: top)
#set figure(gap: 0.45em)
#set list(indent: 0.6em, body-indent: 0.5em, spacing: 0.42em)

// Clean booktabs-style table helper
#let clean-table(columns: auto, align: center, ..cells) = {
  set text(size: 8.1pt)
  table(
    columns: columns,
    align: align,
    inset: (x: 6pt, y: 4pt),
    stroke: (_, y) => (
      top: if y == 0 { 0.9pt + rgb("#374151") } else if y == 1 { 0.6pt + rgb("#9ca3af") } else { none },
      bottom: 0.35pt + rgb("#e5e7eb"),
    ),
    ..cells,
  )
}

// Header
#text(size: 14pt, weight: "bold", fill: rgb("#111827"))[
  Automated Prism Spectrometer: Minimum Deviation and Critical Angle
]
#v(0.35em)
#grid(
  columns: (1fr, 1fr),
  row-gutter: 0.32em,
  [#text(fill: rgb("#6b7280"))[Course:] PH 3039 — Data Acquisition],
  [#text(fill: rgb("#6b7280"))[Student:] M.W.T.S. Sampath],
  [#text(fill: rgb("#6b7280"))[Index:] s17278],
  [#text(fill: rgb("#6b7280"))[Partners:] Kenura Gunarathna, Kaveesha],
)
#v(0.3em)
#line(length: 100%, stroke: 0.6pt + rgb("#d1d5db"))

#heading(numbering: none, level: 1)[Abstract]
A 3D-printed manual mini-spectrometer on an Arduino Uno was built to digitise the equilateral glass prism practicals (Experiments 17 and 18). Dual-I2C AS5600 magnetic encoders measured prism incidence $i$ and detector arm angle $phi$, while two BPW34 photodiodes with an LM358 amplifier sampled the transmitted beam (A1) and base-face reflection on a paper diffuser (A2) under a 650 nm laser switched at 9.3 Hz. After correcting the unflipped arm encoder sign, the cleanest full sweep (Run 2) fits Snell's law with $R^2 = 0.976$ and RMSE $0.61 degree$, giving $D_"min" = 36.73 degree plus.minus 0.17 degree$ and $n = 1.495 plus.minus 0.002$. Across Runs 2 to 4 the trough repeats at $37.45 degree plus.minus 1.54 degree$, giving $n = 1.503 plus.minus 0.036$ ($k = 2$), consistent with crown glass ($n approx 1.515$). In Experiment 18, Sensor R stayed pinned at the LM358 upper rail ($"net"_2 = -135$), preventing a direct critical-angle reading from A2.

= Introduction & Theory
Standard pin-and-protractor prism practicals are slow and limited to roughly $0.5 degree$ precision. Digitising the prism and detector angles with magnetic encoders allows full deviation curves to be recorded and fitted directly on a PC.

For an equilateral prism ($A = 60 degree$), a ray at incidence $i$ refracts at $r_1 = arcsin((sin i) slash n)$, reaches the exit face at $r_2 = A - r_1$, and exits with deviation $d = i + arcsin(n sin r_2) - A$. At minimum deviation $D_"min"$ ($r_1 = r_2 = A slash 2$), or at the total internal reflection (TIR) critical angle $c = A - r_1$, the refractive index follows:
$ n = (sin((A + D_"min") slash 2)) / (sin(A slash 2)) #h(2.2em) "and" #h(2.2em) n = 1 / (sin c) $

= Apparatus & Procedure
- *Optics & frame:* A 40 mm equilateral glass prism, 650 nm KY-008 laser (D6 via NPN switch, 85 ms lit / 12 ms dark ambient subtraction), and 1.2 mm arm slit ($R = 96$ mm) sit co-planar at 34 mm on one 3D-printed baseplate.
- *Angle encoders:* Two 12-bit AS5600 sensors (3.3 V) read angles over separate I2C buses — prism table 1:1 on A0/A3 ($0.088 degree$ step) and detector arm 3:1 geared on A4/A5 ($0.029 degree$ step).
- *Photodiodes & software:* Two BPW34 sensors with an LM358 ($100 "k"Omega$ feedback) feed A1 (arm slit) and A2 (A4 paper diffuser beside prism base). Arduino Uno firmware streams CSV at 115200 baud to a Python PySide6 desktop app.

*Procedure.* The arm was zeroed on the direct laser beam, the prism was placed in its pocket, and $i = 0 degree$ was set by reflecting the beam back to the laser pinhole. Four Experiment 17 runs were stepped across $22 degree$ to $61 degree$; because beam height missed the small A1 photodiode die, readings were centred visually on the 1.2 mm slit and logged manually. Five Experiment 18 sweeps (3011 rows at 9.32 Hz) were then recorded continuously while rotating the prism across $-100 degree$ to $+112 degree$.

= Results & Data Analysis
During logging, the arm encoder sign was left unflipped, giving negative raw values (`-35.77°` at the trough) and invalid live fits. Offline analysis negated `arm_raw_deg` to recover $|phi|$ and removed sub-critical points below $i_c$.

#grid(
  columns: (1.08fr, 1fr),
  column-gutter: 0.6cm,
  [
    #figure(
      clean-table(
        columns: (1fr, 1fr, 1fr, 1fr, 1fr),
        [*$i$ ($degree$)*], [*$|phi|$ ($degree$)*], [*$d_"cor"$ ($degree$)*], [*Fit ($degree$)*], [*Res ($degree$)*],
        [29.27], [48.34], [58.63], [47.48], [+0.86],
        [35.34], [39.58], [46.88], [40.10], [-0.52],
        [40.17], [38.05], [44.20], [37.87], [+0.18],
        [46.15], [35.77], [40.45], [36.81], [-1.04],
        [52.39], [36.32], [40.20], [36.96], [-0.64],
        [55.55], [37.38], [41.04], [37.42], [-0.04],
        [61.35], [38.55], [41.59], [38.88], [-0.33],
      ),
      caption: [Run 2 transmission readings ($N = 7$) and Snell fit ($n = 1.495$).],
    ) <tab1>
  ],
  [
    #figure(
      clean-table(
        columns: (1.25fr, 0.55fr, 1.2fr, 0.9fr),
        [*Run*], [*N*], [*Min $|phi|$ ($degree$)*], [*$n$*],
        [1 (unzeroed)\*], [6], [23.99], [1.338],
        [2 (full curve)], [7], [35.77], [1.484],
        [3 (left branch)], [5], [37.79], [1.507],
        [4 (full curve)], [9], [38.79], [1.518],
        [*Mean (2--4)*], [*21*], [*37.45 $plus.minus$ 1.54*], [*1.503*],
      ),
      caption: [Exp 17 trough comparison. \*Run 1 had an $11.7 degree$ arm offset and is excluded.],
    ) <tab2>
  ],
)

#pagebreak()

#figure(
  image("figures/fig1_exp17_snell.svg", width: 96%),
  caption: [Experiment 17 deviation vs incidence angle (left) and Run 2 Snell fit residuals with $plus.minus 0.61 degree$ RMSE bounds (right).],
) <fig1>

*Experiment 17 fit.* Fitting Snell's law to Run 2 (@tab1, @fig1) yields $n = 1.4948 plus.minus 0.0019$, $D_"min" = 36.73 degree plus.minus 0.17 degree$ at $i_m = 48.37 degree$, RMSE $= 0.61 degree$, and $R^2 = 0.976$. Allowing a prism zero shift moves $i_0$ by only $-0.75 degree$, confirming the pinhole zero was within $1 degree$. Applying the nominal finite-radius parallax correction ($R = 96$ mm, $s = 40$ mm) shifts Run 2 ($35.3 degree$ to $61.4 degree$) to $n = 1.540$ ($R^2 = 0.900$); standard crown glass ($n approx 1.515$) lies cleanly between the raw and nominal-parallax curves.

#v(0.25em)
#grid(
  columns: (1.12fr, 1fr),
  column-gutter: 0.6cm,
  align: horizon,
  [
    #figure(
      image("figures/fig2_exp18_diag.svg", width: 100%),
      caption: [Exp 18 Sweep 2: Sensor R stayed flat at $-135$ counts instead of showing the expected TIR step near $i_c approx 27.5 degree$.],
    ) <fig2>
  ],
  [
    *Experiment 18 sweeps.* Across all five logged sweeps (3011 rows, sampling interval $107.3 plus.minus 5.1$ ms or 9.32 Hz), the prism encoder tracked smoothly with zero I2C dropouts. However, Sensor R showed no optical transition (@fig2): every reading stayed locked near $"dark"_2 = 751.3$ ($3.67$ V) and $"lit"_2 = 616.5$ ($3.01$ V), giving a constant $"net"_2 = -134.8 plus.minus 0.6$ ADC across the entire angular range.
  ],
)

= Error & Uncertainty Analysis
- *Visual centering & backlash:* Missing the A1 photodiode die forced manual eye alignment on the 1.2 mm slit, adding $0.5 degree$ to $1.5 degree$ run-to-run scatter alongside minor backlash in the printed 3:1 arm gear.
- *Parallax geometry:* Because the beam exits face AC roughly 18 to 24 mm off-axis, raw $|phi|$ slightly underestimates $d$ while nominal parallax assumes exact centred entry. The 0.045 gap between $1.495$ and $1.540$ bounds this systematic.
- *LM358 Channel B fault (Exp 18):* A dark output of 751 counts ($3.67$ V) matches the positive saturation ceiling of an LM358 on 5 V, pointing to an open feedback resistor or floating Pin 5 ground. Laser current droop (about 25 mA) pulls the saturated rail down to 617 counts, causing the flat $-135$ reading.

*Uncertainty budget.* Near $D_"min" = 37 degree$, sensitivity is $partial n slash partial D_"min" = 0.0115 thin "deg"^(-1)$. Encoder quantisation is negligible ($u_"enc" = 0.0003$), and the Run 2 regression error is $u_"fit" = 0.0019$. Including cross-run repeatability across Runs 2 to 4 ($"SD" = 1.54 degree$, $u_"run" = 0.0178$) gives combined uncertainty $u_c = sqrt(u_"fit"^2 + u_"enc"^2 + u_"run"^2) = 0.0179$ and expanded uncertainty $U = plus.minus 0.036$ ($k = 2$).

= Discussion & Conclusion
The dual-I2C AS5600 encoder chain and PySide6 logger ran reliably at 9.3 Hz with no communication drops, demonstrating that a low-cost 3D-printed rig can digitise prism spectroscopy cleanly. Experiment 17 recovers a clear Snell deviation curve in Run 2 ($R^2 = 0.976$, RMSE $= 0.61 degree$), giving $D_"min" = 36.73 degree plus.minus 0.17 degree$ and $n = 1.495 plus.minus 0.002$ within one run, or $n = 1.503 plus.minus 0.036$ ($k = 2$) across runs — within $0.8%$ of BK7 crown glass ($n = 1.515$).

Although LM358 Channel B rail saturation prevented direct measurement of $c$ in Experiment 18, the Experiment 17 index predicts $c = 41.7 degree$ to $42.0 degree$ ($i_c = 27.5 degree$ to $28.2 degree$), matching the lower transmission cutoff seen near $28 degree$ to $29 degree$ in Runs 2 to 4. Two quick bench fixes complete the instrument: tilting the laser barrel by about $1 degree$ onto the A1 photodiode die for automatic peak capture, and reseating LM358 Pins 5--7 so Sensor R resolves the TIR transition directly.
