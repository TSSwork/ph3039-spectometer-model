# Beginner Voiceover Script — PH 3039 LEGO Mini-Spectrometer V2 (108 Seconds)

Speak at a calm, clear pace with roughly one second of pause between chapters. Record as `.wav` or `.mp3` (or generate via TTS) and send back anytime to sync directly to the video timeline.

1. **[0:00 – 0:12 · Hook & Solution]**
   Classic pin-and-protractor prism practicals take nearly an hour and top out at half a degree. This is a five-thousand-rupee, 3D-printed digital spectrometer that logs full Snell and critical-angle curves directly to your laptop.

2. **[0:12 – 0:25 · Color-Coded Kit]**
   Everything snaps together from thirteen printable parts — one hundred thirty-nine grams of PLA, zero supports, and zero glue. Matte black holds the optics flat at thirty-four millimeters; the white gear carries the glass prism; the blue arm tracks the exit ray; and the red-orange pinion triples the angular resolution.

3. **[0:25 – 0:49 · Zero-Glue 3D Assembly]**
   Start at the center: drop two six-zero-eight bearings into the collar, slide the bearing sleeve up from underneath with an M3 hex nut in its side slot, and clamp the white prism table down with one M3-by-twenty-five bolt — zero wobble. Next, seat the blue arm on the collar and lock the red-orange pinion underneath with its screw-on hex cap and one M3-by-twelve bolt. Finish by bolting the laser bay, slit head, Sensor R diffuser box, and both identical magnetic encoder cradles underneath.

4. **[0:49 – 1:01 · Wiring & Pinhole Zero]**
   Power both AS5600 encoders from the Arduino's three-point-three volt pin, wire the two BPW34 photodiodes through the LM358 amplifier, and plug in a single USB cable. Now rotate the prism until the red laser spot reflects straight back onto the pinhole card — that locks normal incidence at zero degrees.

5. **[1:01 – 1:17 · Desktop Studio App]**
   Launch the Python PySide6 Studio app and click Connect. Check that all sensors turn green, click Set Prism Zero and Set Arm Zero, and watch the live prism dial and Snell graph respond in real time.

6. **[1:17 – 1:37 · Running Experiments 17 & 18]**
   For Experiment Seventeen, rotate the prism across thirty to sixty degrees and track the refracted beam with the blue arm. Our real lab run fitted Snell's law to an R-squared of zero point nine seven six, locking minimum deviation at thirty-six point seven three degrees and refractive index at one point four nine five. For Experiment Eighteen, sweep down past twenty-seven point nine degrees: the exit beam vanishes and flips straight onto Sensor R in total internal reflection, cross-checking the same crown glass within zero point eight percent.

7. **[1:37 – 1:48 · Recap]**
   Print one hundred thirty-nine grams. Bolt with zero glue. Zero on the pinhole. Measure refractive index like a modern physics lab.
