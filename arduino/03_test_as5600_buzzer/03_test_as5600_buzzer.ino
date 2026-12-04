/*
 * PH 3039 LEGO Mini-Spectrometer — Step 3 Component Test:
 *   AS5600 #1 (I2C on A4/A5) + AS5600 #2 (Analog OUT on A0) + 5V Buzzer (D7)
 *
 * CRITICAL PRECAUTION: Power BOTH white AS5600 modules from Arduino 3.3V — NEVER 5V!
 *
 * Wiring (Pin-by-Pin):
 *   AS5600 #1 (Prism Table — I2C mode):
 *     VCC -> Arduino 3.3V
 *     GND -> Breadboard GND
 *     DIR -> Breadboard GND
 *     SDA -> Arduino A4
 *     SCL -> Arduino A5
 *     (Leave OUT and GPO unconnected)
 *
 *   AS5600 #2 (Manual Arm 3:1 Pinion — Analog OUT mode):
 *     VCC -> Arduino 3.3V
 *     GND -> Breadboard GND
 *     DIR -> Breadboard GND
 *     OUT -> Arduino A0
 *     (Leave GPO, SDA, SCL unconnected! Grounding GPO switches to PWM!)
 *
 *   5V Buzzer:
 *     Buzzer (+) -> Arduino D7
 *     Buzzer (-) -> Breadboard GND
 *
 * Serial Monitor (115200 baud) commands:
 *   'z' = Zero both angles at current magnet positions
 *   'b' = Beep buzzer test
 */

#include <Wire.h>

const uint8_t AS5600_ADDR = 0x36;
const uint8_t ARM_ENC_PIN = A0;
const uint8_t BUZZER_PIN  = 7;

// On a 5.0V Arduino Uno, AS5600 Analog OUT swings 0.0V .. 3.3V -> ADC ~ 0 .. 675
const float ADC_MAX_3V3 = 675.2f;

float zeroPrismDeg = 0.0f;
float zeroArmDeg   = 0.0f;

bool readReg8(uint8_t reg, uint8_t &val) {
  Wire.beginTransmission(AS5600_ADDR);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom(AS5600_ADDR, (uint8_t)1) != 1) return false;
  val = Wire.read();
  return true;
}

bool readReg16(uint8_t reg, uint16_t &val) {
  Wire.beginTransmission(AS5600_ADDR);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom(AS5600_ADDR, (uint8_t)2) != 2) return false;
  uint8_t hi = Wire.read();
  uint8_t lo = Wire.read();
  val = ((uint16_t)hi << 8) | lo;
  return true;
}

void beep(uint16_t freqHz, uint16_t ms) {
  tone(BUZZER_PIN, freqHz, ms);
  delay(ms + 25);
  noTone(BUZZER_PIN);
}

float wrapDeg(float a) {
  while (a < 0.0f) a += 360.0f;
  while (a >= 360.0f) a -= 360.0f;
  return a;
}

int readAvgA0() {
  analogRead(ARM_ENC_PIN);
  long sum = 0;
  for (uint8_t i = 0; i < 16; i++) sum += analogRead(ARM_ENC_PIN);
  return (int)(sum / 16);
}

void setup() {
  pinMode(BUZZER_PIN, OUTPUT);
  digitalWrite(BUZZER_PIN, LOW);

  Serial.begin(115200);
  delay(250);

  Wire.begin();
  // IMPORTANT: Disable Uno's internal 5V pull-ups on A4/A5 so the 3.3V AS5600
  // board's own 10 kOhm pull-ups hold the I2C bus safely at 3.3V!
  digitalWrite(SDA, LOW);
  digitalWrite(SCL, LOW);
  Wire.setClock(100000);

  Serial.println(F("\n=== PH 3039 Step 3: AS5600 #1 (I2C A4/A5) + AS5600 #2 (A0) + Buzzer (D7) ==="));
  Serial.println(F("Commands: [z] Zero angles | [b] Buzzer test"));

  // Quick I2C check for AS5600 #1
  Wire.beginTransmission(AS5600_ADDR);
  if (Wire.endTransmission() == 0) {
    Serial.println(F("AS5600 #1 detected on I2C address 0x36! [OK]"));
  } else {
    Serial.println(F("WARNING: AS5600 #1 NOT found at 0x36! Check 3.3V, GND, SDA->A4, SCL->A5."));
  }

  // Cheerful startup double-beep on D7
  beep(1800, 70);
  beep(2400, 90);
}

void loop() {
  // 1. Read AS5600 #1 (I2C)
  uint8_t status = 0, agc = 0;
  uint16_t raw1 = 0, mag1 = 0;
  bool ok1 = readReg8(0x0B, status) && readReg16(0x0C, raw1);
  if (ok1) {
    raw1 &= 0x0FFF;
    readReg8(0x1A, agc);
    readReg16(0x1B, mag1);
    mag1 &= 0x0FFF;
  }
  float prismDeg = ok1 ? (raw1 * (360.0f / 4096.0f)) : -1.0f;

  // 2. Read AS5600 #2 (Analog OUT on A0)
  int adc2 = readAvgA0();
  float v2 = adc2 * (5.0f / 1023.0f);
  float pinionDeg = constrain(adc2 / ADC_MAX_3V3, 0.0f, 1.0f) * 360.0f;

  // Handle serial commands
  while (Serial.available() > 0) {
    char c = Serial.read();
    if (c == 'z' || c == 'Z') {
      if (ok1) zeroPrismDeg = prismDeg;
      zeroArmDeg = pinionDeg;
      Serial.println(F("--> Zeroed both encoders at current positions!"));
      beep(2200, 60);
    } else if (c == 'b' || c == 'B') {
      Serial.println(F("--> Beep!"));
      beep(2000, 120);
    }
  }

  // Print formatted live status
  Serial.print(F("AS5600 #1 (I2C): "));
  if (!ok1) {
    Serial.print(F("NOT FOUND!           "));
  } else {
    bool md = (status & 0x20) != 0; // Magnet detected
    bool ml = (status & 0x10) != 0; // Magnet too weak
    bool mh = (status & 0x08) != 0; // Magnet too strong
    Serial.print(wrapDeg(prismDeg - zeroPrismDeg), 2);
    Serial.print(F(" deg (raw="));
    Serial.print(raw1);
    Serial.print(F(" "));
    if (!md)      Serial.print(F("MAG:NONE"));
    else if (mh)  Serial.print(F("MAG:HIGH"));
    else if (ml)  Serial.print(F("MAG:LOW "));
    else          Serial.print(F("MAG:OK  "));
    Serial.print(F(" AGC="));
    Serial.print(agc);
    Serial.print(F(")"));
  }

  Serial.print(F("  |  AS5600 #2 (A0): "));
  float relPinion = wrapDeg(pinionDeg - zeroArmDeg);
  Serial.print(relPinion, 1);
  Serial.print(F(" deg [arm="));
  Serial.print(relPinion / 3.0f, 2);
  Serial.print(F(" deg] (ADC="));
  Serial.print(adc2);
  Serial.print(F(", "));
  Serial.print(v2, 2);
  Serial.println(F("V)"));

  delay(150);
}
