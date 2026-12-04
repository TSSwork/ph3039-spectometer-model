/*
 * PH 3039 LEGO Mini-Spectrometer — Step 2 Component Test:
 *   KY-008 Laser (D6) + 2x BPW34 Photodiodes via LM358 DIP-8 (A1 & A2)
 *
 * Wiring:
 *   Laser (same as Step 1):
 *     5V -> KY-008 [S], KY-008 [-] -> NPN Collector (C),
 *     D6 -> 1 kOhm -> NPN Base (B), NPN Emitter (E) -> GND
 *
 *   LM358 DIP-8 (notch/dot facing UP: Pins 1-4 down left, Pins 8-5 down right):
 *     Pin 8 (VCC)  -> +5V rail  (+ 0.1 uF ceramic cap between Pin 8 and Pin 4!)
 *     Pin 4 (GND)  -> GND rail
 *     Pin 3 (IN1+) -> GND rail
 *     Pin 5 (IN2+) -> GND rail
 *
 *     Channel 1 — BPW34 #1 (Arm Slit -> A1):
 *       Pin 1 (OUT1) -> Arduino A1
 *       100 kOhm resistor between Pin 1 (OUT1) and Pin 2 (IN1-)
 *       BPW34 #1 Cathode (side with tiny notch/dot) -> Pin 2 (IN1-)
 *       BPW34 #1 Anode (unmarked side)              -> GND
 *
 *     Channel 2 — BPW34 #2 (Sensor R -> A2):
 *       Pin 7 (OUT2) -> Arduino A2
 *       220 kOhm resistor between Pin 7 (OUT2) and Pin 6 (IN2-)
 *       BPW34 #2 Cathode (side with tiny notch/dot) -> Pin 6 (IN2-)
 *       BPW34 #2 Anode (unmarked side)              -> GND
 *
 *   (Note: If using bare 4-5mm LDRs instead of BPW34, skip LM358 and wire
 *    5V -> LDR -> A1/A2 -> 10 kOhm -> GND, then press '1' for steady-ON mode.)
 *
 * Serial Monitor (115200 baud) commands:
 *   'a' = Ambient-subtraction mode (default: laser 90% ON so easy to aim, 15ms OFF dark sample)
 *   '1' = Steady Laser ON  (raw readings on A1 & A2 — best for LDRs or alignment)
 *   '0' = Steady Laser OFF (check dark / room-light baseline)
 */

const uint8_t LASER_PIN = 6;
const uint8_t PHOTO1_PIN = A1;  // Exp 17: Arm slit photodiode (LM358 Pin 1)
const uint8_t PHOTO2_PIN = A2;  // Exp 18: Sensor R photodiode (LM358 Pin 7)

const uint8_t SAMPLES = 8;      // Average 8 ADC reads to reject noise
const int SAT_THRESH  = 740;    // LM358 max output on 5V rail is ~3.7-3.9V (~760-800 ADC)

enum TestMode { MODE_AMBIENT, MODE_STEADY_ON, MODE_STEADY_OFF };
TestMode mode = MODE_AMBIENT;

int readAvgADC(uint8_t pin) {
  // Throw away 1st sample after mux switch so high-impedance ADC settles cleanly
  analogRead(pin);
  long sum = 0;
  for (uint8_t i = 0; i < SAMPLES; i++) {
    sum += analogRead(pin);
  }
  return (int)(sum / SAMPLES);
}

void printBar(int val, int maxVal) {
  int bars = map(constrain(val, 0, maxVal), 0, maxVal, 0, 10);
  Serial.print('[');
  for (int i = 0; i < 10; i++) Serial.print(i < bars ? '#' : ' ');
  Serial.print(']');
}

void printChannel(const char* name, int lit, int dark, bool showNet) {
  int net = lit - dark;
  float volts = lit * (5.0f / 1023.0f);
  Serial.print(name);
  Serial.print(F(": "));
  if (showNet) {
    if (net < 100) Serial.print(' ');
    if (net < 10 && net >= 0) Serial.print(' ');
    Serial.print(net);
    Serial.print(F(" (L="));
    Serial.print(lit);
    Serial.print(F(" D="));
    Serial.print(dark);
    Serial.print(F(", "));
    Serial.print(volts, 2);
    Serial.print(F("V) "));
    printBar(net, 760);
  } else {
    if (lit < 100) Serial.print(' ');
    if (lit < 10) Serial.print(' ');
    Serial.print(lit);
    Serial.print(F(" ("));
    Serial.print(volts, 2);
    Serial.print(F("V) "));
    printBar(lit, 760);
  }
  if (lit >= SAT_THRESH) Serial.print(F(" [SAT!]"));
}

void setup() {
  pinMode(LASER_PIN, OUTPUT);
  pinMode(LED_BUILTIN, OUTPUT);
  digitalWrite(LASER_PIN, HIGH);
  digitalWrite(LED_BUILTIN, HIGH);

  Serial.begin(115200);
  delay(250);
  Serial.println(F("\n=== PH 3039 Step 2: Laser (D6) + 2x Photodiodes (A1 & A2) ==="));
  Serial.println(F("Commands: [a] Ambient-subtract (default) | [1] Steady ON | [0] Steady OFF"));
  Serial.println(F("Tip: If reading stays 0 under laser, flip the 2 BPW34 leads! [SAT!] = LM358 ceiling (~3.8V)\n"));
}

void loop() {
  while (Serial.available() > 0) {
    char c = Serial.read();
    if (c == 'a' || c == 'A') {
      mode = MODE_AMBIENT;
      Serial.println(F("\n--> Mode: AMBIENT SUBTRACTION (Laser ON 140ms / OFF 15ms)"));
    } else if (c == '1') {
      mode = MODE_STEADY_ON;
      digitalWrite(LASER_PIN, HIGH);
      digitalWrite(LED_BUILTIN, HIGH);
      Serial.println(F("\n--> Mode: STEADY LASER ON (Raw ADC)"));
    } else if (c == '0') {
      mode = MODE_STEADY_OFF;
      digitalWrite(LASER_PIN, LOW);
      digitalWrite(LED_BUILTIN, LOW);
      Serial.println(F("\n--> Mode: STEADY LASER OFF (Dark Baseline)"));
    }
  }

  if (mode == MODE_AMBIENT) {
    // 1. Keep laser ON long enough so the red dot stays clearly visible for aiming!
    digitalWrite(LASER_PIN, HIGH);
    digitalWrite(LED_BUILTIN, HIGH);
    delay(140);
    int lit1 = readAvgADC(PHOTO1_PIN);
    int lit2 = readAvgADC(PHOTO2_PIN);

    // 2. Brief 15 ms dark pulse to measure room ambient light
    digitalWrite(LASER_PIN, LOW);
    delay(15);
    int dark1 = readAvgADC(PHOTO1_PIN);
    int dark2 = readAvgADC(PHOTO2_PIN);

    // Turn laser right back ON while printing
    digitalWrite(LASER_PIN, HIGH);

    printChannel("A1(Arm)", lit1, dark1, true);
    Serial.print(F("  |  "));
    printChannel("A2(SensR)", lit2, dark2, true);
    Serial.println();
  } else {
    delay(150);
    int v1 = readAvgADC(PHOTO1_PIN);
    int v2 = readAvgADC(PHOTO2_PIN);
    printChannel("A1(Arm)", v1, 0, false);
    Serial.print(F("  |  "));
    printChannel("A2(SensR)", v2, 0, false);
    Serial.println();
  }
}
