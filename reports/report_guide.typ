#set page(paper: "a4", margin: (x: 2.0cm, y: 1.8cm), numbering: "1 / 1")
#set text(size: 9.8pt, font: "Manrope", fill: rgb("#1f2937"), hyphenate: false)
#set par(justify: false, leading: 0.68em, spacing: 0.9em)
#set heading(numbering: "1.1")

#show heading.where(level: 1): it => {
  v(1.1em, weak: true)
  text(size: 12pt, weight: "bold", fill: rgb("#255785"), it)
  v(0.4em, weak: true)
}
#show heading.where(level: 2): it => {
  v(0.75em, weak: true)
  text(size: 10.2pt, weight: "semibold", fill: rgb("#111827"), it)
  v(0.3em, weak: true)
}
#set list(indent: 0.8em, body-indent: 0.55em, spacing: 0.5em)

#let note(title, body) = block(
  width: 100%,
  fill: rgb("#f3f6fa"),
  stroke: (left: 2.5pt + rgb("#255785")),
  inset: (x: 11pt, y: 8pt),
  radius: (right: 4pt),
  [
    #text(weight: "bold", fill: rgb("#1e3a5f"))[#title]
    #v(0.25em)
    #body
  ],
)

#let clean-table(columns: auto, align: left, ..cells) = {
  set text(size: 8.8pt)
  table(
    columns: columns,
    align: align,
    inset: (x: 7pt, y: 5pt),
    stroke: (_, y) => (
      top: if y == 0 { 0.9pt + rgb("#374151") } else if y == 1 { 0.6pt + rgb("#9ca3af") } else { none },
      bottom: 0.35pt + rgb("#e5e7eb"),
    ),
    ..cells,
  )
}

// Title
#text(size: 15.5pt, weight: "bold", fill: rgb("#111827"))[
  Study Guide: How `lab_report.typ` Was Built from Your Data
]
#v(0.2em)
#text(size: 9.5pt, fill: rgb("#6b7280"))[
  Personal walkthrough of every decision, calculation, plot, and viva answer behind your PH 3039 lab report.
]
#v(0.35em)
#line(length: 100%, stroke: 0.7pt + rgb("#d1d5db"))

= Why the Report Is Structured This Way
Your 2-page report (`reports/lab_report.typ`) follows the exact PH 3039 template order while cutting anything that does not help a lecturer grade your physics and data-acquisition work:

#clean-table(
  columns: (1.1fr, 2.5fr),
  [*Section*], [*What it proves to the lecturer*],
  [Abstract], [Gives the full result up front: what you built, your measured $n = 1.503 plus.minus 0.036$, and the honest Exp 18 finding.],
  [1. Introduction], [Shows you know the two core prism equations ($D_"min"$ and $c$) and why encoders beat pins and protractors.],
  [2. Apparatus], [Documents the real hardware you built (dual-I2C AS5600, LM358 + BPW34, 650 nm laser switching, PySide6 GUI) cleanly in bullets.],
  [3. Results], [Presents the cleaned Run 2 table, compares all 4 runs, shows the Snell fit + residuals, and diagnoses the Exp 18 sweeps.],
  [4. Error & Uncertainty], [Explains *why* errors happened physically (eye alignment, parallax, LM358 rail clamp) and propagates a proper uncertainty budget.],
  [5. Conclusion], [States the final refractive index, compares against BK7 crown glass ($1.515$), and names the exact two bench fixes needed next.],
)

= What Actually Happened Inside Your `data/` CSV Files
Before writing a single line of the report, all nine CSV files in `data/` (4 Exp 17 files + 5 Exp 18 files) were checked numerically. Four real things showed up immediately, and explaining them honestly makes the report much stronger than hiding them.

== Why the GUI CSV Header Showed `n = 1.15` and `R² = -161`
During logging, the detector arm encoder rotated in the negative direction, so every valid arm angle in the CSV was stored as a negative number (for example `-35.77°` instead of `+35.77°`). Because `Flip arm (f)` was not toggled in the GUI, the live Snell fitter received negative deviations and clamped to its lower bound (`n = 1.15`).

*Fix applied offline:* Negating `arm_raw_deg` ($|phi| = -"arm_raw_deg"$) immediately restored the real U-shaped minimum-deviation curve. No data was invented — only the sign convention was corrected.

== Why Run 1 Was Excluded (and How We Proved It)
In Run 1 (`130254`), the minimum deviation sat at `23.99°`, which is `11.8°` lower than Runs 2–4 (`35.8°–38.8°`). That would give an impossible glass index of `n = 1.338` (water!). Looking at the last two rows of Run 1 solved the mystery: both were captured at `+11.72°` when checking straight-through alignment. Adding that zero offset back gives:
$ 23.99 degree + 11.72 degree = 35.71 degree $
which matches Run 2 (`35.77°`) almost identically. So Run 1 was excluded because the arm was not zeroed at straight-through, not because we "cherry-picked" data.

== Why Two Rows of Run 2 (`23.38°`, `27.78°`) Were Excluded from the Fit
For a $60 degree$ glass prism with $n approx 1.50$, light entering below the critical incidence angle $i_c approx 27.5 degree$ hits the second face AC steeper than the critical angle $c approx 42 degree$ and undergoes total internal reflection (TIR). A normal transmitted beam physically *cannot* exist below $i_c$. The two readings logged at `23.38°` and `27.78°` were grazing or secondary reflections, so keeping them in the Snell formula broke the fit (Snell's law returns `NaN` there). Excluding points below $i_c$ left the 7 true transmission points from `29.27°` to `61.35°`.

== Why `A1` Stayed Near `12` Counts in Experiment 17
In the CSVs, `peak_a1_adc` stayed around `12` (the dark baseline) on almost every row because the laser spot was slightly above/below the small $2.7 times 2.7$ mm photodiode die behind the 11 mm tall slit. You still saw the red laser spot pass cleanly through the `1.2 mm` slit and pressed Capture by hand — so the *encoder angles* were real, while peak centering was done by eye instead of by photodiode auto-trigger. That is why the report openly states this in Section 2 and lists visual centering as the main cause of the `1.5°` run-to-run scatter in Section 4.

= Step-by-Step Math Behind Every Number in the Report

== Finding $n$ from Minimum Deviation ($D_"min"$)
At minimum deviation, the ray passes symmetrically through the prism ($r_1 = r_2 = A slash 2 = 30 degree$, and $i = e$). Snell's law at the entry face gives:
$ n = (sin((A + D_"min") slash 2)) / (sin(A slash 2)) = (sin(30 degree + D_"min" slash 2)) / (sin 30 degree) = 2 sin(30 degree + D_"min" slash 2) $

Plugging in your numbers:
- *Run 2 Snell fit* ($D_"min" = 36.73 degree$): $n = 2 sin(30 degree + 18.365 degree) = 2 sin(48.365 degree) = 1.4948$.
- *Mean trough across Runs 2–4* ($D_"min" = 37.45 degree$): $n = 2 sin(30 degree + 18.725 degree) = 2 sin(48.725 degree) = 1.5030$.
- *Standard BK7 crown glass reference:* $n = 1.515$ at 650 nm. Your cross-run mean (`1.503`) is within *0.8%* of it.

== What the Snell Nonlinear Fit, RMSE, and $R^2$ Mean
Instead of trusting only a single lowest point (which can shift if one hand reading is slightly off), we fitted the full exact curve:
$ d(i; n) = i + arcsin(n sin(60 degree - arcsin((sin i) / n))) - 60 degree $
to all 7 transmission points of Run 2 at once by adjusting $n$ until the sum of squared residuals was minimised.
- *Residual* $= |phi|_"measured" - d_"fit"(i)$ for each point (plotted in the right panel of Figure 1). Every point sits within $-1.04 degree$ to $+0.86 degree$ of the theoretical curve.
- *RMSE $= 0.61 degree$* is the root-mean-square average of those 7 residuals — the typical error of a single point on Run 2.
- *$R^2 = 0.976$* means Snell's law explains 97.6% of the variation in your measured angles.
- *Why we checked a zero shift $i_0$:* Letting the fitter also slide $i$ horizontally gave $i_0 = -0.75 degree$ (tiny!), proving your manual laser pinhole alignment at $i = 0 degree$ was already accurate to better than $1 degree$.

== Why Parallax Correction Was Shown as an Upper Bound (`1.540`)
Look at the geometry of your 3D-printed rig: the detector arm orbits around the prism table pivot at radius $R = 96$ mm, *not* around the point where the ray actually exits face AC. Inside a 40 mm prism, the ray travels about 18–24 mm to face AC before bending downward, so the arm angle $|phi|$ is slightly smaller than the true ray deviation $d$ (by roughly $3 degree$ to $6 degree$).

When we applied the ideal parallax formula (which assumes the laser strikes the exact geometric midpoint of face AB), Run 2 shifted up to $n = 1.540$ with a slightly worse fit ($R^2 = 0.900$ vs $0.976$). Why did it slightly overshoot `1.515`? Because if the prism sits even 3–5 mm off-centre in its pocket, the real parallax offset is smaller than the ideal formula predicts. Reporting raw (`1.495`) and nominal parallax (`1.540`) brackets the true refractive index honestly and shows deep understanding of your own apparatus.

= Why Experiment 18 Was Diagnosed as an LM358 Wiring Fault
Across all 5 Experiment 18 sweeps (3,011 rows, logged every `107.3 ms` = `9.32 Hz`), two numbers immediately exposed what went wrong on Sensor R (`A2`):
1. *`dark2 = 751` counts (`3.67 V`)* when the laser was OFF. On a `5.0 V` supply, an `LM358` op-amp cannot swing all the way to `5.0 V` — its datasheet maximum output ceiling is $V_"cc" - 1.33 "V" approx 3.67 "V"$. A dark reading stuck at `751` means Channel B was slammed against its upper rail (open `100 kΩ` feedback path or loose Pin 5 ground).
2. *`lit2 = 617` counts (`3.01 V`)* when the laser switched ON, giving `net2 = lit2 - dark2 = -135` at *every* angle from $-100 degree$ to $+112 degree$. Turning the 650 nm laser ON draws about 25–30 mA on the breadboard, sagging the 5 V rail / shifting ground bounce and dragging the saturated op-amp ceiling down by about 0.66 V.

#note("Why we added the dashed green Fresnel curve in Figure 2")[
  Just plotting three flat lines looks empty. Adding the theoretical Fresnel TIR step predicted from your Experiment 17 result ($n = 1.495 arrow c = arcsin(1 slash 1.495) = 42.0 degree arrow i_c = 27.5 degree$) immediately shows the reader what *should* have appeared once LM358 Pins 5–7 are reseated — and links Experiment 18 directly back to the $28 degree$–$29 degree$ lower transmission cutoff you actually observed in Experiment 17!
]

= The Uncertainty Budget in Plain English
Lecturers love seeing *which* error source actually dominates instead of guessing. Here is how each term in Section 4 was computed:

1. *Sensitivity factor:* How much does $n$ change if $D_"min"$ is off by $1 degree$? Differentiating $n = 2 sin(30 degree + D_"min" slash 2)$ with respect to $D_"min"$ (converting radians to degrees by multiplying by $pi slash 180$):
   $ (partial n) / (partial D_"min") = cos(30 degree + 37 degree / 2) dot pi / 180 = cos(48.5 degree) dot 0.01745 = 0.0115 thin "deg"^(-1) $
   So every $1 degree$ error in $D_"min"$ changes $n$ by `0.0115`.

2. *Three independent uncertainty components:*
   - *Encoder quantisation ($u_"enc"$):* Uniform rounding of a digital step $q$ has standard uncertainty $q slash sqrt(12)$. Combining the prism step ($0.088 degree$) and 3:1 arm step ($0.029 degree$) gives $u_"enc" = 0.0115 sqrt((0.088^2 + 0.029^2) slash 12) = 0.0003$. Completely negligible!
   - *Single-run fit error ($u_"fit"$):* From the Run 2 nonlinear regression Jacobian and residual spread (`0.61°`), the statistical error in $n$ is `0.0019`.
   - *Run-to-run repeatability ($u_"run"$):* Runs 2, 3, and 4 gave troughs of `35.77°`, `37.79°`, and `38.79°`. Their sample standard deviation is `1.54°`, which multiplies by `0.0115` to give $u_"run" = 0.0178$.

3. *Combined and expanded uncertainty:* Adding independent variances in quadrature:
   $ u_c = sqrt(0.0019^2 + 0.0003^2 + 0.0178^2) = 0.0179 $
   Multiplying by coverage factor $k = 2$ (about 95% confidence) gives *$U = plus.minus 0.036$*. Notice that `u_run` (`0.0178`) is nearly 10× larger than `u_fit` and 60× larger than `u_enc` — proving that visual alignment scatter (not the AS5600 encoders!) limits your current accuracy.

= Likely Lecturer / Viva Questions & Short Answers

- *Q: Why did you use two separate I2C buses instead of one bus for both AS5600 encoders?* \
  *A:* Every AS5600 chip has a fixed I2C address (`0x36`) that cannot be changed. Putting the arm encoder on hardware I2C (`A4/A5`) and the prism encoder on open-drain software I2C (`A0/A3`) lets the Arduino read both digitally at `3.3 V` without needing an extra multiplexer chip.

- *Q: Why did you switch the laser ON and OFF every reading?* \
  *A:* Subtracting a 12 ms dark sample from each 85 ms lit sample cancels room light automatically so the photodiodes work without a darkroom box.

- *Q: Why did you exclude Run 1 and the first two points of Run 2?* \
  *A:* Run 1 had an $11.7 degree$ unzeroed arm offset confirmed by its final straight-through check (`23.99° + 11.72° = 35.71°`, matching Run 2). The first two points of Run 2 (`23.4°`, `27.8°`) sit below the prism TIR cutoff $i_c approx 27.5 degree$, where normal transmission cannot occur.

- *Q: Why didn't you use the parallax-corrected $n = 1.540$ as your final value?* \
  *A:* Nominal parallax assumes the beam strikes the exact midpoint of face AB; a few millimetres of lateral prism offset in the printed pocket shifts the correction by $1 degree$–$3 degree$. Raw (`1.495`) had a tighter Snell fit ($R^2 = 0.976$ vs $0.900$), and true crown glass (`1.515`) sits right between the two bounds.

- *Q: What went wrong in Experiment 18 and how do you know it wasn't a software bug?* \
  *A:* The CSV logs raw `lit2` and `dark2` separately. `dark2` sat pinned at `751` counts (`3.67 V`), the exact positive saturation voltage of an `LM358` on `5 V`, while `lit2` sagged to `617` under laser load — a textbook hardware wiring fault on LM358 Pins 5–7, while the encoders logged 3,011 rows cleanly at 9.32 Hz.

- *Q: If you repeat the lab tomorrow, what two fixes give the biggest improvement?* \
  *A:* First, tilt the KY-008 laser barrel by about $1 degree$ so the beam hits the `2.7 mm` A1 photodiode die (enabling automatic peak capture and cutting the `1.5°` manual alignment scatter). Second, reseat LM358 Pins 5–7 so Sensor R sits near zero in the dark and resolves the TIR knee directly.
