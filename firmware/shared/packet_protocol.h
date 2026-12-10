#pragma once

#include <stdint.h>

// Shared 2.4 GHz nRF24L01 binary telemetry packet (6 bytes on 8-bit AVR).
// Both the wearable glove (Arduino Nano) and the robotic arm (Arduino UNO)
// must use the exact same struct layout and 5-byte pipe address.

namespace mimicarm {

constexpr uint8_t RF_CE_PIN  = 9;
constexpr uint8_t RF_CSN_PIN = 10;
constexpr uint8_t RF_PIPE_ADDRESS[6] = "00001";

struct __attribute__((packed)) ImuPacket {
  int16_t pitch;  // Hand tilt up/down   -> Arm altitude (Servo 1)
  int16_t yaw;    // Hand horizontal turn -> Gripper open/close (Servo 0)
  int16_t roll;   // Hand tilt left/right -> Arm forward/back (Servo 3)
};

static_assert(sizeof(ImuPacket) == 6, "ImuPacket must remain 6 bytes");

}  // namespace mimicarm
