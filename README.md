# MimicARM — Teleoperated Robotic Arm

A wireless, gesture-controlled robotic manipulator built as my B.Sc. Robotics thesis project at **Transilvania University of Brașov**.

The idea behind MimicArm is simple: instead of fighting joysticks or button panels, you wear a lightweight inertial sensor glove and the 3D-printed robotic arm mirrors your hand's intent over a 2.4 GHz radio link. Under the hood, getting a real physical arm to pick up and place objects smoothly — without jitter, overshoot, or accidentally dropping the payload — took six firmware iterations and a custom **Digital Clutch with Position Memory** controller.

![MimicArm Distributed Architecture](./assets/system_architecture.svg)

---

## Real Hardware Build

### Robotic Arm Node (RX)
The stationary testbed integrates the 3D-printed PETG manipulator, an Arduino UNO with an nRF24L01 receiver, a 12-bit **PCA9685** I2C PWM driver, and a dedicated external power stage (2S 18650 Li-Ion pack + adjustable step-down buck converter with digital voltmeter) supplying the isolated servo power rail (`V+`).

![Robotic Arm Receiver Node](./assets/arm_receiver_setup.jpg)

### Wearable Sensor Glove (TX)
The wearable controller mounts an Arduino Nano, an **MPU-6050** 6-DOF IMU, and an **nRF24L01+PA+LNA** transceiver with an external SMA antenna on a mini breadboard strapped to the back of the glove.

![Wearable Sensor Glove](./assets/glove_transmitter.jpg)

---

## Why a "Digital Clutch"?

Anyone who has tried mapping raw MPU-6050 angles directly to a robotic arm runs into the same three headaches immediately:
1. **Human wrists are coupled.** Try tilting your hand up (Pitch) to lift an object without slightly twisting your wrist (Yaw) — you can't. With naive parallel control, lifting the arm opens the gripper and drops the object.
2. **Micro-servos + 3D-printed inertia = violent overshoot.** Feeding raw velocity or sudden 1:1 steps into MG90S servos slams the linkage into the table or its mechanical stops.
3. **Resets break Pick-and-Place.** If relaxing your hand snaps the target angles back to 90°, you lose your grip the moment you switch axes.

Inspired by how surgical telemanipulators (like the da Vinci system) use a clutch pedal to decouple hand repositioning from instrument motion, MimicArm solves this purely in software:

- **Mutually Exclusive FSM:** Only one joint can move at a time (`Yaw -> Gripper`, `Pitch -> Altitude`, `Roll -> Forward/Back`). While one axis is active, parasitic motion on the other two is completely ignored.
- **Dual Hysteresis (`20°` engage / `10°` release):** Prevents chattering around a single threshold when your hand hovers near neutral.
- **Position Memory:** Returning your hand to neutral (`< 10°`) drops back to `Standby` while locking every joint at its last target — keeping full grip force on the payload.
- **400 ms Non-Blocking Transition Guard:** Uses `millis()` (never `delay()`) to block accidental axis triggers while your wrist settles back to center, while keeping the IIR filter and RF link running at full speed.

---

## Signal Conditioning & Math

Both nodes run at ~66 Hz (`Ts = 15 ms`) over a compact **6-byte binary struct** (`int pitch, yaw, roll`) sent on nRF24L01 pipe `"00001"` — no slow ASCII string parsing.

### 1. Wearable Glove (Arduino Nano + MPU-6050)
- **1-Second Boot Auto-Calibration:** On power-up, `setup()` averages 100 raw I2C readings (`100 × 10 ms`) to zero out static accelerometer offsets and gyroscope Z-bias, cutting stationary Yaw drift by more than an order of magnitude (from `~0.32°/s` down to `~0.025°/s`).
- **Drift-Free Pitch & Roll:** Computed directly from the gravity vector via `atan2`, so they never drift over time.
- **Integrated Yaw:** Since the accelerometer is physically blind to horizontal rotation around Z, Yaw integrates `(gz / 131.0 - gyroZOffset) * dt` with a `0.5°/s` deadband and `[-70°, +70°]` bounds.

### 2. Robotic Arm (Arduino UNO + PCA9685)
- **Slew-Rate Clamping:** Each active cycle integrates a velocity-clamped increment:
  - `±0.4°/cycle` (`~26.7°/s` ceiling) for the MG90S main joints (`CH1`, `CH3`)
  - `±0.6°/cycle` (`~40.0°/s` ceiling) for the low-inertia SG90 gripper (`CH0`)
- **First-Order IIR Low-Pass Filter:** Runs continuously on every joint (even during Standby and the 400 ms guard window):
  $$\theta_{\text{curr}}[k] = \theta_{\text{curr}}[k-1] + \alpha \cdot \big(\theta_{\text{target}}[k] - \theta_{\text{curr}}[k-1]\big), \quad \alpha = 0.05$$
  With $T_s = 15\text{ ms}$, this gives a time constant $\tau = -T_s / \ln(1 - \alpha) \approx 0.29\text{ s}$ and zero overshoot (real pole at $p = 0.95$).

---

## Wiring & Channel Map

Generating servo PWM directly on an Arduino UNO with `Servo.h` while polling SPI (nRF24L01) and UART telemetry introduces Timer1 interrupt jitter. Offloading PWM to a **12-bit PCA9685** over I2C solves jitter completely and physically isolates the 5–6 V / 3 A servo power rail (`V+`) from the Arduino's 5 V logic rail (`VCC`).

### Wearable Glove Node (TX — Arduino Nano)
| Module | Pin | Arduino Nano | Notes |
| :--- | :--- | :--- | :--- |
| **MPU-6050** | `VCC / GND` | `5V / GND` | On-board 3.3V LDO, I2C addr `0x68` |
| **MPU-6050** | `SDA / SCL` | `A4 / A5` | I2C bus |
| **nRF24L01** | `VCC / GND` | `3.3V / GND` | **3.3V strictly** + `10 µF` decoupling cap |
| **nRF24L01** | `CE / CSN` | `D9 / D10` | Radio enable & SPI chip select |
| **nRF24L01** | `MOSI / MISO / SCK` | `D11 / D12 / D13` | Hardware SPI |

### Robotic Arm Node (RX — Arduino UNO)
| Module | Pin / Channel | Connection | Role & Limits |
| :--- | :--- | :--- | :--- |
| **nRF24L01** | `CE, CSN, SPI` | `D9–D13`, `3.3V` | 2.4 GHz RX (`10 µF` cap across 3.3V/GND) |
| **PCA9685** | `SDA / SCL` | `A4 / A5` | I2C addr `0x40`, 60 Hz PWM (`SERVOMIN=150`, `SERVOMAX=550`) |
| **PCA9685 `V+`** | Terminal block | 2S 18650 + Buck (`6V / 3A`) | Handles `~2.2 A` peak stall current (common `GND` with UNO) |
| **CH 0 (SG90)** | Gripper | Yaw (`State 3`) | Safe software range `20°–160°` |
| **CH 1 (MG90S)** | Altitude (Up/Down) | Pitch (`State 1`) | Safe software range `10°–170°` |
| **CH 2 (MG90S)** | Base Rotation | *Intentionally disabled* | Never initialized in `setup()` so it stays completely passive |
| **CH 3 (MG90S)** | Forward / Back | Roll (`State 2`) | Safe software range `10°–170°` |

---

## Lessons Learned (6 Firmware Iterations)

| Version | What We Tried | What Happened / Fix |
| :--- | :--- | :--- |
| **V1** | Parallel control + `CH2` centered in `setup()` | Even a single `setPWM(2, ...)` energized the base servo and caused startup twitches -> removed `CH2` completely. |
| **V2** | Isolated `CH0` direct 1:1 (no filter) | Validated maximum instantaneous grip torque and safe mechanical endpoints (`20°–160°`). |
| **V3** | First Mutex FSM with unclamped velocity | MG90S joints accelerated too hard and slammed into the `10°/170°` stops. |
| **V4** | Heavy clamping (`±0.3°`) + aggressive IIR (`α=0.015`) | Stopped collisions, but felt sluggish and overly damped. |
| **V5** | 1:1 mirror mapping + auto-reset to 90° | Revealed Servo 3 gravity torque limit (fixed with 6V/3A rail) and proved auto-reset drops payloads. |
| **V6 (Final)** | **Digital Clutch with Position Memory** | `20°/10°` hysteresis, `400 ms` guard, `±0.4°/±0.6°` clamping, `α=0.05` IIR — smooth, predictable Pick-and-Place. |

---

## Repository Structure

```text
MimicArm/
├── assets/                                # Architecture diagram & real hardware photos
├── firmware/
│   ├── glove_transmitter/                 # Arduino Nano (MPU-6050 + nRF24L01 TX)
│   ├── arm_receiver/                      # Arduino UNO (nRF24L01 RX + PCA9685 + V6 FSM)
│   └── shared/packet_protocol.h           # Shared 6-byte binary RF struct & pipe config
├── simulation/
│   └── generate_diagrams.py               # Discrete-time V6 controller simulation script
├── tools/
│   ├── pca9685_servo_center/              # Bench utility to align horns at 90° (CH2 silent)
│   └── rf_link_test/                      # Live nRF24L01 packet rate & telemetry tester
└── platformio.ini                         # Optional PlatformIO multi-board build config
```

## Quick Start

**Arduino IDE:**
1. Install `RF24` (TMRh20) and `Adafruit PWM Servo Driver Library`.
2. Flash `firmware/glove_transmitter/glove_transmitter.ino` to the **Arduino Nano**.
3. Flash `firmware/arm_receiver/arm_receiver.ino` to the **Arduino UNO**.
4. Power the PCA9685 `V+` rail from the 2S 18650 + step-down converter (set to 5–6 V), hold the glove level for 1 second at boot, and monitor live FSM telemetry at `9600 baud`.

**PlatformIO:**
```bash
pio run -e glove_nano -t upload
pio run -e arm_uno -t upload
```
