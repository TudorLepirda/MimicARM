/*
 * MimicArm — nRF24L01 Wireless Link Diagnostic (Receiver Side)
 *
 * Prints incoming 6-byte PachetDate frames and packet rate (Hz) to verify
 * SPI wiring, 3.3V decoupling capacitor stability, and RF pipe matching.
 */

#include <SPI.h>
#include <nRF24L01.h>
#include <RF24.h>

RF24 radio(9, 10);
const byte address[6] = "00001";

struct PachetDate {
  int pitch;
  int yaw;
  int roll;
};
PachetDate pkt;

unsigned long rxCount = 0;
unsigned long lastReportMs = 0;

void setup() {
  Serial.begin(9600);
  if (!radio.begin()) {
    Serial.println(F("[ERR] nRF24L01 not responding on SPI (check 3.3V & pins D9-D13)."));
    while (1) {}
  }
  radio.openReadingPipe(0, address);
  radio.setPALevel(RF24_PA_MIN);
  radio.startListening();
  Serial.println(F("[OK] Listening on pipe '00001' for 6-byte IMU packets..."));
}

void loop() {
  if (radio.available()) {
    radio.read(&pkt, sizeof(PachetDate));
    rxCount++;
  }

  unsigned long now = millis();
  if (now - lastReportMs >= 1000) {
    lastReportMs = now;
    Serial.print(F("Rate: "));
    Serial.print(rxCount);
    Serial.print(F(" Hz | Pitch="));
    Serial.print(pkt.pitch);
    Serial.print(F(" Roll="));
    Serial.print(pkt.roll);
    Serial.print(F(" Yaw="));
    Serial.println(pkt.yaw);
    rxCount = 0;
  }
}
