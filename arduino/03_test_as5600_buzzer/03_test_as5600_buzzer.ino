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

int lastErr = 0, lastGot = 0;

bool readReg8(uint8_t reg, uint8_t &val) {
  Wire.beginTransmission(AS5600_ADDR);
  Wire.write(reg);
  lastErr = Wire.endTransmission(true);
  if (lastErr != 0) return false;
  lastGot = Wire.requestFrom(AS5600_ADDR, (uint8_t)1);
  if (lastGot != 1) return false;
  val = Wire.read();
  return true;
}

bool readReg16(uint8_t reg, uint16_t &val) {
  Wire.beginTransmission(AS5600_ADDR);
  Wire.write(reg);
  lastErr = Wire.endTransmission(true);
  if (lastErr != 0) return false;
  lastGot = Wire.requestFrom(AS5600_ADDR, (uint8_t)2);
  if (lastGot != 2) return false;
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

bool isPwmMode2 = false;

int readAvgA0() {
  analogRead(ARM_ENC_PIN);
  long sum = 0;
  for (uint8_t i = 0; i < 16; i++) sum += analogRead(ARM_ENC_PIN);
  return (int)(sum / 16);
}

// Reads AS5600 #2 PWM duty cycle directly on A0 (digital pin 14) with 12-bit precision!
bool readPwmAngleA0(float &degOut, float &dutyPctOut, unsigned long &periodUsOut) {
  unsigned long sumH = 0, sumL = 0;
  const uint8_t N = 4;
  for (uint8_t i = 0; i < N; i++) {
    unsigned long tH = pulseIn(ARM_ENC_PIN, HIGH, 25000);
    unsigned long tL = pulseIn(ARM_ENC_PIN, LOW,  25000);
    if (tH == 0 || tL == 0) return false;
    sumH += tH;
    sumL += tL;
  }
  unsigned long tot = sumH + sumL;
  periodUsOut = tot / N;
  float duty = (float)sumH / (float)tot;
  dutyPctOut = duty * 100.0f;
  // AS5600 PWM spec: 128 clocks HIGH start + 0..4095 data + 128 clocks LOW stop (4351 total)
  float norm = (duty - 0.02942f) / 0.94116f;
  degOut = constrain(norm, 0.0f, 1.0f) * 360.0f;
  return true;
}

void setup() {
  pinMode(BUZZER_PIN, OUTPUT);
  digitalWrite(BUZZER_PIN, LOW);

  Serial.begin(115200);
  delay(250);

  // Keep Uno's weak ~35k internal pull-ups enabled so the bus reaches ~3.67V,
  // safely above ATmega328P's 3.50V I2C VIH threshold while staying under AS5600's 3.8V max!
  Wire.begin();
  Wire.setClock(50000); // Slower 50 kHz clock = much more reliable on breadboard DuPont wires!
  Wire.setWireTimeout(25000, true);

  Serial.println(F("\n=== PH 3039 Step 3: AS5600 #1 (I2C A4/A5) + AS5600 #2 (A0) + Buzzer (D7) ==="));
  Serial.println(F("Commands: [z] Zero angles | [b] Buzzer test | [s] Rescan I2C"));

  // Full I2C scan on boot
  uint8_t found = 0;
  Serial.print(F("Scanning I2C (A4=SDA, A5=SCL)... "));
  for (uint8_t addr = 8; addr < 120; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print(F("0x"));
      if (addr < 16) Serial.print('0');
      Serial.print(addr, HEX);
      Serial.print(' ');
      found++;
    }
  }
  if (found == 0) {
    Serial.println(F("NONE! Check 3.3V, GND, SDA->A4, SCL->A5."));
  } else {
    Serial.println(F("[OK]"));
  }

  // Cheerful startup beep on D7
  beep(2000, 80);
}

void loop() {
  // 1. Read AS5600 #1 (I2C on A4/A5)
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
  bool ok2 = true;
  isPwmMode2 = false;

  // Handle serial commands
  while (Serial.available() > 0) {
    char c = Serial.read();
    if (c == 'z' || c == 'Z') {
      if (ok1) zeroPrismDeg = prismDeg;
      if (ok2) zeroArmDeg = pinionDeg;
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
    Serial.print(F("ERR(e="));
    Serial.print(lastErr);
    Serial.print(F(",n="));
    Serial.print(lastGot);
    Serial.print(F(")          "));
  } else {
    bool md = (status & 0x20) != 0;
    bool ml = (status & 0x10) != 0;
    bool mh = (status & 0x08) != 0;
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

  delay(120);
}
