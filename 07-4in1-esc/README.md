# 07 · 4-in-1 Brushless ESC (AM32, 30.5 × 30.5 mm)

🇮🇷 [فارسی](README.fa.md) · 📐 [Design notes](docs/DESIGN.md) · 🧪 [Test plan](docs/TEST_PLAN.md) · 📄 [Schematic](docs/schematic.pdf)

![render](images/render-iso.png)

**Level 7 / 10** · 6-layer, double-sided assembly · 4 × STM32G071 + 4 × FD6288Q + 24 × BSZ040N06LS5 · 50 × 50 mm, 30.5 mm M3 pattern

A four-motor electronic speed controller for 2S–6S drones, the board that sits directly under the
flight controller of project 06. Each motor has its own STM32G071 running the open-source **AM32**
firmware (target group `HARDWARE_GROUP_G0_A`), its own three-phase gate driver and six 60 V MOSFETs
in three half-bridges. The four channels share a 10 V gate-drive buck, a 3.3 V LDO, one low-side
current shunt with an INA180 amplifier, the battery pads and an 8-pin JST-SH connector to the FC
(VBAT, GND, current, telemetry, M1–M4 signals).

## What you learn
- **Power-stage layout**: half-bridge loops, why the high- and low-side FETs are stacked on opposite
  sides of the board, and where the copper (and the heat) of a 30 A phase actually flows
- **A 6-layer stack-up for power**: In1 = solid GND, In2 = solid VBAT, In3/In4 = signals with GND
  fill — the battery current reaches every FET through a plane, not through tracks
- **Gate drive**: bootstrap supply (diode + cap per phase), dead time, why the bootstrap cap sits
  between the driver's VB and VS pins, and what removing the gate resistors costs
- **Sensorless BLDC control hardware**: back-EMF dividers and the virtual-neutral network that feed
  the MCU comparator — and why they now sit *at the phase node*, not at the MCU
- **Designing one channel and rotating it four times** (4-fold rotational symmetry), so all four
  motors see identical layout and identical behaviour
- **Honest current rating**: conduction loss, via current, shunt loss — why this board is a 30 A
  continuous / 45 A burst ESC and not the "60 A" printed on many retail boards
- Routing 128 nets in ~25 × 36 mm per channel with a negotiated-congestion router, and the
  **placement changes that made it routable** (documented step by step in the design notes)

| Spec | Value |
|---|---|
| Input | 2S–6S LiPo (6–25.2 V), 60 V MOSFETs, battery pads 5.5 × 5.5 mm (corner), 1210 bulk caps per channel |
| Per channel | STM32G071KBU6 (64 MHz M0+, QFN-32) · FD6288Q 3-phase driver (200 ns dead time) · 6 × BSZ040N06LS5 (60 V, 4 mΩ, 3.3 × 3.3 mm) |
| Gate supply | LMR33610 buck → 10.1 V (UVLO 6.0 V), bootstrap 1N4148WS + 1 µF per phase |
| Logic supply | HT7533 LDO 3.3 V (from 10 V) |
| Sensing | BEMF 20 k / 2.2 k (÷10.1) per phase · virtual neutral 3 × 20 k / 750 Ω · VBAT ÷11 · current 2 × 0.5 mΩ shunt + INA180A3 (25 mV/A, 132 A full scale) |
| FC interface | JST-SH 8-pin: VBAT, GND, CURR, TLM (shared UART TX via 1 k per MCU), M1–M4 signal (DShot / PWM) |
| Rating (honest) | **30 A continuous / 45 A for 10 s per motor** with airflow (see Design notes §8) |
| Board | 50 × 50 mm, 6 layers, 186 parts (92 top / 94 bottom), 661 vias, 0.15/0.15 mm signal rules, 0.4/0.2 mm vias |
| Checks | ERC 0 · DRC 0 errors, 0 warnings · unconnected 0 · schematic parity 0 · all parts have 3D models |

| Top | Bottom |
|---|---|
| ![top](images/render-top.png) | ![bottom](images/render-bottom.png) |

![copper](images/pcb-copper.png)

Files: KiCad project in [`hardware/`](hardware), Gerbers/drill/BOM/placement and a full board STEP in
[`fabrication/`](fabrication).

> Status: **v1.0, design-checked, not yet built.** Before ordering: verify the BSZ040N06LS5 land
> pattern against the Infineon TSDSON-8 drawing (the footprint is the TI NexFET VSON 3.3 × 3.3 one,
> which matches pin-for-pin but should be checked), confirm stock of all parts, and read §9 of the
> design notes (known limitations).
