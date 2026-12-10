# 05 · LoRa + GNSS Tracker — Design Notes

🇮🇷 [فارسی](DESIGN.fa.md) · [Test plan](TEST_PLAN.md) · [Schematic PDF](schematic.pdf)

A battery-powered asset tracker: an **STM32WL55** (dual-core Cortex-M4/M0+ with an integrated sub-GHz LoRa radio) reports position from a **u-blox MAX-M10S** GNSS module over LoRaWAN. A LIS2DH12 accelerometer wakes the system on motion; a single Li-ion cell is charged from USB-C. This is the first board in the series with **RF layout**: a 50 Ω transmission line, a matching network, harmonic filtering and an antenna switch.

---

## 1. Block diagram

```
USB-C 5V ─► PTC ─► MCP73831 ─► Li-ion ─► AO3401A (reverse-battery FET) ─► VSYS ─► XC6220 LDO ─► +3V3
                                                        └─► 1M/1M divider ─► ADC (VBAT_SNS)
+3V3 ─► STM32WL55CC ─ RFO_HP ─► match ─► 2nd-harmonic notch ─► LPF ─► AS179 SPDT ─► π-pad ─► u.FL (868 MHz)
                     └ RFI_P/N ◄─ LC balun ◄──────────────────────────────┘
       ├─ USART2 ─► MAX-M10S ─► active-antenna bias ─► u.FL (GNSS)      (supply switched by TPS22917)
       ├─ I²C2 ─► LIS2DH12 (INT1/INT2 = motion wake-up)
       └─ USART1 debug header, Tag-Connect TC2030 SWD, LED, button, 32 MHz XTAL, 32.768 kHz XTAL
```

| Item | Value |
|---|---|
| Radio | STM32WL55CCU6, LoRa / (G)FSK, 868 MHz band, high-power PA (up to +22 dBm) |
| GNSS | u-blox MAX-M10S (GPS/Galileo/GLONASS/BeiDou), active antenna on u.FL |
| Battery | 1S Li-ion/LiPo, 455 mA charge from USB-C, reverse-polarity protected |
| Board | 64 × 40 mm, 4 layers: F (RF + signals) · In1 solid GND · In2 signals + 3V3 pour · B |
| Checks | ERC 0 · DRC 0 · unconnected 0 · schematic ↔ PCB parity 0 |

---

## 2. The 50 Ω RF line

At 868 MHz the wavelength on this board is

\[
\lambda_g = \frac{c}{f\sqrt{\varepsilon_{eff}}} = \frac{300}{0.868 \times \sqrt{3.22}} \approx 193\,\mathrm{mm}
\]

so every RF trace here is shorter than \(\lambda/10 \approx 19\,\mathrm{mm}\). Impedance errors therefore cost little *in the matching chain*, but the line from the switch to the antenna connector must still be 50 Ω, because the antenna and the cable are.

Geometry: **grounded coplanar waveguide (CPWG)** on F.Cu over the solid GND plane In1. For JLCPCB's JLC04161H-7628 stack-up (L1–L2 prepreg \(h = 0.21\,\mathrm{mm}\), \(\varepsilon_r \approx 4.4\)), a conformal-mapping calculation gives

| W (mm) | Gap (mm) | Z₀ (Ω) |
|---|---|---|
| 0.33 | 0.20 | 53.8 |
| **0.38** | **0.25** | **50.7** |
| 0.40 | 0.30 | 49.9 |

The board uses **W = 0.38 mm, gap 0.25 mm** (net class `RF50`). The thin prepreg is what makes a 50 Ω line this narrow: on a 2-layer 1.6 mm board it would be ≈ 3 mm wide and impossible to bring to a 0402 pad. ⚠ Confirm with JLCPCB's impedance calculator and order "impedance control" if the antenna path matters to you.

RF layout rules applied:
- Nothing but GND under the RF chain on In1, no signals crossing on any layer under it (forbidden routing zones were used during routing).
- Matching parts in a straight line, 0402, shunt parts to GND with their own via right at the pad.
- The GNSS input (1575 MHz, \(\lambda/10 \approx 10\,\mathrm{mm}\)) is equally short: module RF_IN → DC block → u.FL in 5 mm.

---

## 3. LoRa front end — topology and starting values

The STM32WL has separate pins for the high-power PA output (**RFO_HP**), the low-power PA (RFO_LP, unused here) and a **differential receiver input (RFI_P / RFI_N)**. A switch picks TX or RX for the single antenna.

**TX path (RFO_HP → switch):**
1. **PA supply / bias:** VR_PA (the PA regulator output) feeds RFO_HP through **L2 = 47 nH**; C22 47 nF + C23 68 pF decouple VR_PA at low and at RF frequency.
2. **Impedance match:** L3 4.3 nH series + C24 5.6 pF shunt transform the PA's optimum load (a few ohms to ~15 Ω at +22 dBm) up towards 50 Ω.
3. **2nd-harmonic notch:** L4 3.3 nH + C25 2.4 pF in series to GND resonate at
\[
f_{notch} = \frac{1}{2\pi\sqrt{LC}} = \frac{1}{2\pi\sqrt{3.3\,\mathrm{nH} \times 2.4\,\mathrm{pF}}} \approx 1.79\,\mathrm{GHz}
\]
   close to \(2 \times 868 = 1.736\,\mathrm{GHz}\). A class-E/F PA is rich in harmonics; ETSI limits spurious emissions to −30/−36 dBm, so the notch plus the low-pass filter are not optional.
4. **DC block** C26 47 pF (the PA pin carries VR_PA DC).
5. **Low-pass π filter** C27 3.3 pF – L5 9.1 nH – C28 3.3 pF removes the 3rd and higher harmonics.

**RX path:** the LC lattice **balun** (C29 2.7 pF, L6 8.7 nH series; L7 8.7 nH, C30 3.6 pF shunt) converts the differential RFI_P/RFI_N into single-ended 50 Ω; L8 3.6 nH and DC block C31 finish the match.

**Antenna side:** AS179-92LF GaAs SPDT (≈ 0.3 dB loss, P1dB > +30 dBm, two complementary control lines from PA8/PA9), then **DC block C32** — a GaAs switch must see no DC on its RF ports — and a **π matching pad** (C33/C34 unpopulated, C32 in series) so the antenna can be tuned on the real enclosure without a re-spin.

The values are **starting values derived from ST's AN5457 and the NUCLEO-WL55 (MB1389) reference (reported)**. Every PCB has different parasitics: a front end is finished with a VNA, tuning the matching network until the PA load and the 50 Ω port are correct. That is why all of it is in 0402 with room around it.

---

## 4. Clocks: why the TCXO became a crystal

The first version had a 32 MHz TCXO powered from PB0 (the WL can switch the TCXO supply). During layout the top side of the QFN could not escape: VDDPA, VDDRF and VDDRF1V55 decoupling plus the TCXO feed all compete for the same 3 mm. The design switched to a **32 MHz crystal on OSC_IN/OSC_OUT**, using the WL's **internal, firmware-trimmable load capacitors** (no external caps).

Trade-off, stated honestly: a crystal drifts ≈ ±10–20 ppm over −20…+70 °C. At SF12/125 kHz that is close to the LoRa tolerance (≈ ±25 % of the bandwidth for the whole link). For a tracker using SF7–SF10 it is fine; for long-range SF11/SF12 outdoors in winter, use the TCXO footprint version (planned for v1.1) or compensate in firmware with the WL's temperature sensor.

The 32.768 kHz crystal (LSE) runs the RTC that wakes the system in Stop 2.

---

## 5. Power and battery life

- **Charger:** MCP73831, \(I_{chg} = \frac{1000\,\mathrm{V}}{R_{PROG}} = \frac{1000}{2200} = 455\,\mathrm{mA}\). STAT drives the red LED and goes to the MCU through 100 kΩ (STAT can sit at 5 V, the MCU pin is only 5 V-tolerant while powered).
- **Reverse-battery protection:** P-MOSFET AO3401A with its gate at GND. With the battery inserted correctly the body diode conducts first, then \(V_{GS} = -V_{BAT}\) turns the FET fully on (≈ 50 mΩ). Reversed, the body diode blocks and \(V_{GS}\) is positive → off. Charging still works because an enhanced MOSFET conducts in both directions. JST-PH batteries are sold with both polarities — this FET is cheaper than one returned board.
- **3.3 V:** XC6220 LDO (≈ 8 µA quiescent, ≈ 100 mV dropout at 200 mA, reported). An LDO instead of a buck-boost: simpler, quiet for the radio, and a Li-ion cell spends most of its life between 3.6 and 4.0 V. Below ≈ 3.4 V the rail follows the battery down — the WL, GNSS and sensor all work to < 2 V.
- **GNSS supply switch:** TPS22917 load switch, off in sleep. V_BCKP stays on so the module keeps ephemeris/almanac → hot start in ~1 s instead of a 30 s cold start (saves far more energy than the backup current costs).
- **Battery measurement:** 1 MΩ / 1 MΩ with 100 nF; costs \(4.2\,\mathrm{V}/2\,\mathrm{M\Omega} = 2.1\,\mu\mathrm{A}\) permanently. The 100 nF supplies the ADC sampling charge that the 500 kΩ source cannot.

**Sleep budget (estimate, reported typicals):** WL Stop 2 + RTC ≈ 2 µA, LDO ≈ 8 µA, LIS2DH12 low-power ≈ 2 µA, GNSS backup ≈ 30 µA, divider 2 µA → ≈ 45 µA.

\[
t_{sleep} \approx \frac{1000\,\mathrm{mAh}}{0.045\,\mathrm{mA}} \approx 22\,000\,\mathrm{h} \approx 2.5\ \text{years}
\]

Real life is set by how often the tracker gets a fix and transmits (a GNSS fix ≈ 25 mW for 1–30 s, a LoRa TX at +14 dBm ≈ 45 mA for 50 ms–1.5 s depending on SF).

---

## 6. MCU pin plan — assigned by direction

The most important lesson of this board: **assign GPIOs by where their destination sits on the PCB**, going around the package in order, *before* routing. The first pin plan scattered UART, I²C and control lines around the QFN; the router produced crossings that no amount of rip-up could solve. After re-assignment:

| QFN side | Pins → function → destination |
|---|---|
| Bottom (left→right) | PB3 VBAT_SNS ↙ · PB4 button ↙ · PB5 LED ↓ · PB6/PB7 USART1 debug ↘ (below the GNSS bundle) · PB8 GNSS RST · PA0 EXTINT · PA1 PPS · PA2/PA3 USART2 RX/TX → GNSS ↘ |
| Right (bottom→top) | PA5 USB_DET · PA6 GNSS_EN · PA8/PA9 RF-switch controls ↗ · NRST · PH3-BOOT0 · RFI_N/P · RFO_HP · VR_PA |
| Top (right→left) | VDDPA · OSC_IN/OUT ↑ · VDDRF · VDDRF1V55 · PB12 ACC_INT1 · PA10 ACC_INT2 · PA11/PA12 I²C2 ↖ · PA13 SWDIO |
| Left | VBAT · PC13 charger STAT · PC14/15 LSE · VDDA · PA14 SWCLK · VDD · SMPS (VFB/VDD/VLX/VSS) |

The accelerometer is placed directly above the I²C pins and rotated so its I²C and interrupt pins face them — four parallel 45° lanes, no vias. Its SA0 pin is left open: the LIS2DH12 has an internal pull-up on SDO/SA0 (address 0x19), which removed a resistor that sat in the middle of the bundle.

Two more lessons from the layout:
- **Decoupling caps never in front of signal pins.** VDD caps were moved 4 mm out; VDD pins that are sandwiched between signals get a short stub and a via to the In2 3V3 pour instead.
- **When a pin is boxed in at 0.5 mm pitch, one net must change layer at the pin** — and a 0.6 mm via does not fit between neighbours 0.5 mm apart. A `Fine` net class (0.15 mm track/space, 0.45/0.2 mm via, within JLCPCB's 4-layer capability) is used only for those control lines.

---

## 7. SMPS of the WL

The WL55 has an internal step-down converter for its 1.55 V core/radio rail: VLXSMPS → **L1 15 µH** → VFBSMPS/VDDRF1V55 with 4.7 µF (C15) + 100 nF (C16). Using it instead of the internal LDO roughly halves RX/TX current. The switching node (VLX) is a short, direct trace; the 1.55 V rail is fed back to VFBSMPS and to VDDRF1V55 on the far side of the package.

---

## 8. Verified vs. not verified

| Verified (design check) | Not verified |
|---|---|
| ERC 0, DRC 0, parity 0, all nets connected | Board not built; no RF measurement |
| CPWG impedance (calculation), λ, notch frequency, charge current, sleep estimate | RF matching values (start values, need VNA tuning) |
| STM32WL55 pin functions from the KiCad symbol; AS179, MAX-M10S, LIS2DH12, XC6220 pinouts from KiCad symbols | Crystal suitability with WL internal trimming (frequency accuracy at SF12) |
| Planar pin assignment, RF keep-out routing | ETSI/FCC conducted emissions; LCSC codes for RF passives |

## 9. Ideas for v1.1
- TCXO option (footprint + PB0 supply) for SF11/SF12
- On-board chip/PCB antennas as alternatives to the two u.FL connectors
- Load switch on the battery divider, coulomb counter
- Fill in LCSC numbers for the Murata RF passives
