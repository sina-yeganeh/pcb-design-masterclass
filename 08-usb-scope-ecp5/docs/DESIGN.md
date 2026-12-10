# 08 · USB Oscilloscope — Design Notes

## 1. Block diagram
```
 BNC ─ K1 AC/DC ─┬─ 909k ∥ trim ─┬─ K2 ─ 1k ─┬─ ADA4817 ×1 ─ 499 ─┬─ ADA4817 (−G) ─ 33Ω/47p ─ AD9283 ─ D0..7 ─┐
 (×2)   100n     │               │  ×1/÷10   clamps ±4V           Rf 499 / 2.49k (TS5A3159)   ENC ◄──────┐   │
                 └─ (×1 path) ───┴─ 100k ∥ 18p                    +IN ◄─ MCP4728 offset (I²C)          │   │
                                                                                                        │   ▼
 USB-C ─ USBLC6 ─ FT2232H ─ port A: FT245 FIFO (8 data + RXF/TXE/RD/WR/SIWU) ─────────────────► ECP5 LFE5U-25F
                          └ port B: MPSSE JTAG (TCK/TDI/TDO/TMS) ──────────────────────────────►   PLL 25→100 MHz
 25 MHz osc ────────────────────────────────────────────────────────────────────────────────►   W25Q32 SPI flash
 USB 5 V ─┬─ TLV62569 → 1.1 V core   ─┬─ TLV70025 → 2.5 V VCCAUX        relays, LEDs, probe-comp 1 kHz, trig out
          ├─ TLV62569 → 3.3 V I/O    ─┘
          ├─ LP5907 → 3.0 V ADC
          └─ LM27762 → ±4.0 V analog
```

## 2. Board plan
- **Analog at the top edge** (both BNCs, relays, attenuators, op-amps), the two ADCs right above the
  FPGA's bank 0, **the FPGA in the middle**, the FT2232H and USB-C on the right edge, the bucks and
  the configuration flash below the FPGA. Every high-speed path (ADC → FPGA, FPGA → FT2232H) is
  10–20 mm long and never crosses the analog area.
- Channel 2 is the mirror of channel 1 about the board's centre line, so both see the same layout.

## 3. Stack-up (6 layers)
| Layer | Use |
|---|---|
| F.Cu | parts, BGA escape (outer two rings), short signals, GND fill |
| In1 | **solid GND** |
| In2 | signals (most of the long routing) |
| In3 | **+3.3 V plane with a +1.1 V island** (core) |
| In4 | **solid GND** |
| B.Cu | signals, bulk/decoupling capacitors, GND fill |

Every signal layer is next to a GND plane (F–In1, In2–In1, B–In4), so every track has a
defined return path; In3 (power) is sandwiched between In2 and In4.

## 4. The BGA
- caBGA-381, 0.8 mm pitch, 0.4 mm pads. The gap between pads is 0.4 mm, so one 0.1 mm track
  passes between two balls with 0.15 mm each side (rule 0.12 mm). The outer two rings escape on the
  top layer without vias.
- **Dog-bone fan-out by quadrant**: every power/GND ball and every signal ball from ring 2 inwards
  gets a 0.4/0.2 mm via on the diagonal *away from the centre*. Because all balls in a quadrant use
  the same diagonal, no two balls compete for a via site (186 fan-out vias).
- **Plane webs**: between two BGA vias (0.8 mm pitch, 0.4 mm via, 0.15 mm clearance) only
  \(0.8 - 0.4 - 2 \cdot 0.15 = 0.1\,\text{mm}\) of copper remains. KiCad's default 0.25 mm minimum zone
  width would delete these webs and cut the planes into islands under the BGA; the zones use a
  0.1 mm minimum.
- **Core island**: the 20 VCC balls (1.1 V) sit in the centre (rows H–N, columns 8–13). The 1.1 V
  island on In3 covers them, leaves the BGA through a corridor of columns 11–14 towards the south
  (only GND and unused balls there — a 3.3 V VCCIO via inside the island would be cut off from its
  plane), and ends under the 1.1 V buck and its ten decoupling capacitors.
- **Pins were chosen for the layout**: I/O balls come from the set the open-source ULX3S board uses on
  the same footprint for 12F/25F/45F/85F devices (valid on the 25F). During routing one control pin
  (CH1_ATT) was moved from A5 to F3 because A5 was fenced in by the ADC buses — FPGA pins are cheap
  to move, tracks are not.

## 5. Front end (per channel)
- **1 MΩ input**: \(909\,\text{k}\Omega + 100\,\text{k}\Omega = 1.009\,\text{M}\Omega\) to ground in both ranges, so a standard
  10:1 probe works.
- **Compensated divider**: ÷10 is exact at all frequencies when \(R_1 C_1 = R_2 C_2\):
  \(C_1 = 100\,\text{k} \cdot (18 + 3)\,\text{pF} / 909\,\text{k} \approx 2.3\,\text{pF}\) — a 1.4–3 pF trimmer, set with the 1 kHz
  probe-compensation output (test plan step 6).
- **AC coupling**: \(f_c = 1 / (2\pi \cdot 1.009\,\text{M}\Omega \cdot 100\,\text{nF}) \approx 1.6\,\text{Hz}\).
- **Relays de-energised = safe state**: AC coupling and ÷10. Each G6K coil draws 21 mA from 5 V
  through a 2N7002 with a flyback diode.
- **Protection**: 1 kΩ + two 1N4148WS to the ±4 V rails clamp the buffer input at about ±4.6 V. In
  the ÷10 range the 909 kΩ limits the current (50 µA at 50 V). In the ×1 range the 1 kΩ (0402,
  63 mW) limits the safe input to about \(4.6 + \sqrt{0.063 \cdot 1000} \approx \pm 12\,\text{V}\).
- **Gain and offset**: the second ADA4817 is an inverting stage, \(V_{out} = V_p (1 + G) - G \cdot V_{buf}\),
  \(G = 1\) or \(5\) (Rf 499 Ω or 2.49 kΩ selected by a TS5A3159). \(V_p\) comes from the MCP4728 DAC
  (0–2.048 V, 0.5 mV steps) through 1 kΩ/100 nF; mid-scale needs \(V_p = 0.9 / (1 + G)\) = 0.45 V or
  0.15 V. The inversion is undone in the FPGA.
- **ADC drive**: the AD9283 biases both inputs internally at \(0.3 \cdot V_D = 0.9\,\text{V}\); AIN− is only
  decoupled, AIN+ is driven over 0.9 V ± 0.512 V (full scale 1.024 V p-p). 33 Ω + 47 pF
  isolates the op-amp from the ADC's sampling kick-back and is the anti-alias pole
  (\(1/(2\pi \cdot 33 \cdot 47\,\text{p}) \approx 100\,\text{MHz}\)).
- **Bandwidth estimate**: ADA4817 gain-bandwidth ≈ 410 MHz; at G = 5 (noise gain 6) ≈ 68 MHz; with the
  RC and the attenuator ≈ 50 MHz overall. Not simulated with vendor models — measure it (test plan).

## 6. ADC → FPGA
- AD9283 data out on one side of the package, rotated to face bank 0 of the FPGA; 8.5–16 mm per bit,
  ENC clocks 8–10 mm with a 33 Ω series resistor at the FPGA. At 100 MSa/s (10 ns) a few mm of
  skew is irrelevant (1 mm ≈ 6 ps); the FPGA samples each bus with its own PLL phase.
- Capture memory: the 25F has 56 EBR blocks (126 KB) → about 48 k samples per channel at full rate.

## 7. USB and the FT2232H
- FT2232H port A in **asynchronous** FT245 FIFO mode (≈ 8 MB/s). Synchronous FIFO mode would give
  ≈ 40 MB/s but makes port B unusable — and port B is the FPGA's JTAG programmer here. For a scope
  that sends 100 KB captures, 8 MB/s is ~80 waveforms/s.
- 93LC56B EEPROM configures port A as FIFO (FT_Prog). 12 MHz crystal with 27 pF load caps, REF 12 kΩ 1 %.
- USB pair: 22.2 / 21.8 mm (0.4 mm mismatch, well inside the ≈ 4 mm HS budget), 0.2 mm tracks on the
  top layer over the In1 plane. The exact 90 Ω width must come from the fab's 6-layer stack-up.

## 8. Power
| Rail | Source | Load (est.) |
|---|---|---|
| +1.1 V | TLV62569 buck (82.5k/100k → 1.095 V) | ECP5 core ≈ 0.3 A |
| +3.3 V | TLV62569 buck (453k/100k → 3.32 V) | FPGA I/O, FT2232H, flash, ADC outputs ≈ 0.35 A |
| +2.5 V | TLV70025 from 3.3 V | VCCAUX ≈ 50 mA |
| +3.0 V | LP5907 from 5 V | 2 × AD9283 analog ≈ 60 mA |
| ±4.0 V | LM27762 (232k/100k, 226k/100k) | 4 × ADA4817 ≈ 80 mA each rail |
Total ≈ 2.6 W from USB: a USB-C source that offers 1.5 A (5.1 kΩ Rd on CC) or a USB 3 port is required.
The LM27762 enables come from +3.3 V (they need only > 1.2 V), so the analog rails start after the
logic rail.

## 9. How the routing was done
Region by region with a negotiated-congestion (PathFinder-style) router, on F/In2/B: ADC buses first,
then USB/FT2232H, then each analog channel, then the FPGA control and configuration signals, then
the supply tracks. GND, +3.3 V and +1.1 V are planes, reached by one via per pad. The crowded LM27762
(0.5 mm WSON) needed two changes: its input capacitor moved to the bottom side under the chip, and the
EN pins went to +3.3 V through their own vias.

## 10. Known limitations / before ordering
- Validate the .lpf (ball list) for LFE5U-25F with nextpnr or Diamond.
- **+5 V distribution is long**: 140 mm / 16 vias / ≈ 0.26 Ω from the USB ferrite to the 3.3 V buck
  (≈ 0.1–0.2 V drop at full load). It works (the bucks accept 2.5 V and up), but v1.1 should make +5 V a
  pour on the bottom layer.
- USB pair impedance from the real stack-up; analog bandwidth and noise to be measured.
- AD9283 AIN+/AIN− polarity: KiCad's symbol and the datasheet name pins 6/7 differently; a swap only
  inverts the waveform, which the FPGA corrects.
- ×1 range input limit ±12 V (see §5); print it on the panel.
