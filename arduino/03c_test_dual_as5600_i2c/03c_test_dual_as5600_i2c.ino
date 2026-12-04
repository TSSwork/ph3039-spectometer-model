/*
 * PH 3039 — Dual Digital I2C AS5600 Encoder Test (Encoders ONLY!)
 *
 * Wiring:
 *   AS5600 #1 (Prism Table — Hardware I2C):
 *     VCC -> Arduino 3.3V   (NEVER 5V!)
 *     GND -> GND
 *     DIR -> GND
 *     SDA -> Arduino A4
 *     SCL -> Arduino A5
 *
 *   AS5600 #2 (Arm Pinion 3:1 — Software I2C):
 *     VCC -> Arduino 3.3V   (NEVER 5V!)
 *     GND -> GND
 *     DIR -> GND
 *     SDA -> Arduino A0
 *     SCL -> Arduino A3
 *
 * Serial Monitor (115200 baud) commands:
 *   'z' = Zero both relative angles at current positions
 */

#include <Wire.h>

const uint8_t AS5600_ADDR = 0x36;
const uint8_t SW_SDA_PIN  = A0;
const uint8_t SW_SCL_PIN  = A3;

// --- Open-Drain Software I2C for AS5600 #2 (A0=SDA, A3=SCL — 3.3V safe!) ---
inline void swDelay() { delayMicroseconds(10); }
inline void sdaLow()  { pinMode(SW_SDA_PIN, OUTPUT); digitalWrite(SW_SDA_PIN, LOW); }
inline void sdaHigh() { pinMode(SW_SDA_PIN, INPUT); }
inline void sclLow()  { pinMode(SW_SCL_PIN, OUTPUT); digitalWrite(SW_SCL_PIN, LOW); }
inline void sclHigh() { pinMode(SW_SCL_PIN, INPUT); }

void swStart() { sdaHigh(); sclHigh(); swDelay(); sdaLow(); swDelay(); sclLow(); swDelay(); }
void swStop()  { sdaLow();  swDelay(); sclHigh(); swDelay(); sdaHigh(); swDelay(); }

bool swWriteByte(uint8_t b) {
  for (uint8_t m = 0x80; m; m >>= 1) {
    if (b & m) sdaHigh(); else sdaLow();
    swDelay(); sclHigh(); swDelay(); sclLow(); swDelay();
  }
  sdaHigh(); swDelay(); sclHigh(); swDelay();
  bool ack = (digitalRead(SW_SDA_PIN) == LOW);
  sclLow(); swDelay();
  return ack;
}

uint8_t swReadByte(bool ack) {
  uint8_t v = 0;
  sdaHigh();
  for (uint8_t i = 0; i < 8; i++) {
    v <<= 1;
    sclHigh(); swDelay();
    if (digitalRead(SW_SDA_PIN) == HIGH) v |= 1;
    sclLow(); swDelay();
  }
  if (ack) sdaLow(); else sdaHigh();
  swDelay(); sclHigh(); swDelay(); sclLow(); swDelay();
  sdaHigh();
  return v;
}

bool swReadRegs(uint8_t startReg, uint8_t *buf, uint8_t len) {
  swStart();
  if (!swWriteByte((AS5600_ADDR << 1) | 0)) { swStop(); return false; }
  if (!swWriteByte(startReg))               { swStop(); return false; }
  swStop();
  swStart();
  if (!swWriteByte((AS5600_ADDR << 1) | 1)) { swStop(); return false; }
  for (uint8_t i = 0; i < len; i++) buf[i] = swReadByte(i + 1 < len);
  swStop();
  return true;
}

bool hwReadRegs(uint8_t startReg, uint8_t *buf, uint8_t len) {
  Wire.beginTransmission(AS5600_ADDR);
  Wire.write(startReg);
  if (Wire.endTransmission(true) != 0) return false;
  if (Wire.requestFrom(AS5600_ADDR, len) != len) return false;
  for (uint8_t i = 0; i < len; i++) buf[i] = Wire.read();
  return true;
}

struct EncState {
  bool init = false;
  float lastRaw = 0.0f, total = 0.0f, zero = 0.0f;
  void update(uint16_t r12) {
    float cur = r12 * (360.0f / 4096.0f);
    if (!init) { lastRaw = cur; total = 0; zero = 0; init = true; return; }
    float d = cur - lastRaw;
    if (d >  180.0f) d -= 360.0f;
    if (d < -180.0f) d += 360.0f;
    total += d;
    lastRaw = cur;
  }
  float rel() const { return total - zero; }
};

EncState enc1, enc2;

void printEnc(const char *label, bool ok, uint8_t st, uint16_t raw, uint8_t agc, uint16_t mag, float relDeg, float gearDiv) {
  Serial.print(label);
  if (!ok) {
    Serial.print(F("NOT FOUND!                           "));
    return;
  }
  float rawDeg = raw * (360.0f / 4096.0f);
  Serial.print(relDeg / gearDiv, 2);
  Serial.print(F(" deg (raw="));
  Serial.print(rawDeg, 1);
  Serial.print(F(" "));
  if (!(st & 0x20))   Serial.print(F("MAG:NONE"));
  else if (st & 0x08) Serial.print(F("MAG:HIGH"));
  else if (st & 0x10) Serial.print(F("MAG:LOW "));
  else                Serial.print(F("MAG:OK  "));
  Serial.print(F(" AGC="));
  Serial.print(agc);
  Serial.print(F(" M="));
  Serial.print(mag);
  Serial.print(')');
}

void setup() {
  Serial.begin(115200);
  delay(250);

  Wire.begin();
  Wire.setClock(50000);
  Wire.setWireTimeout(25000, true);
  sdaHigh(); sclHigh();

  Serial.println(F("\n=== PH 3039 Dual-I2C AS5600 Test (Prism=A0/A3, Arm=A4/A5) ==="));
  Serial.println(F("Press [z] to zero both angles.\n"));
}

void loop() {
  while (Serial.available() > 0) {
    char c = Serial.read();
    if (c == 'z' || c == 'Z') {
      enc1.zero = enc1.total;
      enc2.zero = enc2.total;
      Serial.println(F("--> Zeroed BOTH encoders!"));
    }
  }

  uint8_t b1[3], a1[3], b2[3], a2[3];
  // Prism Table = Software I2C (A0/A3), Arm Pinion = Hardware I2C (A4/A5)
  bool ok1 = swReadRegs(0x0B, b1, 3) && swReadRegs(0x1A, a1, 3);
  bool ok2 = hwReadRegs(0x0B, b2, 3) && hwReadRegs(0x1A, a2, 3);

  uint16_t raw1 = ok1 ? ((((uint16_t)b1[1] << 8) | b1[2]) & 0x0FFF) : 0;
  uint16_t mag1 = ok1 ? ((((uint16_t)a1[1] << 8) | a1[2]) & 0x0FFF) : 0;
  uint16_t raw2 = ok2 ? ((((uint16_t)b2[1] << 8) | b2[2]) & 0x0FFF) : 0;
  uint16_t mag2 = ok2 ? ((((uint16_t)a2[1] << 8) | a2[2]) & 0x0FFF) : 0;

  if (ok1) enc1.update(raw1);
  if (ok2) enc2.update(raw2);

  printEnc("Prism(A0/A3): ", ok1, b1[0], raw1, a1[0], mag1, enc1.rel(), 1.0f);
  Serial.print(F("  ||  "));
  printEnc("Arm(A4/A5): ",   ok2, b2[0], raw2, a2[0], mag2, enc2.rel(), 3.0f);
  Serial.println();

  delay(150);
}
