# Beginner Voiceover Script — PH 3039 LEGO Mini-Spectrometer V2 (126 Seconds)

Speak at a calm, clear pace with roughly one second of pause between numbered sections. Record as `.wav` or `.mp3` (or generate via TTS) and send back anytime to sync directly to the video timeline.

1. **[0:00 – 0:16 · Why We Built This]**
   Ever wonder how strongly glass bends light? That number is called refractive index — it powers camera lenses, fiber optics, and Physics Practicals Seventeen and Eighteen. Traditional lab spectrometers cost over one hundred fifty thousand rupees, and pin-on-paper classroom practicals take an hour with half-a-degree eye error. So we built an open-source, 3D-printed LEGO spectrometer any student can assemble for five thousand rupees and plug straight into a laptop.

2. **[0:16 – 0:30 · What You Need — Modules & Color-Coded Parts]**
   You only need three off-the-shelf electronic modules — two AS5600 magnetic angle sensors with magnets, one KY-008 red laser module, and two BPW34 photodiodes — plus two six-zero-eight bearings, nineteen M3 screws, and one hundred thirty-nine grams of color-coded PLA. Matte black forms the flat frame and mounts, white is the prism gear, blue is the detector arm, and red-orange is the high-precision encoder pinion.

3. **[0:30 – 0:40 · Assembly Step 1 — Blue Arm & Zero-Glue Red Pinion First]**
   Start with the empty black baseplate. First, seat the cobalt blue detector arm onto the center collar, then drop the red-orange pinion down into mesh with its three-to-one gear teeth. Looking underneath, slide a gold M3 nut and Magnet Two into the screw-on hex cap, snap it onto the pinion's drive lugs, and clamp it with one M3-by-twelve bolt — zero glue, and completely removable.

4. **[0:40 – 0:50 · Assembly Step 2 — Bearings, Nut Sleeve & White Prism Table]**
   Now drop two six-zero-eight bearings cleanly into the center collar above the arm. Flip underneath: slide a gold M3 hex nut into the open side slot of the bearing sleeve, press Magnet One into its bottom pocket, and push the sleeve up through both bearings. Flip back to the top, drop on the white prism table, and tighten one M3-by-twenty-five bolt flush below the prism — zero wobble.

5. **[0:50 – 1:00 · Assembly Step 3 — Double-Tape Encoders, Nut Covers & Base Legs]**
   Next, prepare both black encoder covers: stick a small strip of double-sided tape onto each inside floor so the sensors never wobble, then drop both white AS5600 circuit boards down from the open top so their yellow pin headers poke through the bottom slots. Slide gold M3 nuts into the cover side slots, bolt both covers underneath the spinning magnets for an exact one-point-seven-five millimeter air gap, and lastly nut and bolt all four corner base legs.

6. **[1:00 – 1:08 · Assembly Step 4 — Optical Modules & Glass Prism]**
   Flip back to the top. Bolt down the laser block, slide the KY-008 laser board right into the open rear bay, and slip the white pinhole card into the front slot. Bolt on the arm slit head and drop BPW34 number one straight in from above. Attach the Sensor R box with its white paper diffuser and BPW34 number two, then set the forty-millimeter glass prism into the white pocket — every optical component sits dead-flat at thirty-four millimeters.

7. **[1:08 – 1:20 · Wiring & Pinhole Zero Calibration]**
   Power both AS5600 sensors from the Arduino's three-point-three volt pin, connect the two photodiodes through the LM358 amplifier, and plug in one USB cable. Rotate the prism until the red laser spot reflects straight back onto the pinhole card — locking normal incidence at zero degrees.

8. **[1:20 – 1:36 · Desktop Studio App]**
   Launch the Python PySide6 Studio app and click Connect. Once every sensor badge turns green, click Set Prism Zero and Set Arm Zero, and watch the live prism dial and Snell graph update in real time.

9. **[1:36 – 1:56 · Running Experiments 17 & 18]**
   For Experiment Seventeen, turn the white prism table across thirty to sixty degrees and track the exit beam with the blue arm. Our real lab run fitted Snell's law to R-squared zero point nine seven six, giving minimum deviation thirty-six point seven three degrees and refractive index one point four nine five. For Experiment Eighteen, sweep down past twenty-seven point nine degrees: the exit beam vanishes and flips onto Sensor R in total internal reflection, cross-checking crown glass within zero point eight percent.

10. **[1:56 – 2:06 · Recap]**
    Print one hundred thirty-nine grams. Bolt with zero glue. Zero on the pinhole. Measure refractive index like a modern physics lab.
