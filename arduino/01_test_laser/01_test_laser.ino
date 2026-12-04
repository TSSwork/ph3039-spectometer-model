/*
 * PH 3039 LEGO Mini-Spectrometer — Step 1 Component Test: KY-008 Laser Switch
 *
 * Wiring (via BC547 or 2N2222 NPN transistor — protects Arduino D6!):
 *   - Arduino 5V   ---> KY-008 [ S ] pin (+5V; middle pin is unused on most KY-008)
 *   - KY-008 [ - ] ---> Transistor Collector (C)
 *   - Arduino D6   ---> 1 kOhm resistor ---> Transistor Base (B)
 *   - Transistor Emitter (E) ---> Arduino GND
 *
 *   Transistor pinout (flat face toward you, legs pointing DOWN):
 *     BC547  : Left = C, Middle = B, Right = E
 *     2N2222A: Left = E, Middle = B, Right = C
 *
 * Serial Monitor (115200 baud) commands:
 *   '1' = Laser steady ON  (use this to twist brass lens and focus a crisp dot)
 *   '0' = Laser OFF
 *   'b' = Slow blink (1 s ON / 1 s OFF — default on startup)
 *   'f' = Fast 25 Hz modulation test (20 ms ON / 20 ms OFF)
 */

const uint8_t LASER_PIN = 6;

enum Mode { MODE_BLINK, MODE_ON, MODE_OFF, MODE_FAST };
Mode currentMode = MODE_BLINK;

bool laserState = false;
unsigned long lastToggleMs = 0;

void setLaser(bool on) {
  laserState = on;
  digitalWrite(LASER_PIN, on ? HIGH : LOW);
  digitalWrite(LED_BUILTIN, on ? HIGH : LOW); // Mirrors laser state on Uno onboard LED!
}

void printHelp() {
  Serial.println(F("\n=== PH 3039 Step 1: KY-008 Laser Test (D6) ==="));
  Serial.println(F("Commands: [1] Steady ON | [0] OFF | [b] Blink 1s | [f] Fast 20ms"));
}

void setup() {
  pinMode(LASER_PIN, OUTPUT);
  pinMode(LED_BUILTIN, OUTPUT);
  setLaser(false);

  Serial.begin(115200);
  delay(200);
  printHelp();
  Serial.println(F("Starting in BLINK mode (1s ON / 1s OFF)..."));
}

void loop() {
  // Handle single-character Serial commands
  while (Serial.available() > 0) {
    char c = Serial.read();
    if (c == '1') {
      currentMode = MODE_ON;
      setLaser(true);
      Serial.println(F("Laser -> STEADY ON"));
    } else if (c == '0') {
      currentMode = MODE_OFF;
      setLaser(false);
      Serial.println(F("Laser -> OFF"));
    } else if (c == 'b' || c == 'B') {
      currentMode = MODE_BLINK;
      lastToggleMs = millis();
      Serial.println(F("Laser -> BLINK (1000 ms)"));
    } else if (c == 'f' || c == 'F') {
      currentMode = MODE_FAST;
      lastToggleMs = millis();
      Serial.println(F("Laser -> FAST BLINK (20 ms, ambient-subtraction test)"));
    }
  }

  unsigned long now = millis();
  if (currentMode == MODE_BLINK && (now - lastToggleMs >= 1000)) {
    lastToggleMs = now;
    setLaser(!laserState);
    Serial.println(laserState ? F("Laser: ON") : F("Laser: OFF"));
  } else if (currentMode == MODE_FAST && (now - lastToggleMs >= 20)) {
    lastToggleMs = now;
    setLaser(!laserState);
  }
}
