# 07 · 4-in-1 ESC — Bring-up & Test Plan

Work on a current-limited bench supply until step 6. Never connect a LiPo to a board that has not
passed steps 1–5. Wear eye protection when motors run; props **off** until step 9.

| # | Step | Pass criteria |
|---|---|---|
| 1 | Visual + continuity: BAT+ ↔ BAT-, VBAT ↔ GND, +10V ↔ GND, +3V3 ↔ GND, each phase pad ↔ BAT+/BAT- | no short (> 1 kΩ; phase pads read the 20 k + 2.2 k divider to GND) |
| 2 | 12 V, 100 mA limit on BAT pads | current < 60 mA, +10V = 10.0–10.2 V, +3V3 = 3.25–3.35 V |
| 3 | Ramp supply 5 → 7 V | 10 V buck starts at ≈ 6.0 V (UVLO) |
| 4 | Flash the AM32 bootloader on each MCU through its SWD pads (PA13/PA14/NRST), then AM32 `G071 …_A` firmware via the signal pin | each MCU enumerates in the AM32 configurator through the FC passthrough |
| 5 | Static checks per channel in the configurator: VBAT reading vs. meter | error < 2 % |
| 6 | 16 V, 1 A limit, motor connected, no prop, low throttle | motor spins smoothly in both directions, current < 0.5 A |
| 7 | **Phase-node ringing** (no gate resistors): scope a phase pad with the probe spring tip, 20 V/div | overshoot above VBAT < 10 V; if larger see DESIGN §5 |
| 8 | Bootstrap: scope VB − VS of one phase at 10 % and 95 % throttle | > 8.5 V at 95 % duty |
| 9 | Prop on, 4S/6S LiPo, thrust stand: 10 s at 30 A per motor | FET case < 100 °C (thermocouple on Q*), no desync |
| 10 | Current sense: compare CURR (25 mV/A) with a clamp meter at 10/20/40 A total | error < 5 % after offset calibration |
| 11 | Telemetry: enable ESC telemetry in the FC firmware | RPM, voltage, current, temperature arrive from all four ESCs |
| 12 | Burst: 45 A for 5 s per motor with airflow | no thermal shutdown, no damage, FET < 125 °C |

## AM32 notes
- Hardware group `HARDWARE_GROUP_G0_A` (G071, FD6288 active-high inputs, COMP2 on PA3 neutral).
- Set motor direction and phase order in the configurator; physical A/B/C pad order is irrelevant.
- Start with `variable PWM` on, `complementary PWM` on, timing 15°, startup power low; raise after
  step 9 is stable.
- Dead time is fixed in hardware (200 ns in the FD6288Q), the firmware dead time can stay at its
  default minimum for this group.
