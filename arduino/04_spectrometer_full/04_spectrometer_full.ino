/*
 * PH 3039 LEGO Mini-Spectrometer — Complete Manual (USB-Only) Firmware
 * Experiments 17 (Minimum Deviation D) & 18 (Critical Angle c)
 *
 * FINAL FROZEN PIN MAP (Arduino Uno R3 — 100% USB Powered, Dual Digital I2C!):
 *
 *   Power Rails:
 *     Arduino 3.3V ---> AS5600 #1 VCC + AS5600 #2 VCC   (NEVER 5V!)
 *     Arduino 5V   ---> Breadboard +5V rail (LM358 Pin 8, KY-008 [S])
 *     Arduino GND  ---> Breadboard GND rail (ALL grounds tied together!)
 *
 *   AS5600 Prism Table Encoder (Software I2C, 1:1):
 *     VCC -> Arduino 3.3V | GND -> GND | DIR -> GND
 *     SDA -> Arduino A0   | SCL -> Arduino A3  (OUT & GPO open)
 *
 *   AS5600 Manual Arm Pinion Encoder (Hardware I2C, 3:1 gear):
 *     VCC -> Arduino 3.3V | GND -> GND | DIR -> GND
 *     SDA -> Arduino A4   | SCL -> Arduino A5  (OUT & GPO open)
 *
 *   LM358 DIP-8 + 2x BPW34 Photodiodes:
 *     Pin 8 -> +5V (+ 0.1uF cap to Pin 4) | Pins 3, 4, 5 -> GND
 *     Pin 1 -> Arduino A1 | 100 kOhm (Pin 1 <-> Pin 2) | BPW34 #1 (Pin 2 <-> GND)
 *     Pin 7 -> Arduino A2 | 220 kOhm (Pin 7 <-> Pin 6) | BPW34 #2 (Pin 6 <-> GND)
 *
 *   KY-008 Laser Switch (NPN BC547 or 2N2222):
 *     +5V -> KY-008 [S] | KY-008 [-] -> NPN Collector (C)
 *     Arduino D6 -> 1 kOhm -> NPN Base (B) | NPN Emitter (E) -> GND
 *
 *   5V Buzzer:
 *     Buzzer (+) -> Arduino D7 | Buzzer (-) -> GND
 *
 * Serial Monitor / PC App (115200 baud) Commands:
 *   'z' = Zero both Prism (i=0) and Arm (phi=0) angles + beep
 *   'h' = Human-readable live table (default)
 *   'c' = Machine CSV stream (DATA,ms,i_deg,arm_deg,net1,net2,lit1,dark1,lit2,dark2,m1,m2)
 *   'a' = Ambient-subtraction laser mode (default) | '1' = Steady ON | '0' = Laser OFF
 *   'r' = Flip Prism angle sign (+/-) | 'f' = Flip Arm angle sign (+/-)
 *   'b' = Beep buzzer test
 */

#include <Wire.h>

// --- Pin Definitions ---
const uint8_t SW_SDA_PIN  = A0;   // AS5600 #2 (Arm Pinion) Software I2C SDA
const uint8_t PHOTO1_PIN  = A1;   // Exp 17 Arm Slit BPW34 #1 (LM358 Pin 1)
const uint8_t PHOTO2_PIN  = A2;   // Exp 18 Sensor R BPW34 #2 (LM358 Pin 7)
const uint8_t SW_SCL_PIN  = A3;   // AS5600 #2 (Arm Pinion) Software I2C SCL
// Hardware I2C on A4 (SDA) & A5 (SCL) -> AS5600 #1 (Prism Table)
const uint8_t LASER_PIN   = 6;    // KY-008 via 1k + NPN transistor
const uint8_t BUZZER_PIN  = 7;    // 5V Buzzer

const uint8_t AS5600_ADDR = 0x36;
const float   ARM_GEAR_RATIO = 3.0f; // 36T arm sector / 12T pinion

// ============================================================================
// 1. OPEN-DRAIN SOFTWARE I2C FOR AS5600 #2 (A0=SDA, A3=SCL — true 3.3V safe!)
//    Never drives HIGH at 5V: switches between INPUT (3.3V pull-up) and LOW!
// ============================================================================
inline void swDelay() { delayMicroseconds(10); } // ~40 kHz rock-solid bus
inline void sdaLow()  { pinMode(SW_SDA_PIN, OUTPUT); digitalWrite(SW_SDA_PIN, LOW); }
inline void sdaHigh() { pinMode(SW_SDA_PIN, INPUT); } // Pulled to 3.3V by AS5600 R2/R3
inline void sclLow()  { pinMode(SW_SCL_PIN, OUTPUT); digitalWrite(SW_SCL_PIN, LOW); }
inline void sclHigh() { pinMode(SW_SCL_PIN, INPUT); }

void swI2CInit() {
  sdaHigh();
  sclHigh();
  swDelay();
}

void swStart() {
  sdaHigh(); sclHigh(); swDelay();
  sdaLow();  swDelay();
  sclLow();  swDelay();
}

void swStop() {
  sdaLow();  swDelay();
  sclHigh(); swDelay();
  sdaHigh(); swDelay();
}

bool swWriteByte(uint8_t b) {
  for (uint8_t mask = 0x80; mask; mask >>= 1) {
    if (b & mask) sdaHigh(); else sdaLow();
    swDelay();
    sclHigh(); swDelay();
    sclLow();  swDelay();
  }
  sdaHigh(); swDelay();
  sclHigh(); swDelay();
  bool ack = (digitalRead(SW_SDA_PIN) == LOW);
  sclLow();  swDelay();
  return ack;
}

uint8_t swReadByte(bool sendAck) {
  uint8_t val = 0;
  sdaHigh();
  for (uint8_t i = 0; i < 8; i++) {
    val <<= 1;
    sclHigh(); swDelay();
    if (digitalRead(SW_SDA_PIN) == HIGH) val |= 1;
    sclLow();  swDelay();
  }
  if (sendAck) sdaLow(); else sdaHigh();
  swDelay();
  sclHigh(); swDelay();
  sclLow();  swDelay();
  sdaHigh();
  return val;
}

bool swReadAS5600(uint8_t &status, uint16_t &rawAngle) {
  swStart();
  if (!swWriteByte((AS5600_ADDR << 1) | 0)) { swStop(); return false; }
  if (!swWriteByte(0x0B))                   { swStop(); return false; }
  swStop();

  swStart();
  if (!swWriteByte((AS5600_ADDR << 1) | 1)) { swStop(); return false; }
  status = swReadByte(true);
  uint8_t hi = swReadByte(true);
  uint8_t lo = swReadByte(false);
  swStop();
  rawAngle = (((uint16_t)hi << 8) | lo) & 0x0FFF;
  return true;
}

// ============================================================================
// 2. HARDWARE I2C FOR AS5600 #1 (A4=SDA, A5=SCL)
// ============================================================================
bool hwReadAS5600(uint8_t &status, uint16_t &rawAngle) {
  Wire.beginTransmission(AS5600_ADDR);
  Wire.write(0x0B);
  if (Wire.endTransmission(true) != 0) return false;
  if (Wire.requestFrom(AS5600_ADDR, (uint8_t)3) != 3) return false;
  status = Wire.read();
  uint8_t hi = Wire.read();
  uint8_t lo = Wire.read();
  rawAngle = (((uint16_t)hi << 8) | lo) & 0x0FFF;
  return true;
}

// ============================================================================
// 3. CONTINUOUS MULTI-TURN ANGLE UNWRAPPER (ZERO 0/360 WRAP JUMPS!)
// ============================================================================
struct UnwrappedEncoder {
  bool initialized = false;
  float lastRawDeg = 0.0f;
  float totalDeg   = 0.0f;
  float zeroDeg    = 0.0f;
  float sign       = 1.0f;

  void update(uint16_t raw12) {
    float cur = raw12 * (360.0f / 4096.0f);
    if (!initialized) {
      lastRawDeg = cur;
      totalDeg = 0.0f;
      zeroDeg = 0.0f;
      initialized = true;
      return;
    }
    float d = cur - lastRawDeg;
    if (d >  180.0f) d -= 360.0f;
    if (d < -180.0f) d += 360.0f;
    totalDeg += d;
    lastRawDeg = cur;
  }

  void zero() { zeroDeg = totalDeg; }
  float deg() const { return sign * (totalDeg - zeroDeg); }
};

UnwrappedEncoder encPrism;
UnwrappedEncoder encArmPinion;

// ============================================================================
// 4. HELPERS & RUNTIME STATE
// ============================================================================
enum LaserMode { LASER_AMBIENT, LASER_ON, LASER_OFF };
LaserMode laserMode = LASER_AMBIENT;
bool csvMode = false;

void beep(uint16_t freqHz, uint16_t ms) {
  tone(BUZZER_PIN, freqHz, ms);
  delay(ms + 20);
  noTone(BUZZER_PIN);
}

int readAvgADC(uint8_t pin) {
  analogRead(pin);
  long sum = 0;
  for (uint8_t i = 0; i < 8; i++) sum += analogRead(pin);
  return (int)(sum / 8);
}

const char* magTag(bool ok, uint8_t st) {
  if (!ok) return "ERR";
  if (!(st & 0x20)) return "NONE";
  if (st & 0x08)    return "HIGH";
  if (st & 0x10)    return "LOW";
  return "OK";
}

uint8_t magCode(bool ok, uint8_t st) {
  if (!ok) return 0;          // I2C error
  if (!(st & 0x20)) return 1; // No magnet
  if (st & 0x08)    return 3; // Too strong
  if (st & 0x10)    return 2; // Too weak
  return 4;                   // OK!
}

void setup() {
  pinMode(LASER_PIN, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(LED_BUILTIN, OUTPUT);
  digitalWrite(LASER_PIN, HIGH);
  digitalWrite(LED_BUILTIN, HIGH);
  digitalWrite(BUZZER_PIN, LOW);

  Serial.begin(115200);
  delay(250);

  Wire.begin();
  Wire.setClock(50000);
  Wire.setWireTimeout(25000, true);
  swI2CInit();

  Serial.println(F("\n================================================================"));
  Serial.println(F("  PH 3039 LEGO Mini-Spectrometer — Full Manual USB-Only Firmware"));
  Serial.println(F("  Commands: [z] Zero | [h] Human | [c] CSV | [a/1/0] Laser"));
  Serial.println(F("            [r] Flip Prism sign | [f] Flip Arm sign | [b] Beep"));
  Serial.println(F("================================================================"));

  uint8_t st1 = 0, st2 = 0;
  uint16_t r1 = 0, r2 = 0;
  bool ok1 = swReadAS5600(st1, r1); // Prism Table on A0/A3
  bool ok2 = hwReadAS5600(st2, r2); // Arm Pinion on A4/A5
  if (ok1) encPrism.update(r1);
  if (ok2) encArmPinion.update(r2);

  Serial.print(F("  AS5600 Prism (A0/A3): "));
  Serial.println(ok1 ? F("ONLINE [OK]") : F("NOT FOUND! Check 3.3V/GND/A0/A3"));
  Serial.print(F("  AS5600 Arm   (A4/A5): "));
  Serial.println(ok2 ? F("ONLINE [OK]") : F("NOT FOUND! Check 3.3V/GND/A4/A5"));
  Serial.println();

  beep(1800, 65);
  beep(2400, 85);
}

void loop() {
  // Handle commands
  while (Serial.available() > 0) {
    char c = Serial.read();
    if (c == 'z' || c == 'Z') {
      encPrism.zero();
      encArmPinion.zero();
      if (!csvMode) Serial.println(F("--> ZEROED Prism (i=0.00) & Arm (phi=0.00)!"));
      else          Serial.println(F("ACK,ZERO"));
      beep(2400, 70);
    } else if (c == 'c' || c == 'C') {
      csvMode = true;
      Serial.println(F("HEADER,ms,prism_deg,arm_deg,net1,net2,lit1,dark1,lit2,dark2,mag1,mag2"));
    } else if (c == 'h' || c == 'H') {
      csvMode = false;
      Serial.println(F("--> Human-readable display mode"));
    } else if (c == 'a' || c == 'A') {
      laserMode = LASER_AMBIENT;
      if (!csvMode) Serial.println(F("--> Laser: AMBIENT SUBTRACTION"));
    } else if (c == '1') {
      laserMode = LASER_ON;
      digitalWrite(LASER_PIN, HIGH);
      digitalWrite(LED_BUILTIN, HIGH);
      if (!csvMode) Serial.println(F("--> Laser: STEADY ON"));
    } else if (c == '0') {
      laserMode = LASER_OFF;
      digitalWrite(LASER_PIN, LOW);
      digitalWrite(LED_BUILTIN, LOW);
      if (!csvMode) Serial.println(F("--> Laser: OFF"));
    } else if (c == 'r' || c == 'R') {
      encPrism.sign = -encPrism.sign;
      if (!csvMode) Serial.println(F("--> Flipped Prism angle sign"));
    } else if (c == 'f' || c == 'F') {
      encArmPinion.sign = -encArmPinion.sign;
      if (!csvMode) Serial.println(F("--> Flipped Arm angle sign"));
    } else if (c == 'b' || c == 'B') {
      beep(2000, 100);
    }
  }

  // 1. Read photodiodes (with optional 12 ms dark ambient subtraction)
  int lit1 = 0, dark1 = 0, lit2 = 0, dark2 = 0;
  if (laserMode == LASER_AMBIENT) {
    digitalWrite(LASER_PIN, HIGH);
    digitalWrite(LED_BUILTIN, HIGH);
    delay(85);
    lit1 = readAvgADC(PHOTO1_PIN);
    lit2 = readAvgADC(PHOTO2_PIN);

    digitalWrite(LASER_PIN, LOW);
    delay(12);
    dark1 = readAvgADC(PHOTO1_PIN);
    dark2 = readAvgADC(PHOTO2_PIN);

    digitalWrite(LASER_PIN, HIGH);
  } else {
    delay(95);
    lit1 = readAvgADC(PHOTO1_PIN);
    lit2 = readAvgADC(PHOTO2_PIN);
  }
  int net1 = lit1 - dark1;
  int net2 = lit2 - dark2;

  // 2. Read BOTH AS5600 encoders digitally over I2C (Prism=A0/A3, Arm=A4/A5)!
  uint8_t st1 = 0, st2 = 0;
  uint16_t raw1 = 0, raw2 = 0;
  bool ok1 = swReadAS5600(st1, raw1);
  bool ok2 = hwReadAS5600(st2, raw2);
  if (ok1) encPrism.update(raw1);
  if (ok2) encArmPinion.update(raw2);

  float prismDeg = encPrism.deg();
  float armDeg   = encArmPinion.deg() / ARM_GEAR_RATIO;

  // 3. Emit either clean CSV (for PC app) or human-readable dashboard
  if (csvMode) {
    Serial.print(F("DATA,"));
    Serial.print(millis()); Serial.print(',');
    Serial.print(prismDeg, 2); Serial.print(',');
    Serial.print(armDeg, 2);   Serial.print(',');
    Serial.print(net1);  Serial.print(',');
    Serial.print(net2);  Serial.print(',');
    Serial.print(lit1);  Serial.print(',');
    Serial.print(dark1); Serial.print(',');
    Serial.print(lit2);  Serial.print(',');
    Serial.print(dark2); Serial.print(',');
    Serial.print(magCode(ok1, st1)); Serial.print(',');
    Serial.println(magCode(ok2, st2));
  } else {
    Serial.print(F("i="));
    Serial.print(prismDeg, 2);
    Serial.print(F(" deg ["));
    Serial.print(magTag(ok1, st1));
    Serial.print(F("]  |  arm="));
    Serial.print(armDeg, 2);
    Serial.print(F(" deg ["));
    Serial.print(magTag(ok2, st2));
    Serial.print(F("]  |  Arm(A1)="));
    Serial.print(net1);
    Serial.print(F("  SensR(A2)="));
    Serial.println(net2);
  }
}
