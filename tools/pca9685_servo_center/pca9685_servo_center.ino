/*
 * MimicArm — PCA9685 Bench Centering Utility
 *
 * Safely moves active arm channels (CH0 Gripper, CH1 Altitude, CH3 Forward/Back)
 * to 90 degrees for mechanical horn alignment while keeping CH2 (Base) completely
 * unpowered and silent.
 */

#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>

Adafruit_PWMServoDriver pwm = Adafruit_PWMServoDriver();

#define SERVOMIN 150
#define SERVOMAX 550

uint16_t degToPulse(float deg) {
  return (uint16_t)(SERVOMIN + (deg / 180.0f) * (SERVOMAX - SERVOMIN));
}

void setup() {
  Serial.begin(9600);
  pwm.begin();
  pwm.setPWMFreq(60);

  pwm.setPWM(0, 0, degToPulse(90.0f));
  pwm.setPWM(1, 0, degToPulse(90.0f));
  pwm.setPWM(3, 0, degToPulse(90.0f));

  Serial.println(F("PCA9685 centered: CH0=90, CH1=90, CH3=90 (CH2 intentionally off)."));
}

void loop() {
  // Hold neutral stance
}
