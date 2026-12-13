#set page(paper: "a4", margin: (x: 1.5cm, y: 1.25cm))
#set text(size: 8.5pt, hyphenate: false, font: "DejaVu Sans")
#set par(justify: true, leading: 0.46em, spacing: 0.56em)
#set heading(numbering: "1.1")
#show heading.where(level: 1): set text(size: 9.8pt, rgb("#4e7aa1"))
#show heading.where(level: 1): set block(above: 0.65em, below: 0.48em)
#show heading.where(level: 2): set text(size: 8.7pt, rgb("#4e7aa1"))
#show heading.where(level: 2): set block(above: 0.52em, below: 0.40em)
#show figure.caption: set text(size: 7.3pt)
#show figure.where(kind: table): set figure.caption(position: top)
#set figure(gap: 0.30em)

#align(center)[
  #text(size: 12.8pt, weight: "bold")[Lab Report: Automated Prism Spectrometer for Minimum Deviation and Critical Angle Measurements]
]
#v(0.18em)
#grid(
  columns: (1fr, 1fr),
  row-gutter: 0.25em,
  [*Course Code & Name:* PH 3039 : Data Acquisition],
  [*Student Name:* M.W.T.S.Sampath],
  [*Student ID:* s17278],
  [*Lab Partner(s):* Kenura Gunarathna, Kaveesha],
)

#heading(numbering: none, level: 1)[Abstract]
A 3D-printed manual mini-spectrometer built on an Arduino Uno was used to digitise the equilateral glass prism practicals (Experiments 17 and 18). Two 12-bit AS5600 magnetic encoders measured prism incidence $i$ and detector arm angle $phi$ over dual I2C buses, while two BPW34 photodiodes with an LM358 amplifier sampled the transmitted beam (A1) and base-face reflection on a paper diffuser (A2) under a 650 nm laser switched at 9.3 Hz for ambient subtraction. Four minimum-deviation runs and five critical-angle sweeps (3011 rows) were logged in a Python PySide6 desktop app. After inverting the unflipped arm encoder sign, the cleanest full sweep (Run 2, $i = 29.3 degree$ to $61.4 degree$) fits Snell's law with $R^2 = 0.976$ and RMSE $0.61 degree$, giving $D_"min" = 36.73 degree plus.minus 0.17 degree$ and $n = 1.495 plus.minus 0.002$. Across Runs 2 to 4 the trough repeats at $37.45 degree plus.minus 1.54 degree$ ($n = 1.503 plus.minus 0.018$, expanded $U = plus.minus 0.036$ at $k = 2$), matching crown glass ($n approx 1.51$ to $1.52$). In Experiment 18, Sensor R stayed pinned at the LM358 upper rail ($"net"_2 = -135$), preventing direct extraction of $c$ from A2, though the predicted cutoff $i_c approx 27.5 degree$ matches the lower transmission boundary seen in Experiment 17.

= Introduction & Theoretical Background
Conventional PH 3039 prism practicals rely on optical pins and a protractor, which is slow and limits angular resolution to about $0.5 degree$. Replacing pin sighting with magnetic encoders and photodiodes lets angles and beam intensity be logged directly on a PC. For an equilateral prism of apex angle $A = 60 degree$, a ray incident at $i$ refracts at $r_1 = arcsin((sin i) slash n)$, meets the exit face at $r_2 = A - r_1$, and leaves with deviation $d = i + arcsin(n sin r_2) - A$. Deviation reaches a symmetric minimum $D_"min"$ when $r_1 = r_2 = A slash 2$, yielding $n = sin((A + D_"min") slash 2) slash sin(A slash 2)$. When $i$ is reduced until $r_2$ reaches the critical angle $c = arcsin(1 slash n)$, the emergent ray vanishes and total internal reflection (TIR) directs the beam through the prism base; the critical incidence $i_c$ satisfies $sin i_c = n sin(A - c)$, giving an independent route to $n = 1 slash sin c$. The goals were to measure $d(i)$ digitally to find $D_"min"$ and $n$, to record the base-face TIR step to find $c$, and to evaluate the accuracy and failure modes of the sensor chain.

= Experimental Setup & Procedure
== Apparatus & Materials
All optical mounts bolted to one 3D-printed PLA baseplate so the laser axis, the centre of the 40 mm equilateral glass prism, the diffuser window and the arm slit stayed co-planar at 34 mm above the deck. A 650 nm KY-008 laser module was switched from digital pin D6 through a 1 k$Omega$ resistor and an NPN transistor, taking one lit reading (85 ms) and one dark reading (12 ms) per cycle to subtract ambient light. Two AS5600 encoders powered from the Arduino 3.3 V pin read angles without mechanical stops: the prism table (1:1) used open-drain software I2C on A0/A3 ($0.088 degree$ step) and the detector arm used hardware I2C on A4/A5 through a 3:1 printed gear ($0.029 degree$ arm step). Two BPW34 photodiodes fed an LM358 dual op-amp with 100 k$Omega$ feedback resistors: Channel A (A1) sat behind a 1.2 mm vertical slit at radius $R = 96$ mm on the arm, and Channel B (A2) sat behind an A4 paper diffuser 2 mm from the prism base. Firmware `04_spectrometer_full.ino` streamed CSV packets at 115200 baud to a Python PySide6 app (`run_gui.py`) for live plotting and CSV export.

== Experimental Procedure
Before measuring, the arm was aligned with the direct beam and zeroed, the prism was seated in its pocket, and the entry face was aligned by returning its reflection to the laser pinhole card before setting $i = 0 degree$. For Experiment 17, the prism was stepped from about $22 degree$ to $61 degree$, the detector arm was aligned onto the emergent red spot at each step, and angles were logged across four runs (`130254`, `131011`, `131655` and `132035`). Because the beam height missed the 2.7 mm photodiode die behind the slit, A1 remained near its dark baseline (12 counts on most rows), so readings were centred visually on the 1.2 mm slit and captured manually. For Experiment 18, the prism was swept continuously across $-100 degree$ to $+112 degree$ in five logs (`132837` to `133340`) at about 9.3 Hz.

= Results & Data Analysis
== Data Tables
During acquisition the arm encoder sign was not inverted in the GUI, so `arm_raw_deg` recorded negative angles (e.g. $-35.77 degree$ at the trough), causing the online fitter to report invalid fits ($n = 1.15$, $R^2 < 0$). Offline analysis negated `arm_raw_deg` to recover $phi = |"arm"|$, removed stray zero-angle rows, and separated sub-critical points below $i_c$.

#grid(
  columns: (1.08fr, 1.05fr),
  column-gutter: 0.4cm,
  [
    #figure(
      text(size: 7.2pt)[
        #table(
          columns: 5,
          stroke: 0.4pt,
          inset: 2.0pt,
          align: center,
          [*$i$ ($degree$)*], [*$|phi|$ ($degree$)*], [*$d_"cor"$ ($degree$)*], [*Fit ($degree$)*], [*Res ($degree$)*],
          [23.38#super[\*]], [41.45], [51.49], [TIR], [--],
          [27.78#super[\*]], [43.82], [53.47], [TIR], [--],
          [29.27], [48.34], [58.63], [47.48], [+0.86],
          [35.34], [39.58], [46.88], [40.10], [-0.52],
          [40.17], [38.05], [44.20], [37.87], [+0.18],
          [46.15], [35.77], [40.45], [36.81], [-1.04],
          [52.39], [36.32], [40.20], [36.96], [-0.64],
          [55.55], [37.38], [41.04], [37.42], [-0.04],
          [61.35], [38.55], [41.59], [38.88], [-0.33],
        )
      ],
      caption: [Run 2 (`131011`) readings. Rows marked \* lie below $i_c$ and are excluded from the Snell fit ($n = 1.495$).],
    ) <tab1>
  ],
  [
    #figure(
      text(size: 7.2pt)[
        #table(
          columns: (1.15fr, 0.45fr, 1.2fr, 1.2fr, 0.85fr),
          stroke: 0.4pt,
          inset: 2.0pt,
          align: center,
          [*Run*], [*N*], [*$i$ span ($degree$)*], [*Min $|phi|$ ($degree$)*], [*$n$*],
          [1#super[\*]], [6], [21.9--50.7], [23.99], [1.338],
          [2], [7], [29.3--61.4], [35.77], [1.484],
          [3], [5], [28.8--49.8], [37.79], [1.507],
          [4], [9], [28.0--55.0], [38.79], [1.518],
          [*Mean (2--4)*], [*21*], [*28.0--61.4*], [*37.45 $plus.minus$ 1.54*], [*1.503*],
        )
      ],
      caption: [Summary of all four Exp 17 runs. #super[\*]Run 1 had an unzeroed arm offset ($+11.7 degree$ check at end) and is excluded.],
    ) <tab2>
  ],
)

== Model Fitting & Refractive Index Derivation
Nonlinear least-squares fitting of Snell's law to the seven transmission points of Run 2 (@tab1, @fig1) converges to $n = 1.4948 plus.minus 0.0019$, giving $D_"min" = 36.73 degree plus.minus 0.17 degree$ at $i_m = 48.37 degree$ with RMSE $= 0.61 degree$ and $R^2 = 0.9758$. Residuals stay within $-1.04 degree$ to $+0.86 degree$ with no curvature bias. Allowing a prism zero offset $i_0$ shifts $i_0$ by only $-0.75 degree$ ($n = 1.490$, RMSE $= 0.41 degree$, $R^2 = 0.989$), confirming that the pinhole zero was within $1 degree$. Run 1 was excluded because its trough sat $11.8 degree$ below Run 2 and two end-of-run captures at $+11.72 degree$ confirmed an unzeroed arm reference ($23.99 degree + 11.72 degree = 35.71 degree$). Run 3 covered only the descending branch up to $49.8 degree$ and Run 4 rose steeper above $52 degree$, yet the observed troughs across Runs 2 to 4 repeat within $1.54 degree$ SD ($n = 1.503 plus.minus 0.018$).

#figure(
  image("figures/fig1_exp17_snell.svg", width: 89%),
  caption: [Left: sign-corrected Experiment 17 deviation against incidence angle for Runs 2--4 with the Snell fit to Run 2 (solid blue, $n = 1.495$) and nominal parallax-corrected fit (dashed purple, $n = 1.540$). Right: Run 2 Snell fit residuals with $plus.minus 0.61 degree$ RMSE bounds.],
) <fig1>

Because the emergent ray leaves face AC roughly 18 to 24 mm from the pivot while the arm slit orbits at $R = 96$ mm, applying the nominal finite-radius parallax correction shifts Run 2 ($35.3 degree$ to $61.4 degree$, $N = 6$) upward to $D_"min" = 40.69 degree$ and $n = 1.5398 plus.minus 0.0031$ (RMSE $= 0.77 degree$, $R^2 = 0.900$). Standard crown glass ($n approx 1.51$ to $1.52$) lies cleanly between the raw and nominal-parallax curves, since a 3 to 5 mm lateral offset of the prism in its pocket changes the real parallax shift by $1 degree$ to $3 degree$.

#grid(
  columns: (1.02fr, 1fr),
  column-gutter: 0.4cm,
  [
    #figure(
      image("figures/fig2_exp18_diag.svg", width: 98%),
      caption: [Exp 18 Sweep 2 showing `dark2` pinned at the LM358 rail (751), `lit2` drooping to 617, flat `net2 = -135`, and the dashed Fresnel TIR step expected at $i_c approx 27.5 degree$.],
    ) <fig2>
  ],
  [
    Across all five Experiment 18 sweeps (3011 rows, period $107.3 plus.minus 5.1$ ms or 9.32 Hz), the prism encoder tracked smoothly across wide spans, but Sensor R showed no optical step (@fig2, @tab3). Every row sat near $"dark"_2 = 751.3$ ($3.67$ V) and $"lit"_2 = 616.5$ ($3.01$ V), giving a flat $"net"_2 = -134.8 plus.minus 0.6$ ADC.
    #v(0.2em)
    #figure(
      text(size: 7.2pt)[
        #table(
          columns: 5,
          stroke: 0.4pt,
          inset: 1.9pt,
          align: center,
          [*Sweep*], [*N*], [*$i$ span ($degree$)*], [*$"net"_2$ (ADC)*], [*$Delta t$ (ms)*],
          [1 (`132837`)], [627], [-60.7 to 36.1], [-135.0 $plus.minus$ 0.6], [107.3],
          [2 (`133011`)], [713], [-99.0 to 64.0], [-134.6 $plus.minus$ 0.5], [107.3],
          [3 (`133126`)], [658], [-83.2 to 63.9], [-134.7 $plus.minus$ 0.6], [107.3],
          [4 (`133227`)], [475], [-70.0 to 97.3], [-135.1 $plus.minus$ 0.4], [107.3],
          [5 (`133340`)], [538], [-100.4 to 111.6], [-134.8 $plus.minus$ 0.5], [107.3],
        )
      ],
      caption: [Summary of the five logged Experiment 18 sweeps.],
    ) <tab3>
  ],
)

= Error & Uncertainty Analysis
== Sources of Error
*Arm alignment and backlash.* Because the laser dot missed the BPW34 die on A1, peaks were centred on the 1.2 mm slit by eye rather than by photodiode maximum, introducing $0.5 degree$ to $1.5 degree$ scatter between runs alongside minor backlash in the printed 3:1 gear sector. *Parallax geometry.* Uncorrected $|phi|$ underestimates $d$ when the exit point lies above the axis, whereas nominal parallax assumes centred entry; the 0.045 span between $n = 1.495$ and $1.540$ bounds this geometric systematic. *Encoder sign and zeroing.* Leaving the arm sign unflipped broke the live GUI fit (recoverable offline), while Run 1's $11.7 degree$ arm zero error biased that run. *LM358 Channel B fault (Exp 18).* A dark reading of 751 counts ($3.67$ V) equals the positive saturation ceiling of an LM358 on 5 V ($V_"cc" - 1.33$ V), pointing to a loose feedback resistor or open Pin 5 ground on Channel B. When the laser switches on (about 25 to 30 mA), breadboard supply droop pulls the saturated rail down to 617 counts, creating the constant $-135$ reading.

== Uncertainty Calculations
Differentiating the minimum-deviation formula gives $partial n slash partial D_"min" = cos((A + D_"min") slash 2) slash (2 sin(A slash 2)) = 0.0115 thin "deg"^(-1)$ near $D_"min" = 37 degree$. Encoder quantisation adds $u_"enc" = 0.0115 sqrt((0.088^2 + 0.029^2) slash 12) = 0.0003$, which is negligible. For Run 2 alone, the regression standard error is $u_"fit" = 0.0019$ ($U = plus.minus 0.004$ at $k = 2$). Combining this with the cross-run repeatability across Runs 2 to 4 ($"SD"(D_"min") = 1.54 degree$, $u_"run" = 0.0178$) gives $u_c = sqrt(u_"fit"^2 + u_"enc"^2 + u_"run"^2) = 0.0179$ and an expanded uncertainty $U = plus.minus 0.036$ ($k = 2$). Both Run 2 ($1.495$) and the cross-run mean ($1.503$) agree within $1.3%$ and $0.8%$ of BK7 crown glass ($n = 1.515$ at 650 nm).

= Discussion & Conclusion
The dual-I2C AS5600 encoder chain and PySide6 logger operated stably at 9.3 Hz with zero I2C dropouts over more than 3000 packets, showing that a low-cost printed rig captures clean angular data. In Experiment 17, Run 2 reproduces the asymmetric Snell curve ($R^2 = 0.976$, RMSE $= 0.61 degree$), giving $D_"min" = 36.73 degree plus.minus 0.17 degree$ and $n = 1.495 plus.minus 0.002$ within one run, or $n = 1.503 plus.minus 0.036$ ($k = 2$) including cross-run alignment spread. Experiment 18 could not yield $c$ directly because LM358 Channel B stayed rail-saturated ($"net"_2 = -135$), yet Experiment 17 predicts $c = arcsin(1 slash n) = 41.7 degree$ to $42.0 degree$ ($i_c = 27.5 degree$ to $28.2 degree$), matching the lower transmission limit observed near $28 degree$ to $29 degree$ in Runs 2 to 4. Two targeted bench fixes complete the system: tilting the KY-008 barrel by about $1 degree$ onto the A1 photodiode die to enable automatic peak locking, and reseating LM358 Pins 5--7 so Sensor R sits near zero in the dark and resolves the TIR knee directly.
