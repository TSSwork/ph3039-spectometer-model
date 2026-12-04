/*
 * PH 3039 — Clean Single-AS5600 Bench Debugger (Tests 1 board at a time!)
 *
 * Tests BOTH I2C (0x36: angle, magnet status, AGC, magnitude) AND the OUT pin (A0)
 * simultaneously so you can verify each AS5600 board & magnet 100% cleanly!
 *
 * Wiring (Straight from Arduino Uno -> Single AS5600 — NO breadboard required!):
 *   Arduino 3.3V ---> AS5600 VCC   (NEVER connect to 5V!)
 *   Arduino GND  ---> AS5600 GND
 *   Arduino GND  ---> AS5600 DIR   (use a 2nd GND pin on the Uno)
 *   Arduino A4   ---> AS5600 SDA
 *   Arduino A5   ---> AS5600 SCL
 *   Arduino A0   ---> AS5600 OUT   (optional: tests Analog/PWM output too!)
 *   (Leave AS5600 GPO unconnected!)
 *
 * Serial Monitor: 115200 baud
 */

#include <Wire.h>

const uint8_t AS5600_ADDR = 0x36;
const uint8_t OUT_PIN     = A0;

int i2cErr = 0;

bool readReg8(uint8_t reg, uint8_t &val) {
  Wire.beginTransmission(AS5600_ADDR);
  Wire.write(reg);
  i2cErr = Wire.endTransmission(true);
  if (i2cErr != 0) return false;
  if (Wire.requestFrom(AS5600_ADDR, (uint8_t)1) != 1) { i2cErr = 9; return false; }
  val = Wire.read();
  return true;
}

bool readReg16(uint8_t reg, uint16_t &val) {
  Wire.beginTransmission(AS5600_ADDR);
  Wire.write(reg);
  i2cErr = Wire.endTransmission(true);
  if (i2cErr != 0) return false;
  if (Wire.requestFrom(AS5600_ADDR, (uint8_t)2) != 2) { i2cErr = 9; return false; }
  uint8_t hi = Wire.read();
  uint8_t lo = Wire.read();
  val = ((uint16_t)hi << 8) | lo;
  return true;
}

void scanI2C() {
  Serial.print(F("I2C Scan (A4=SDA, A5=SCL): "));
  uint8_t count = 0;
  for (uint8_t a = 8; a < 120; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) {
      Serial.print(F("0x"));
      if (a < 16) Serial.print('0');
      Serial.print(a, HEX);
      Serial.print(' ');
      count++;
    }
  }
  if (count == 0) Serial.println(F("NONE FOUND! (Check 3.3V, GND, A4=SDA, A5=SCL)"));
  else            Serial.println(F("-> OK!"));
}

void setup() {
  Serial.begin(115200);
  delay(300);

  Wire.begin();
  Wire.setClock(50000);           // 50 kHz = rock-solid over DuPont wires
  Wire.setWireTimeout(25000, true);

  Serial.println(F("\n========================================================"));
  Serial.println(F("  PH 3039 Single-AS5600 Bench Debugger (115200 baud)"));
  Serial.println(F("  Commands: [s] Rescan I2C"));
  Serial.println(F("========================================================"));
  scanI2C();
  Serial.println();
}

void loop() {
  while (Serial.available() > 0) {
    char c = Serial.read();
    if (c == 's' || c == 'S') scanI2C();
  }

  // 1. Read I2C registers from AS5600 (0x36)
  uint8_t status = 0, agc = 0;
  uint16_t raw = 0, mag = 0;
  bool ok = readReg8(0x0B, status) && readReg16(0x0C, raw);
  if (ok) {
    raw &= 0x0FFF;
    readReg8(0x1A, agc);
    readReg16(0x1B, mag);
    mag &= 0x0FFF;
  }

  // 2. Sample A0 (OUT pin) 24 times quickly to detect Analog vs PWM + average voltage
  int lo = 1023, hi = 0;
  long sum = 0;
  analogRead(OUT_PIN);
  for (uint8_t i = 0; i < 24; i++) {
    int v = analogRead(OUT_PIN);
    if (v < lo) lo = v;
    if (v > hi) hi = v;
    sum += v;
    delayMicroseconds(150);
  }
  int avgAdc = (int)(sum / 24);
  float volts = avgAdc * (5.0f / 1023.0f);
  float degOut = constrain(avgAdc / 675.2f, 0.0f, 1.0f) * 360.0f;

  // 3. Print clear 1-line diagnosis
  Serial.print(F("I2C(0x36): "));
  if (!ok) {
    Serial.print(F("FAIL(err="));
    Serial.print(i2cErr);
    Serial.print(F(")                                    "));
  } else {
    float degI2C = raw * (360.0f / 4096.0f);
    bool md = (status & 0x20) != 0; // Magnet detected
    bool ml = (status & 0x10) != 0; // Too weak
    bool mh = (status & 0x08) != 0; // Too strong
    if (degI2C < 100.0f) Serial.print(' ');
    if (degI2C < 10.0f)  Serial.print(' ');
    Serial.print(degI2C, 2);
    Serial.print(F(" deg | "));
    if (!md)      Serial.print(F("MAG:NONE    "));
    else if (mh)  Serial.print(F("MAG:TOO_HIGH"));
    else if (ml)  Serial.print(F("MAG:TOO_WEAK"));
    else          Serial.print(F("MAG:OK      "));
    Serial.print(F(" | AGC="));
    if (agc < 100) Serial.print(' ');
    if (agc < 10)  Serial.print(' ');
    Serial.print(agc);
    Serial.print(F(" MAG="));
    Serial.print(mag);
  }

  Serial.print(F("  ||  OUT(A0): "));
  Serial.print(volts, 2);
  Serial.print(F("V ("));
  Serial.print(degOut, 1);
  Serial.print(F(" deg)"));
  if (hi - lo > 180) Serial.print(F(" [PWM!]"));
  Serial.println();

  delay(200);
}
