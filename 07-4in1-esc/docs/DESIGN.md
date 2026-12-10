# 07 · 4-in-1 ESC — Design Notes

## 1. Block diagram

```
 BAT+ pad (J2) ──┬── In2 VBAT plane ──┬── 4 × [ 3 half-bridges (6 × BSZ040N06LS5) ] ── 12 motor pads
                 │                    ├── LMR33610 buck (U2, L1) ── +10V ──┬── 4 × FD6288Q VCC
                 │                    │                                     └── HT7533 LDO (U3) ── +3V3 ── 4 × STM32G071, INA180
                 │                    └── 10k/1k ── VBAT_SNS ── 4 × MCU PA6 + FC connector
 BAT- pad (J3) ── 2 × 0.5 mΩ shunt (R1, R2) ── GND planes        INA180A3 (U1) ── CURR ── FC connector

 one channel (×4, rotated 0/90/180/270°):
   FC signal ──220 Ω── PB4 (TIM3 CH1)        ┌──────── FD6288Q ────────┐
   STM32G071 ── PA10/PB1, PA9/PB0, PA8/PA7 ──┤ HIN1-3 / LIN1-3         │── HO/LO ── gates of 6 FETs
              PB7/PB3/PA2 ◄── BEMF A/B/C ────┤ VB/VS + 1 µF + 1N4148WS │── VS = phase node
              PA3 (COMP2 INP) ◄── neutral    └─────────────────────────┘
              PA6 ◄── VBAT_SNS   PB6 ──1 k── TLM (shared)   SWD pads PA13/PA14 + NRST
```

## 2. Mechanics
- **30.5 × 30.5 mm M3 pattern**, the same stack as the flight controller (project 06). The board is
  50 × 50 mm: the stack holes are fixed, the board grows outwards to the arms.
- **Motor pads on the edges, one edge per motor** (M1 left, M2 bottom, M3 right, M4 top): each
  motor's three wires arrive from its own arm and never cross the board.
- **Battery pads in two corners** (BAT+ bottom-left, BAT- bottom-right), sized for 12–14 AWG.
- The **FC connector sits in the centre** of the top side, directly under the FC's ESC connector.

## 3. Stack-up (6 layers)
| Layer | Use |
|---|---|
| F.Cu | high-side FETs, drivers, MCUs, bootstrap parts, phase / VBAT pours |
| In1 | **solid GND** (no tracks) — return path for everything |
| In2 | **solid VBAT** — the battery current reaches every high-side drain through this plane |
| In3 | signals + GND fill |
| In4 | signals + GND fill |
| B.Cu | low-side FETs, BEMF/neutral dividers, regulators, shunts, phase / GND pours |

Why 6 layers? Four channels of 30 A on 50 × 50 mm need **two full planes for the power**
(VBAT and GND) *and* two signal layers for ~130 nets of control wiring. With 4 layers the power
would have to share layers with the signals and every signal track would cut a power plane.

## 4. Power stage
- Each phase is a half-bridge: **high-side FET on the top, low-side FET directly under it on the
  bottom**. The switching loop (VBAT → high-side drain → phase → low-side → GND → back to VBAT) is
  then a few millimetres long *vertically* through the board, instead of a loop across the board.
- Phase node: the high-side source pins (top) and the low-side drain tab (bottom) are tied by a
  **4 × 3 array of 0.8/0.4 mm vias** under the motor pad, plus phase pours on both outer layers.
- VBAT: the high-side drains sit in a VBAT pour on the top; that pour is fed from the In2 plane by
  10 vias per channel (fence vias between FETs and driver, vias in the gaps between FET pairs and at
  the bulk capacitors). GND: low-side sources sit in a GND strip on the bottom, stitched to In1.
- Two 1210 bulk capacitors per channel at the ends of the FET column keep the high-frequency loop
  local; the battery leads + a low-ESR capacitor at the battery pads supply the average current.

## 5. Gate drive
- **FD6288Q**: 3 high-side + 3 low-side outputs, 250 V bootstrap, ≈1.5 A source / 1.8 A sink,
  built-in 200 ns dead time, *no internal bootstrap diodes* → one 1N4148WS + one 1 µF per phase.
- **Bootstrap cap placement**: the three caps sit on the top, right next to the driver's VB/VS pins
  (two columns of 0402s left of the driver). The VB–VS loop is ~2 mm. The VS pin is then routed to
  the low-side drain tab of its phase (Kelvin-like: the gate reference is taken at the FET, not at
  the motor pad).
- Bootstrap droop per switching cycle: \(\Delta V = Q_g / C = 37\,\text{nC} / 1\,\mu\text{F} \approx 37\,\text{mV}\)
  (≈ 80 mV with the X5R DC-bias derating of a 0402 at 10 V) — negligible against the 10 V rail.
- Gate-drive power for the whole board:
  \(P = 4 \cdot 6 \cdot Q_g V_g f = 24 \cdot 37\,\text{nC} \cdot 10\,\text{V} \cdot 48\,\text{kHz} \approx 0.43\,\text{W}\),
  i.e. ≈ 43 mA from the 10 V rail — why a small buck, not an LDO, makes the 10 V.
- **No discrete gate resistors (design decision, v1.0).** The first layout had a 4.7 Ω resistor per
  gate (24 resistors). They sat under the driver, where no via can go, and made the channel
  unroutable. They were removed: the driver's own output impedance (≈ 6 Ω source / 5 Ω sink) plus the
  FET's internal gate resistance set the switching speed, which is what most compact 4-in-1 ESCs
  do. Cost: faster edges → more ringing and EMI. If ringing on the phase node is a problem in test,
  v1.1 must add 0402 gate resistors **at the FET gate**, in the gaps between the FET pairs.

## 6. Sensing
- **Back-EMF**: each phase → 20 k / 2.2 k → ratio 0.0991; at 25.2 V the comparator sees 2.5 V
  (below the 3.3 V supply). AM32 compares each BEMF against the virtual neutral with the G071's
  internal comparator.
- **Virtual neutral**: 3 × 20 k from the phases to one node + 750 Ω to GND → ratio
  \(750 / (750 + 20\,\text{k}/3) = 0.101\), equal to the BEMF ratio, so the comparator sees zero
  crossings at the right moment.
- **Placement lesson**: the 20 k resistors sit *at the phase node* (bottom side, in the gaps between
  the FET pairs, each with a short stub into the phase pour), and only the divided, low-voltage
  signal travels to the MCU. The first layout put them under the MCU, which forced three 25 V phase
  branches through the densest part of the board.
- **Current**: 2 × 0.5 mΩ 2512 shunts in parallel in BAT- (0.25 mΩ) → INA180A3 (gain 100) →
  25 mV/A → 132 A full scale at 3.3 V. Shunt loss \(I^2 R = 120^2 \cdot 0.25\,\text{m}\Omega = 3.6\,\text{W}\)
  at full load (0.9 W at a 60 A cruise). The INA input is Kelvin-routed to the shunt pads.
- **VBAT**: 10 k / 1 k → full scale 36.3 V, shared by the four MCUs and the FC.

## 7. MCU and AM32 pin map
AM32's `HARDWARE_GROUP_G0_A` (checked against AM32 `targets.h`):

| Function | G071 pin | Notes |
|---|---|---|
| Signal in | PB4 (TIM3 CH1) | 220 Ω series from the FC connector |
| A high / low | PA10 / PB1 | FD6288 HIN1 / LIN1 (active high) |
| B high / low | PA9 / PB0 | HIN2 / LIN2 |
| C high / low | PA8 / PA7 | HIN3 / LIN3 |
| BEMF A / B / C | PB7 / PB3 / PA2 | comparator inputs |
| Neutral | PA3 | COMP2 INP |
| VBAT | PA6 | ADC |
| Telemetry | PB6 (USART1 TX) | 1 k per MCU onto the shared TLM line |
| SWD | PA13 / PA14 + NRST | test pads on the bottom (flash AM32 bootloader once) |

Use an AM32 G071 target built for this group (e.g. a generic `G071_..._A` target); motor
direction and phase order are set in the AM32 configurator, so the physical A/B/C order on the
pads does not matter (in v1.0 the A and C FET pairs were swapped in placement to un-cross the
driver outputs — see §9).

## 8. Current rating — the honest numbers
Conduction loss per motor (two FETs conduct at a time, \(R_{DS(on)}\) hot ≈ 6 mΩ):
\(P = I^2 \cdot 2R\):

| Motor current | Loss per motor |
|---|---|
| 20 A | 4.8 W |
| 35 A | 14.7 W |
| 45 A | 24.3 W |

Six 3.3 × 3.3 mm FETs with copper pours can shed roughly 5–8 W per motor in prop-wash airflow
without getting near 125 °C. Add switching loss and the VBAT via current (10 × 0.4 mm vias per
channel ≈ 25–30 A for a ~20 °C rise) and the honest rating is **30 A continuous, 45 A for ~10 s**
per motor. Higher ratings need 5 × 6 mm FETs, thicker copper (2 oz outer) or more board area.

## 9. How the layout was made routable (what failed first)
This channel is the densest thing in the masterclass: two QFNs with 0.5 mm pitch, 6 FETs and ~35
nets in about 25 × 36 mm. The routing went through several dead ends; each fix is a general lesson:

1. **Vias under a QFN are impossible** → the 24 gate resistors under the driver could not be
   connected. Fix: remove them (§5) and move the driver 2.5 mm towards the board centre.
2. **Supporting parts must sit where their pins can escape.** The bootstrap caps under the driver
   blocked the LO outputs; they moved to the top, beside the VB/VS pins. The driver decoupling caps
   moved to the right of the VCC pin and became 0402 (courtyards).
3. **Pin order must match the target order.** The driver's HO outputs come out top-to-bottom as
   C, B, A, but the FET pairs were A, B, C — every gate trace crossed the other two. Swapping the
   A and C FET pairs (with their phase pours, vias and dividers) removed the crossings.
4. **High-voltage branches should be short.** BEMF / neutral dividers moved from under the MCU to
   the phase nodes (§6).
5. **One channel, rotated.** Channel M1 was routed inside its 90° wedge with obstacles taken from
   all four rotations, then copied to M2–M4 by rotation — identical layout, one quarter of the work.
6. **Custom pad shapes**: the FET drain tab and the SOT-89 tab are custom (polygon) pads; a router
   that only sees their anchor rectangle routes through them. Their real polygons are extracted from
   KiCad and used as keep-outs.

## 10. Before ordering / known limitations
- Verify the **BSZ040N06LS5 land pattern** (Infineon PG-TSDSON-8) against the TI VSON-8 NexFET
  footprint used here.
- No discrete gate resistors (§5) — check the phase-node ringing in the test plan.
- The phase current in the stacked-FET column flows through vias; 1 oz outer copper is assumed.
  2 oz outer copper (JLC option) adds margin.
- Silkscreen/reference designators are on the fab layer (board too dense for readable silk);
  use the assembly PDF.
- Conformal coating is recommended for a drone ESC.
