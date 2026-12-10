/*
 * MimicArm — Robotic Arm Receiver (Arduino UNO + nRF24L01 + PCA9685)
 *
 * Implements the V6 "Digital Clutch with Position Memory" controller:
 *  - Mutually exclusive Finite State Machine (FSM): only one joint moves at a time.
 *  - Dual hysteresis thresholds (20 deg engage / 10 deg release) prevent chattering.
 *  - Non-blocking 400 ms transition guard (millis) blocks accidental axis switches.
 *  - Slew-rate clamping (+/-0.4 deg/cycle for MG90S, +/-0.6 deg/cycle for SG90).
 *  - First-order IIR low-pass filter (alpha = 0.05, tau ~ 0.29 s) eliminates overshoot.
 *  - Base channel (PCA9685 CH2) is intentionally never driven to keep it passive.
 */

#include <SPI.h>
#include <nRF24L01.h>
#include <RF24.h>
#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>

RF24 radio(9, 10);
const byte address[6] = "00001";

Adafruit_PWMServoDriver pwm = Adafruit_PWMServoDriver();

#define SERVOMIN  150
#define SERVOMAX  550

struct PachetDate {
  int pitch;
  int yaw;
  int roll;
};
PachetDate dateMpu;

// Target & filtered joint angles (memorized across standby transitions)
float unghiServo1Tinta  = 90.0f;  // CH1: Altitude (MG90S)
float unghiServo3Tinta  = 90.0f;  // CH3: Forward / Back (MG90S)
float unghiGripperTinta = 90.0f;  // CH0: Gripper (SG90)

float unghiServo1Curent  = 90.0f;
float unghiServo3Curent  = 90.0f;
float unghiGripperCurent = 90.0f;

// Digital signal conditioning parameters
const float factorNetezire      = 0.05f;   // IIR low-pass alpha (tau ~ 0.29 s @ 15 ms)
const float multiplicatorViteza = 0.015f;  // Proportional velocity gain

// Mutually exclusive FSM state & hysteresis thresholds
// 0 = Standby | 1 = Altitude (Pitch) | 2 = Forward/Back (Roll) | 3 = Gripper (Yaw)
int axaActiva = 0;
const int pragActivare    = 20;
const int pragDezactivare = 10;
unsigned long timpEliberare = 0;
const unsigned long pauzaTranzitie = 400;  // Non-blocking guard interval [ms]

uint16_t angleToPwm(float deg) {
  return (uint16_t)(SERVOMIN + (deg / 180.0f) * (SERVOMAX - SERVOMIN));
}

void setup() {
  Serial.begin(9600);

  radio.begin();
  radio.openReadingPipe(0, address);
  radio.setPALevel(RF24_PA_MIN);
  radio.startListening();

  pwm.begin();
  pwm.setPWMFreq(60);

  // Initialize only active channels (CH0, CH1, CH3). CH2 (base) is left unpowered.
  pwm.setPWM(0, 0, angleToPwm(90.0f));
  pwm.setPWM(1, 0, angleToPwm(90.0f));
  pwm.setPWM(3, 0, angleToPwm(90.0f));
}

void loop() {
  if (radio.available()) {
    radio.read(&dateMpu, sizeof(PachetDate));

    unsigned long timpCurent = millis();

    // State 0 (Standby): engage highest-priority axis once guard interval expires
    // Priority: Yaw (Gripper) > Pitch (Altitude) > Roll (Forward/Back)
    if (axaActiva == 0 && (timpCurent - timpEliberare > pauzaTranzitie)) {
      if (abs(dateMpu.yaw) > pragActivare)        axaActiva = 3;
      else if (abs(dateMpu.pitch) > pragActivare) axaActiva = 1;
      else if (abs(dateMpu.roll) > pragActivare)  axaActiva = 2;
    }

    // Active axis integration with hysteresis release & slew-rate clamping
    if (axaActiva == 1) {
      if (abs(dateMpu.pitch) < pragDezactivare) {
        axaActiva = 0;
        timpEliberare = timpCurent;
      } else {
        float viteza = constrain(dateMpu.pitch * multiplicatorViteza, -0.4f, 0.4f);
        unghiServo1Tinta += viteza;
      }
    } else if (axaActiva == 2) {
      if (abs(dateMpu.roll) < pragDezactivare) {
        axaActiva = 0;
        timpEliberare = timpCurent;
      } else {
        float viteza = constrain(dateMpu.roll * multiplicatorViteza, -0.4f, 0.4f);
        unghiServo3Tinta += viteza;
      }
    } else if (axaActiva == 3) {
      if (abs(dateMpu.yaw) < pragDezactivare) {
        axaActiva = 0;
        timpEliberare = timpCurent;
      } else {
        float viteza = constrain(dateMpu.yaw * multiplicatorViteza, -0.6f, 0.6f);
        unghiGripperTinta += viteza;
      }
    }

    // Mechanical safety limits
    unghiServo1Tinta  = constrain(unghiServo1Tinta,  10.0f, 170.0f);
    unghiServo3Tinta  = constrain(unghiServo3Tinta,  10.0f, 170.0f);
    unghiGripperTinta = constrain(unghiGripperTinta, 20.0f, 160.0f);

    // First-order discrete IIR low-pass filter (runs continuously, even in standby)
    unghiServo1Curent  += factorNetezire * (unghiServo1Tinta  - unghiServo1Curent);
    unghiServo3Curent  += factorNetezire * (unghiServo3Tinta  - unghiServo3Curent);
    unghiGripperCurent += factorNetezire * (unghiGripperTinta - unghiGripperCurent);

    // Drive 12-bit PCA9685 channels
    pwm.setPWM(0, 0, angleToPwm(unghiGripperCurent));
    pwm.setPWM(1, 0, angleToPwm(unghiServo1Curent));
    pwm.setPWM(3, 0, angleToPwm(unghiServo3Curent));

    Serial.print("AxActiv: ");
    Serial.print(axaActiva);
    Serial.print(" | Alt: ");
    Serial.print(unghiServo1Curent);
    Serial.print(" | F/S: ");
    Serial.print(unghiServo3Curent);
    Serial.print(" | Grip: ");
    Serial.println(unghiGripperCurent);

    delay(15);
  }
}
