# Voiceover Script & Delivery Guide — PH 3039 LEGO Mini-Spectrometer V2 (126 Seconds)

---

## Global Voice Agent Settings (Paste into Style / Voice Prompt Box)

- **Persona:** Friendly, sharp university physics mentor explaining a cool build to a curious high-school or first-year student — **Vox / Veritasium / Teenage Engineering** documentary tone.
- **Emotion & Tone:** Curious and inviting at the start, calm and hands-on during the assembly steps, subtly amazed when the real lab data clicks into place, and crisp/confident on the final 4-beat outro.
- **Avoid:** Loud "YouTube hype", cheesy movie-trailer booming, or robotic textbook lecturing.
- **Pacing:** ~145–155 words per minute (natural conversational breath, crisp pauses on em-dashes `—` and ~1.0 second pause between numbered chapters).
- **Recommended AI Voices:**
  - *ElevenLabs:* `Brian`, `Adam` (warm/measured), `Rachel`, or `Chris` (Stability `0.50`, Similarity `0.75`, Style `0.25`)
  - *OpenAI / Gemini / xAI TTS:* Neutral warm narrator, medium speed (`1.0x`)

---

## Part A — Director's Annotated Script (With Timestamps, Emotion & Emphasis)

> Use this version if you are recording yourself OR using an expressive voice agent that understands `[delivery tags]` (e.g., ElevenLabs v3, Gemini TTS, OpenAI Instructions). Words in **bold** get gentle vocal lift; `...` = half-second beat.

### 1. [0:00 – 0:16] Introduction — Why We Built This
*[Tone: Curious, warm, lean-in — speaking directly to a student]*

Ever wonder how strongly glass **bends** light? ... That single number is called the **refractive index** — the same physics behind camera lenses, fiber-optic internet, and Physics Practicals Seventeen and Eighteen.

*[Tone: Slight dry contrast — relatable classroom frustration]*

Real lab spectrometers cost over one hundred fifty thousand rupees... and classic pin-on-paper school practicals take an hour, with half-a-degree of eye error.

*[Tone: Bright, proud, practical solution]*

So we built an open-source, 3D-printed LEGO spectrometer — something any student can print, bolt together for **five thousand rupees**, and plug straight into a laptop.

---

### 2. [0:16 – 0:30] Parts & Real Electronic Modules
*[Tone: Clear, organized, reassuring — "this is totally doable"]*

You only need **three** off-the-shelf electronic modules: two A-S-five-six-zero-zero magnetic angle sensors with magnets... one K-Y-zero-zero-eight red laser... and two B-P-W-three-four photodiodes. Add two six-zero-eight bearings, nineteen M-three screws, and one hundred thirty-nine grams of color-coded P-L-A.

*[Tone: Crisp, rhythmic list matching the on-screen color swatches]*

Matte black builds the flat frame and mounts... white is the prism gear... cobalt blue is the detector arm... and red-orange is the precision encoder pinion.

---

### 3. [0:30 – 0:40] Assembly Step 1 — Blue Arm & Zero-Glue Red Pinion
*[Tone: Calm, confident hands-on builder — unhurried, clear spatial directions]*

Start with the empty black baseplate. First, drop the cobalt blue detector arm onto the center collar... then mesh the red-orange pinion right into its three-to-one gear teeth.

*[Tone: Attentive, guiding the viewer's eyes underneath]*

Now look underneath. Slide a gold M-three nut and Magnet Two into the screw-on hex cap, lock it onto the pinion's drive lugs, and clamp it with one M-three-by-twelve bolt — **zero glue**, and completely removable.

---

### 4. [0:40 – 0:50] Assembly Step 2 — Bearings, Nut Sleeve & White Prism Table
*[Tone: Steady, tactile, emphasizing precision]*

Next, drop two six-zero-eight bearings cleanly into the center collar above the arm. Flip underneath: slide a gold M-three hex nut into the bearing sleeve's side slot, press Magnet One into the bottom pocket, and push the sleeve straight up through both bearings.

*[Tone: Satisfying lock-in]*

Flip back to the top, seat the white prism table, and tighten one M-three-by-twenty-five bolt flush below the prism — **zero wobble**.

---

### 5. [0:50 – 1:00] Assembly Step 3 — Double-Tape Encoders, Covers & Base Legs
*[Tone: Helpful lab-tip tone — pointing out a real builder trick]*

Now prepare both black encoder covers. First, stick a small strip of double-sided tape onto each inside floor so the sensors never wobble... then drop both white A-S-five-six-zero-zero boards **down** from the open top, letting their yellow pins poke cleanly through the bottom slots.

*[Tone: Clean wrap-up of the underside]*

Slide gold M-three nuts into the cover slots, bolt both covers up underneath the spinning magnets for an exact one-point-seven-five millimeter air gap... and lastly, nut and bolt all four corner base legs.

---

### 6. [1:00 – 1:08] Assembly Step 4 — Optical Modules & Glass Prism
*[Tone: Crisp, brisk, everything snapping into place]*

Flip back to the top. Bolt down the laser block, slide the K-Y-zero-zero-eight laser board straight into the open rear bay, and slip the white pinhole card in front. Bolt on the arm slit head and drop photodiode one in from above. Attach the Sensor R box with its white paper diffuser and photodiode two... then set the forty-millimeter glass prism into the white pocket. Every optical part sits dead-flat at thirty-four millimeters.

---

### 7. [1:08 – 1:20] Wiring & Pinhole Zero Calibration
*[Tone: Careful on the 3.3V safety tip, then clear and focused]*

Power both magnetic sensors from the Arduino's **three-point-three volt** pin, wire the two photodiodes through the L-M-three-five-eight amplifier, and plug in a single U-S-B cable.

*[Tone: Gentle focus — "watch the red dot"]*

Now turn the prism until the red laser spot bounces straight back onto the pinhole card. That locks normal incidence at **zero degrees**.

---

### 8. [1:20 – 1:36] Desktop Studio App
*[Tone: Smooth, modern, effortless]*

Launch the Python PySide-six Studio app and click Connect. Watch every sensor badge turn green... click Set Prism Zero and Set Arm Zero... and see the live prism dial and Snell graph respond the instant you move the rig.

---

### 9. [1:36 – 1:56] Real Lab Evidence — Experiments 17 & 18
*[Tone: Genuinely impressed, grounded in real measured proof]*

For Experiment Seventeen, turn the white prism table across thirty to sixty degrees and track the exit beam with the blue arm. Our real lab run fitted Snell's law to an R-squared of zero point nine seven six — locking minimum deviation at thirty-six point seven three degrees, and refractive index at **one point four nine five**.

*[Tone: Dramatic optical reveal, crisp]*

For Experiment Eighteen, sweep down past twenty-seven point nine degrees. Suddenly, the exit beam vanishes... and flips straight onto Sensor R in **total internal reflection** — cross-checking the same crown glass within zero point eight percent.

---

### 10. [1:56 – 2:06] Conclusion — 4-Beat Recap
*[Tone: Confident, clean, memorable — distinct short pause after each verb]*

Print one hundred thirty-nine grams. ...
Bolt with zero glue. ...
Zero on the pinhole. ...
And measure refractive index like a modern physics lab.

---

## Part B — Clean Copy-Paste Text (For Standard TTS Sites Without Tag Support)

> Copy everything inside the box below and paste directly into any voice generator that reads brackets literally. Numbers, acronyms, and pauses are already formatted for natural pronunciation.

```text
Ever wonder how strongly glass bends light? That single number is called the refractive index — the same physics behind camera lenses, fiber-optic internet, and Physics Practicals Seventeen and Eighteen. Real lab spectrometers cost over one hundred fifty thousand rupees, and classic pin-on-paper school practicals take an hour, with half-a-degree of eye error. So we built an open-source, 3D-printed LEGO spectrometer — something any student can print, bolt together for five thousand rupees, and plug straight into a laptop.

You only need three off-the-shelf electronic modules: two A-S-five-six-zero-zero magnetic angle sensors with magnets, one K-Y-zero-zero-eight red laser, and two B-P-W-three-four photodiodes. Add two six-zero-eight bearings, nineteen M-three screws, and one hundred thirty-nine grams of color-coded P-L-A. Matte black builds the flat frame and mounts, white is the prism gear, cobalt blue is the detector arm, and red-orange is the precision encoder pinion.

Start with the empty black baseplate. First, drop the cobalt blue detector arm onto the center collar, then mesh the red-orange pinion right into its three-to-one gear teeth. Now look underneath. Slide a gold M-three nut and Magnet Two into the screw-on hex cap, lock it onto the pinion's drive lugs, and clamp it with one M-three-by-twelve bolt — zero glue, and completely removable.

Next, drop two six-zero-eight bearings cleanly into the center collar above the arm. Flip underneath: slide a gold M-three hex nut into the bearing sleeve's side slot, press Magnet One into the bottom pocket, and push the sleeve straight up through both bearings. Flip back to the top, seat the white prism table, and tighten one M-three-by-twenty-five bolt flush below the prism — zero wobble.

Now prepare both black encoder covers. First, stick a small strip of double-sided tape onto each inside floor so the sensors never wobble, then drop both white A-S-five-six-zero-zero boards down from the open top, letting their yellow pins poke cleanly through the bottom slots. Slide gold M-three nuts into the cover slots, bolt both covers up underneath the spinning magnets for an exact one-point-seven-five millimeter air gap, and lastly, nut and bolt all four corner base legs.

Flip back to the top. Bolt down the laser block, slide the K-Y-zero-zero-eight laser board straight into the open rear bay, and slip the white pinhole card in front. Bolt on the arm slit head and drop photodiode one in from above. Attach the Sensor R box with its white paper diffuser and photodiode two, then set the forty-millimeter glass prism into the white pocket. Every optical part sits dead-flat at thirty-four millimeters.

Power both magnetic sensors from the Arduino's three-point-three volt pin, wire the two photodiodes through the L-M-three-five-eight amplifier, and plug in a single U-S-B cable. Now turn the prism until the red laser spot bounces straight back onto the pinhole card. That locks normal incidence at zero degrees.

Launch the Python PySide-six Studio app and click Connect. Watch every sensor badge turn green, click Set Prism Zero and Set Arm Zero, and see the live prism dial and Snell graph respond the instant you move the rig.

For Experiment Seventeen, turn the white prism table across thirty to sixty degrees and track the exit beam with the blue arm. Our real lab run fitted Snell's law to an R-squared of zero point nine seven six — locking minimum deviation at thirty-six point seven three degrees, and refractive index at one point four nine five. For Experiment Eighteen, sweep down past twenty-seven point nine degrees. Suddenly, the exit beam vanishes, and flips straight onto Sensor R in total internal reflection — cross-checking the same crown glass within zero point eight percent.

Print one hundred thirty-nine grams. Bolt with zero glue. Zero on the pinhole. And measure refractive index like a modern physics lab.
```
