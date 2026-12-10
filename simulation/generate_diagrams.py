"""
MimicArm — Controller Simulation & Technical Diagram Generator (Zero-Dependency)

Simulates the exact V6 discrete-time receiver firmware (Ts = 15 ms, alpha = 0.05,
slew-rate clamping, 20/10 deg hysteresis FSM, 400 ms non-blocking guard) and
exports clean SVG figures into ../assets/ for the repository README.
"""

import math
import os

ASSETS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)


def write_svg(filename, content):
    path = os.path.join(ASSETS_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Generated {path}")


def generate_system_architecture():
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 400" width="960" height="400">
  <defs>
    <marker id="arr-blue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#1d4ed8"/>
    </marker>
    <marker id="arr-orange" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#d97706"/>
    </marker>
    <marker id="arr-green" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#0f766e"/>
    </marker>
    <marker id="arr-red" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#dc2626"/>
    </marker>
  </defs>

  <rect width="960" height="400" rx="14" fill="#f8fafc" stroke="#e2e8f0" stroke-width="1.5"/>
  <text x="480" y="34" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="18" font-weight="700" fill="#0f172a">MimicArm — Distributed 2.4 GHz Teleoperation Architecture</text>

  <!-- TX NODE -->
  <rect x="24" y="56" width="380" height="316" rx="12" fill="#eff6ff" stroke="#3b82f6" stroke-width="2" stroke-dasharray="6,4"/>
  <text x="214" y="82" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="14" font-weight="700" fill="#1e3a8a">WEARABLE GLOVE NODE (TX)</text>

  <!-- MPU-6050 -->
  <rect x="44" y="102" width="150" height="92" rx="10" fill="#ffffff" stroke="#2563eb" stroke-width="1.8"/>
  <text x="119" y="130" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="14" font-weight="700" fill="#0f172a">MPU-6050</text>
  <text x="119" y="150" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" fill="#475569">6-DOF IMU (MEMS)</text>
  <text x="119" y="168" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11" fill="#64748b">Accel (P/R) + Gyro (Y)</text>
  <text x="119" y="184" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" font-weight="600" fill="#2563eb">I2C Addr: 0x68</text>

  <!-- Arduino Nano -->
  <rect x="44" y="244" width="150" height="104" rx="10" fill="#ffffff" stroke="#1d4ed8" stroke-width="1.8"/>
  <text x="119" y="272" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="14" font-weight="700" fill="#0f172a">Arduino Nano</text>
  <text x="119" y="292" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" fill="#475569">ATmega328P @ 16 MHz</text>
  <text x="119" y="310" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11" fill="#64748b">1s Auto-Calibration</text>
  <text x="119" y="328" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11" fill="#64748b">Euler + Yaw Integration</text>

  <!-- I2C Arrow TX -->
  <line x1="119" y1="194" x2="119" y2="239" stroke="#1d4ed8" stroke-width="2" marker-end="url(#arr-blue)"/>
  <text x="130" y="222" font-family="Segoe UI, Arial, sans-serif" font-size="11" font-weight="700" fill="#1d4ed8">I2C (A4/A5)</text>

  <!-- nRF24L01 TX -->
  <rect x="236" y="170" width="146" height="104" rx="10" fill="#fffbeb" stroke="#d97706" stroke-width="1.8"/>
  <text x="309" y="198" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="14" font-weight="700" fill="#92400e">nRF24L01 (TX)</text>
  <text x="309" y="218" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" fill="#78350f">2.4 GHz ISM RF</text>
  <text x="309" y="236" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11" fill="#92400e">Pipe: "00001"</text>
  <text x="309" y="254" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#b45309">3.3V + 10uF Cap</text>

  <!-- SPI Arrow TX -->
  <path d="M 194 296 L 218 296 L 218 222 L 231 222" fill="none" stroke="#1d4ed8" stroke-width="2" marker-end="url(#arr-blue)"/>
  <text x="200" y="314" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" font-weight="700" fill="#1d4ed8">SPI (D9-D13)</text>

  <!-- RF LINK -->
  <line x1="382" y1="222" x2="495" y2="222" stroke="#d97706" stroke-width="2.6" stroke-dasharray="7,5" marker-end="url(#arr-orange)"/>
  <rect x="401" y="182" width="84" height="32" rx="6" fill="#fef3c7" stroke="#f59e0b" stroke-width="1"/>
  <text x="443" y="196" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" font-weight="700" fill="#92400e">2.4 GHz RF</text>
  <text x="443" y="209" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10" fill="#b45309">6-byte @ 66Hz</text>

  <!-- RX NODE -->
  <rect x="484" y="56" width="452" height="316" rx="12" fill="#f0fdfa" stroke="#0d9488" stroke-width="2" stroke-dasharray="6,4"/>
  <text x="710" y="82" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="14" font-weight="700" fill="#115e59">ROBOTIC ARM NODE (RX)</text>

  <!-- nRF24L01 RX -->
  <rect x="502" y="170" width="122" height="104" rx="10" fill="#fffbeb" stroke="#d97706" stroke-width="1.8"/>
  <text x="563" y="198" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="13.5" font-weight="700" fill="#92400e">nRF24L01 (RX)</text>
  <text x="563" y="218" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11" fill="#78350f">Enhanced</text>
  <text x="563" y="233" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11" fill="#78350f">ShockBurst</text>
  <text x="563" y="253" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#b45309">3.3V + 10uF Cap</text>

  <!-- Arduino UNO -->
  <rect x="656" y="100" width="128" height="106" rx="10" fill="#ffffff" stroke="#0f766e" stroke-width="1.8"/>
  <text x="720" y="126" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="13.5" font-weight="700" fill="#0f172a">Arduino UNO</text>
  <text x="720" y="145" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11" fill="#475569">Digital Clutch FSM</text>
  <text x="720" y="162" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#64748b">20°/10° Hysteresis</text>
  <text x="720" y="178" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#64748b">400ms Guard + IIR</text>
  <text x="720" y="194" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#0f766e">Slew-Rate Clamp</text>

  <!-- PCA9685 -->
  <rect x="656" y="246" width="128" height="102" rx="10" fill="#ffffff" stroke="#0f766e" stroke-width="1.8"/>
  <text x="720" y="274" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="13.5" font-weight="700" fill="#0f172a">PCA9685</text>
  <text x="720" y="293" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11" fill="#475569">12-bit PWM Driver</text>
  <text x="720" y="310" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#64748b">16-ch @ 60 Hz</text>
  <text x="720" y="328" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" font-weight="600" fill="#0f766e">I2C Addr: 0x40</text>

  <!-- SPI Arrow RX -->
  <path d="M 624 222 L 640 222 L 640 153 L 651 153" fill="none" stroke="#0f766e" stroke-width="2" marker-end="url(#arr-green)"/>
  <text x="630" y="142" font-family="Segoe UI, Arial, sans-serif" font-size="10" font-weight="700" fill="#0f766e">SPI</text>

  <!-- I2C Arrow RX -->
  <line x1="720" y1="206" x2="720" y2="241" stroke="#0f766e" stroke-width="2" marker-end="url(#arr-green)"/>
  <text x="728" y="229" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" font-weight="700" fill="#0f766e">I2C</text>

  <!-- Actuators -->
  <rect x="812" y="100" width="110" height="132" rx="10" fill="#ffffff" stroke="#334155" stroke-width="1.8"/>
  <text x="867" y="124" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="13" font-weight="700" fill="#0f172a">Actuators</text>
  <text x="867" y="146" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#334155">CH0: SG90 Grip</text>
  <text x="867" y="166" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#334155">CH1: MG90S Alt</text>
  <text x="867" y="186" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#334155">CH3: MG90S F/B</text>
  <text x="867" y="210" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10" font-style="italic" fill="#94a3b8">CH2: Base Off</text>

  <!-- External Power -->
  <rect x="812" y="258" width="110" height="90" rx="10" fill="#fef2f2" stroke="#dc2626" stroke-width="1.8"/>
  <text x="867" y="284" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="12.5" font-weight="700" fill="#991b1b">Ext. PSU (V+)</text>
  <text x="867" y="303" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11" font-weight="600" fill="#b91c1c">5V–6V / 3A</text>
  <text x="867" y="321" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10" fill="#7f1d1d">Isolated Rail</text>
  <text x="867" y="336" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10" fill="#7f1d1d">Common GND</text>

  <!-- PWM & Power arrows -->
  <path d="M 784 282 L 798 282 L 798 166 L 807 166" fill="none" stroke="#0f766e" stroke-width="2" marker-end="url(#arr-green)"/>
  <line x1="812" y1="312" x2="789" y2="312" stroke="#dc2626" stroke-width="2" marker-end="url(#arr-red)"/>
</svg>
"""
    write_svg("system_architecture.svg", svg)


def generate_fsm_diagram():
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 430" width="880" height="430">
  <defs>
    <marker id="arr-dark" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#334155"/>
    </marker>
    <marker id="arr-amber" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#d97706"/>
    </marker>
    <marker id="arr-blue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#2563eb"/>
    </marker>
    <marker id="arr-teal" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#0d9488"/>
    </marker>
  </defs>

  <rect width="880" height="430" rx="14" fill="#f8fafc" stroke="#e2e8f0" stroke-width="1.5"/>
  <text x="440" y="34" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="18" font-weight="700" fill="#0f172a">Digital Clutch FSM — Mutual Exclusion, Hysteresis &amp; Position Memory</text>

  <!-- State 3: Gripper -->
  <rect x="305" y="54" width="270" height="78" rx="12" fill="#fffbeb" stroke="#d97706" stroke-width="2.2"/>
  <text x="440" y="80" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="14" font-weight="700" fill="#92400e">STATE 3: GRIPPER (CH0 — SG90)</text>
  <text x="440" y="100" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" fill="#78350f">Priority 1 | Clamp: ±0.6°/cycle (~40°/s)</text>
  <text x="440" y="118" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11" fill="#b45309">Limits: [20°, 160°] | Pitch &amp; Roll ignored</text>

  <!-- State 0: Standby -->
  <rect x="295" y="190" width="290" height="84" rx="12" fill="#eff6ff" stroke="#1e40af" stroke-width="2.4"/>
  <text x="440" y="218" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="14.5" font-weight="700" fill="#1e3a8a">STATE 0: STANDBY (axaActiva = 0)</text>
  <text x="440" y="238" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" fill="#1e40af">All targets memorized (no snap-back to 90°)</text>
  <text x="440" y="257" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" font-weight="600" fill="#334155">Non-blocking Guard: millis() − t_rel &gt; 400 ms</text>

  <!-- State 1: Altitude -->
  <rect x="44" y="318" width="290" height="78" rx="12" fill="#f0f9ff" stroke="#2563eb" stroke-width="2.2"/>
  <text x="189" y="344" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="14" font-weight="700" fill="#1d4ed8">STATE 1: ALTITUDE (CH1 — MG90S)</text>
  <text x="189" y="364" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" fill="#1e40af">Priority 2 | Clamp: ±0.4°/cycle (~26.7°/s)</text>
  <text x="189" y="382" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11" fill="#3b82f6">Limits: [10°, 170°] | Yaw &amp; Roll ignored</text>

  <!-- State 2: Forward/Back -->
  <rect x="546" y="318" width="290" height="78" rx="12" fill="#f0fdfa" stroke="#0d9488" stroke-width="2.2"/>
  <text x="691" y="344" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="14" font-weight="700" fill="#0f766e">STATE 2: FWD/BACK (CH3 — MG90S)</text>
  <text x="691" y="364" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" fill="#115e59">Priority 3 | Clamp: ±0.4°/cycle (~26.7°/s)</text>
  <text x="691" y="382" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11" fill="#0d9488">Limits: [10°, 170°] | Yaw &amp; Pitch ignored</text>

  <!-- Arrows State 0 <-> State 3 -->
  <line x1="412" y1="190" x2="412" y2="137" stroke="#d97706" stroke-width="2" marker-end="url(#arr-amber)"/>
  <text x="398" y="159" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="11" font-weight="700" fill="#b45309">|Yaw| &gt; 20°</text>
  <text x="398" y="174" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#92400e">&amp; Δt &gt; 400ms</text>

  <line x1="468" y1="132" x2="468" y2="185" stroke="#334155" stroke-width="2" marker-end="url(#arr-dark)"/>
  <text x="480" y="159" font-family="Segoe UI, Arial, sans-serif" font-size="11" font-weight="700" fill="#334155">|Yaw| &lt; 10°</text>
  <text x="480" y="174" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#64748b">t_rel = millis()</text>

  <!-- Arrows State 0 <-> State 1 -->
  <path d="M 295 236 Q 185 244 176 313" fill="none" stroke="#2563eb" stroke-width="2" marker-end="url(#arr-blue)"/>
  <text x="174" y="256" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="11" font-weight="700" fill="#1d4ed8">|Pitch| &gt; 20°</text>
  <text x="174" y="271" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#3b82f6">&amp; Δt &gt; 400ms</text>

  <path d="M 224 318 Q 254 274 300 264" fill="none" stroke="#334155" stroke-width="2" marker-end="url(#arr-dark)"/>
  <text x="275" y="298" font-family="Segoe UI, Arial, sans-serif" font-size="11" font-weight="700" fill="#334155">|Pitch| &lt; 10°</text>

  <!-- Arrows State 0 <-> State 2 -->
  <path d="M 585 236 Q 695 244 704 313" fill="none" stroke="#0d9488" stroke-width="2" marker-end="url(#arr-teal)"/>
  <text x="706" y="256" font-family="Segoe UI, Arial, sans-serif" font-size="11" font-weight="700" fill="#0f766e">|Roll| &gt; 20°</text>
  <text x="706" y="271" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#0d9488">&amp; Δt &gt; 400ms</text>

  <path d="M 656 318 Q 626 274 580 264" fill="none" stroke="#334155" stroke-width="2" marker-end="url(#arr-dark)"/>
  <text x="605" y="298" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="11" font-weight="700" fill="#334155">|Roll| &lt; 10°</text>

  <text x="440" y="416" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11" font-style="italic" fill="#64748b">No direct transitions between States 1, 2, and 3 (strict mutual exclusion). Servo 2 (Base) is disabled.</text>
</svg>
"""
    write_svg("fsm_digital_clutch.svg", svg)


def polyline_points(xs, ys, x_min, x_max, y_min, y_max, px0, py0, pw, ph):
    pts = []
    for x, y in zip(xs, ys):
        px = px0 + (x - x_min) / (x_max - x_min) * pw
        py = py0 + ph - (y - y_min) / (y_max - y_min) * ph
        pts.append(f"{px:.1f},{py:.1f}")
    return " ".join(pts)


def generate_step_response():
    dt = 0.015
    alpha = 0.05
    clamp_step = 0.4
    steps = int(3.0 / dt) + 1

    ts = [i * dt for i in range(steps)]
    raw, iir_only, clamp_iir = [], [], []
    vel_iir, vel_clamp = [], []

    y_iir = 90.0
    t_clamp = 90.0
    y_clamp = 90.0

    for t in ts:
        target = 90.0 if t < 0.30 else 145.0
        raw.append(target)

        prev_iir = y_iir
        y_iir += alpha * (target - y_iir)
        iir_only.append(y_iir)
        vel_iir.append((y_iir - prev_iir) / dt)

        prev_clamp = y_clamp
        err = target - t_clamp
        step_inc = max(-clamp_step, min(clamp_step, err))
        t_clamp += step_inc
        y_clamp += alpha * (t_clamp - y_clamp)
        clamp_iir.append(y_clamp)
        vel_clamp.append((y_clamp - prev_clamp) / dt)

    p_raw = polyline_points(ts, raw, 0, 3.0, 85, 152, 74, 56, 760, 150)
    p_iir = polyline_points(ts, iir_only, 0, 3.0, 85, 152, 74, 56, 760, 150)
    p_clm = polyline_points(ts, clamp_iir, 0, 3.0, 85, 152, 74, 56, 760, 150)

    v_iir = polyline_points(ts, vel_iir, 0, 3.0, 0, 200, 74, 246, 760, 130)
    v_clm = polyline_points(ts, vel_clamp, 0, 3.0, 0, 200, 74, 246, 760, 130)
    lim_y = 246 + 130 - (26.67 / 200.0) * 130

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 420" width="880" height="420">
  <rect width="880" height="420" rx="14" fill="#f8fafc" stroke="#e2e8f0" stroke-width="1.5"/>
  <text x="440" y="32" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="17" font-weight="700" fill="#0f172a">Dynamic Response to a +55° Step Command (90° → 145°, Ts = 15 ms)</text>

  <!-- Top Plot: Angle -->
  <rect x="74" y="56" width="760" height="150" fill="#ffffff" stroke="#cbd5e1" stroke-width="1"/>
  <line x1="74" y1="106" x2="834" y2="106" stroke="#f1f5f9" stroke-width="1"/>
  <line x1="74" y1="156" x2="834" y2="156" stroke="#f1f5f9" stroke-width="1"/>
  <text x="64" y="64" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#64748b">150°</text>
  <text x="64" y="114" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#64748b">120°</text>
  <text x="64" y="196" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#64748b">90°</text>
  <text x="22" y="132" text-anchor="middle" transform="rotate(-90 22 132)" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" font-weight="600" fill="#334155">Angle [deg]</text>

  <polyline points="{p_raw}" fill="none" stroke="#dc2626" stroke-width="2" stroke-dasharray="6,4"/>
  <polyline points="{p_iir}" fill="none" stroke="#2563eb" stroke-width="2.4"/>
  <polyline points="{p_clm}" fill="none" stroke="#0d9488" stroke-width="2.8"/>

  <!-- Legend Top -->
  <rect x="520" y="128" width="300" height="68" rx="8" fill="#ffffff" fill-opacity="0.92" stroke="#cbd5e1"/>
  <line x1="534" y1="146" x2="562" y2="146" stroke="#dc2626" stroke-width="2" stroke-dasharray="5,3"/>
  <text x="570" y="150" font-family="Segoe UI, Arial, sans-serif" font-size="11" fill="#334155">Raw 1:1 Step (Max mechanical shock)</text>
  <line x1="534" y1="165" x2="562" y2="165" stroke="#2563eb" stroke-width="2.4"/>
  <text x="570" y="169" font-family="Segoe UI, Arial, sans-serif" font-size="11" fill="#334155">IIR Low-Pass Only (α = 0.05)</text>
  <line x1="534" y1="184" x2="562" y2="184" stroke="#0d9488" stroke-width="2.8"/>
  <text x="570" y="188" font-family="Segoe UI, Arial, sans-serif" font-size="11" font-weight="600" fill="#0f766e">Clamping (±0.4°/cycle) + IIR (V6 Final)</text>

  <!-- Bottom Plot: Velocity -->
  <rect x="74" y="246" width="760" height="130" fill="#ffffff" stroke="#cbd5e1" stroke-width="1"/>
  <line x1="74" y1="{lim_y:.1f}" x2="834" y2="{lim_y:.1f}" stroke="#d97706" stroke-width="1.5" stroke-dasharray="4,4"/>
  <text x="64" y="254" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#64748b">200</text>
  <text x="64" y="314" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#64748b">100</text>
  <text x="64" y="376" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#64748b">0</text>
  <text x="22" y="312" text-anchor="middle" transform="rotate(-90 22 312)" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" font-weight="600" fill="#334155">Velocity [°/s]</text>

  <polyline points="{v_iir}" fill="none" stroke="#2563eb" stroke-width="2.2"/>
  <polyline points="{v_clm}" fill="none" stroke="#0d9488" stroke-width="2.8"/>
  <text x="826" y="{lim_y - 6:.1f}" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" font-weight="600" fill="#b45309">Theoretical Clamp Ceiling (0.4° / 15 ms ≈ 26.7°/s)</text>

  <!-- X axis labels -->
  <text x="74" y="396" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#64748b">0.0s</text>
  <text x="327" y="396" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#64748b">1.0s</text>
  <text x="580" y="396" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#64748b">2.0s</text>
  <text x="834" y="396" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#64748b">3.0s</text>
  <text x="454" y="412" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" font-weight="600" fill="#334155">Time [s]</text>
</svg>
"""
    write_svg("step_response_iir_clamp.svg", svg)


def generate_pick_and_place_trace():
    dt = 0.015
    alpha = 0.05
    mult = 0.015
    steps = int(9.0 / dt) + 1

    ts = [i * dt for i in range(steps)]
    s0_t, s1_t, s3_t = 90.0, 90.0, 90.0
    s0_c, s1_c, s3_c = 90.0, 90.0, 90.0
    state = 0
    t_rel = -1.0

    s0_hist, s1_hist, s3_hist, st_hist = [], [], [], []
    guard_windows = []
    in_guard = False
    g_start = 0.0

    for t in ts:
        # Synthetic operator hand gestures matching a real Pick-and-Place cycle
        yaw = 0.0
        pitch = 0.0
        roll = 0.0
        if 0.5 <= t < 2.0:
            yaw = 35.0
            pitch = 14.0  # Parasitic tilt ignored
        elif 2.6 <= t < 4.5:
            pitch = 35.0
            if 3.0 <= t < 4.2:
                yaw = -25.0  # Severe parasitic wrist twist ignored while lifting!
        elif 5.1 <= t < 6.8:
            roll = 32.0
        elif 7.4 <= t < 8.6:
            yaw = -35.0

        # Exact V6 FSM logic
        if state == 0 and (t - t_rel > 0.400):
            if abs(yaw) > 20:
                state = 3
            elif abs(pitch) > 20:
                state = 1
            elif abs(roll) > 20:
                state = 2

        if state == 1:
            if abs(pitch) < 10:
                state = 0
                t_rel = t
            else:
                s1_t += max(-0.4, min(0.4, pitch * mult))
        elif state == 2:
            if abs(roll) < 10:
                state = 0
                t_rel = t
            else:
                s3_t += max(-0.4, min(0.4, roll * mult))
        elif state == 3:
            if abs(yaw) < 10:
                state = 0
                t_rel = t
            else:
                s0_t += max(-0.6, min(0.6, yaw * mult))

        s1_t = max(10.0, min(170.0, s1_t))
        s3_t = max(10.0, min(170.0, s3_t))
        s0_t = max(20.0, min(160.0, s0_t))

        s1_c += alpha * (s1_t - s1_c)
        s3_c += alpha * (s3_t - s3_c)
        s0_c += alpha * (s0_t - s0_c)

        s0_hist.append(s0_c)
        s1_hist.append(s1_c)
        s3_hist.append(s3_c)
        st_hist.append(state)

        guard_now = (state == 0 and t_rel > 0 and (t - t_rel) <= 0.400)
        if guard_now and not in_guard:
            in_guard = True
            g_start = t
        elif not guard_now and in_guard:
            in_guard = False
            guard_windows.append((g_start, t))

    p_s0 = polyline_points(ts, s0_hist, 0, 9.0, 80, 165, 74, 56, 760, 175)
    p_s1 = polyline_points(ts, s1_hist, 0, 9.0, 80, 165, 74, 56, 760, 175)
    p_s3 = polyline_points(ts, s3_hist, 0, 9.0, 80, 165, 74, 56, 760, 175)
    p_st = polyline_points(ts, st_hist, 0, 9.0, -0.3, 3.3, 74, 260, 760, 108)

    guard_rects = ""
    for gs, ge in guard_windows:
        x1 = 74 + (gs / 9.0) * 760
        w = max(2.0, ((ge - gs) / 9.0) * 760)
        guard_rects += f'<rect x="{x1:.1f}" y="56" width="{w:.1f}" height="175" fill="#cbd5e1" fill-opacity="0.45"/>\n'
        guard_rects += f'<rect x="{x1:.1f}" y="260" width="{w:.1f}" height="108" fill="#cbd5e1" fill-opacity="0.45"/>\n'

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 415" width="880" height="415">
  <rect width="880" height="415" rx="14" fill="#f8fafc" stroke="#e2e8f0" stroke-width="1.5"/>
  <text x="440" y="32" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="17" font-weight="700" fill="#0f172a">Simulated Pick-and-Place Cycle (Digital Clutch + 400 ms Guard Windows)</text>

  <!-- Top Plot -->
  <rect x="74" y="56" width="760" height="175" fill="#ffffff" stroke="#cbd5e1" stroke-width="1"/>
  {guard_rects}
  <text x="64" y="68" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#64748b">160°</text>
  <text x="64" y="130" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#64748b">130°</text>
  <text x="64" y="212" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#64748b">90°</text>
  <text x="22" y="144" text-anchor="middle" transform="rotate(-90 22 144)" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" font-weight="600" fill="#334155">Servo Angle [°]</text>

  <polyline points="{p_s0}" fill="none" stroke="#d97706" stroke-width="2.6"/>
  <polyline points="{p_s1}" fill="none" stroke="#2563eb" stroke-width="2.4"/>
  <polyline points="{p_s3}" fill="none" stroke="#0d9488" stroke-width="2.4"/>

  <!-- Callout: Gripper locked -->
  <rect x="330" y="64" width="235" height="34" rx="6" fill="#fffbeb" stroke="#d97706" stroke-width="1.2"/>
  <text x="447" y="79" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" font-weight="700" fill="#92400e">Gripper locked via position memory</text>
  <text x="447" y="92" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10" fill="#b45309">(ignores parasitic Yaw = -25° during lift!)</text>

  <!-- Legend -->
  <rect x="615" y="160" width="208" height="62" rx="7" fill="#ffffff" fill-opacity="0.92" stroke="#cbd5e1"/>
  <line x1="627" y1="176" x2="652" y2="176" stroke="#d97706" stroke-width="2.6"/>
  <text x="660" y="180" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#334155">Servo 0 — Gripper (Yaw)</text>
  <line x1="627" y1="193" x2="652" y2="193" stroke="#2563eb" stroke-width="2.4"/>
  <text x="660" y="197" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#334155">Servo 1 — Altitude (Pitch)</text>
  <line x1="627" y1="210" x2="652" y2="210" stroke="#0d9488" stroke-width="2.4"/>
  <text x="660" y="214" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#334155">Servo 3 — Fwd/Back (Roll)</text>

  <!-- Bottom Plot: FSM State -->
  <rect x="74" y="260" width="760" height="108" fill="#ffffff" stroke="#cbd5e1" stroke-width="1"/>
  <text x="64" y="274" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="10" fill="#64748b">3: Grip</text>
  <text x="64" y="303" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="10" fill="#64748b">2: F/B</text>
  <text x="64" y="332" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="10" fill="#64748b">1: Alt</text>
  <text x="64" y="362" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="10" fill="#64748b">0: Idle</text>
  <polyline points="{p_st}" fill="none" stroke="#1e293b" stroke-width="2.2"/>

  <!-- X axis -->
  <text x="74" y="388" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#64748b">0s</text>
  <text x="243" y="388" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#64748b">2s</text>
  <text x="412" y="388" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#64748b">4s</text>
  <text x="581" y="388" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#64748b">6s</text>
  <text x="750" y="388" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" fill="#64748b">8s</text>
  <text x="454" y="406" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" font-weight="600" fill="#334155">Time [s]  (Shaded bands = mandatory 400 ms non-blocking transition guards)</text>
</svg>
"""
    write_svg("pick_and_place_trace.svg", svg)


if __name__ == "__main__":
    generate_system_architecture()
    generate_fsm_diagram()
    generate_step_response()
    generate_pick_and_place_trace()
