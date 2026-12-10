/*
 * MimicArm — Wearable Glove Transmitter (Arduino Nano + MPU-6050 + nRF24L01)
 *
 * Reads 6-DOF inertial orientation from the MPU-6050 over I2C, performs a
 * 1-second stationary auto-calibration at power-on (100 samples x 10 ms),
 * computes drift-free Pitch/Roll from the gravity vector and integrated Yaw
 * from the Z-axis gyroscope, and streams a compact 6-byte binary packet over
 * 2.4 GHz RF at ~66 Hz.
 */

#include <SPI.h>
#include <nRF24L01.h>
#include <RF24.h>
#include <Wire.h>
#include <math.h>

RF24 radio(9, 10);
const byte address[6] = "00001";
const int MPU_ADDR = 0x68;

struct PachetDate {
  int pitch;
  int yaw;
  int roll;
};
PachetDate dateMpu;

// Calibration baselines computed during setup()
float pitchOffset = 0.0f;
float rollOffset  = 0.0f;
float gyroZOffset = 0.0f;

float unghiYaw = 0.0f;
unsigned long timpAnterior = 0;

void citesteMpuBrut(int16_t &ax, int16_t &ay, int16_t &az, int16_t &gz) {
  Wire.beginTransmission(MPU_ADDR);
  Wire.write(0x3B);  // ACCEL_XOUT_H
  Wire.endTransmission(false);
  Wire.requestFrom(MPU_ADDR, 14, true);

  ax = (Wire.read() << 8) | Wire.read();
  ay = (Wire.read() << 8) | Wire.read();
  az = (Wire.read() << 8) | Wire.read();
  Wire.read(); Wire.read();  // Temperature (unused)
  Wire.read(); Wire.read();  // Gyro X (unused)
  Wire.read(); Wire.read();  // Gyro Y (unused)
  gz = (Wire.read() << 8) | Wire.read();
}

void setup() {
  Serial.begin(9600);
  Wire.begin();

  // Wake up MPU-6050 (clear sleep bit in PWR_MGMT_1)
  Wire.beginTransmission(MPU_ADDR);
  Wire.write(0x6B);
  Wire.write(0);
  Wire.endTransmission(true);

  radio.begin();
  radio.openWritingPipe(address);
  radio.setPALevel(RF24_PA_MIN);
  radio.stopListening();

  // 1-second stationary auto-calibration (100 samples x 10 ms)
  // Keep the glove level and still during power-on.
  float sumaPitch = 0.0f;
  float sumaRoll  = 0.0f;
  float sumaGyroZ = 0.0f;

  for (int i = 0; i < 100; i++) {
    int16_t ax, ay, az, gz;
    citesteMpuBrut(ax, ay, az, gz);

    float p = atan2((float)ax, sqrt((float)ay * ay + (float)az * az)) * 180.0f / PI;
    float r = atan2((float)ay, sqrt((float)ax * ax + (float)az * az)) * 180.0f / PI;

    sumaPitch += p;
    sumaRoll  += r;
    sumaGyroZ += (float)gz / 131.0f;  // +/-250 deg/s sensitivity = 131 LSB/(deg/s)
    delay(10);
  }

  pitchOffset  = sumaPitch / 100.0f;
  rollOffset   = sumaRoll  / 100.0f;
  gyroZOffset  = sumaGyroZ / 100.0f;
  timpAnterior = millis();
}

void loop() {
  int16_t ax, ay, az, gz;
  citesteMpuBrut(ax, ay, az, gz);

  unsigned long timpCurent = millis();
  float dt = (timpCurent - timpAnterior) / 1000.0f;
  timpAnterior = timpCurent;

  // Drift-free Pitch & Roll from gravity vector
  float pitch = atan2((float)ax, sqrt((float)ay * ay + (float)az * az)) * 180.0f / PI - pitchOffset;
  float roll  = atan2((float)ay, sqrt((float)ax * ax + (float)az * az)) * 180.0f / PI - rollOffset;

  // Integrated Yaw from Z-axis gyroscope with deadband to suppress stationary drift
  float vitezaYaw = ((float)gz / 131.0f) - gyroZOffset;
  if (abs(vitezaYaw) > 0.5f) {
    unghiYaw += vitezaYaw * dt;
  }
  unghiYaw = constrain(unghiYaw, -70.0f, 70.0f);

  dateMpu.pitch = (int)pitch;
  dateMpu.roll  = (int)roll;
  dateMpu.yaw   = (int)unghiYaw;

  radio.write(&dateMpu, sizeof(PachetDate));

  Serial.print("Pitch: ");
  Serial.print(dateMpu.pitch);
  Serial.print(" | Roll: ");
  Serial.print(dateMpu.roll);
  Serial.print(" | Yaw: ");
  Serial.println(dateMpu.yaw);

  delay(15);
}
