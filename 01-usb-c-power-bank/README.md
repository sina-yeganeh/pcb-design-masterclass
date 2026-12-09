# 01 · USB-C Li-ion Power Bank (10 W)

🇮🇷 [فارسی](README.fa.md) · 📐 [Design notes](docs/DESIGN.md) · 🧪 [Test plan](docs/TEST_PLAN.md) · 📄 [Schematic PDF](docs/schematic.pdf)

![3D render](images/render-iso.png)

**Level 1 / 10** · 2-layer · no MCU · 75 × 45 mm

A 1S Li-ion power bank: charge from USB-C at 1 A and output 5.14 V / 2.4 A on USB-A. It has on-board cell protection, a hand-laid synchronous boost converter, and a true output disconnect.

## What you learn here
- USB-C **sink** basics: why 5.1 kΩ Rd on *both* CC pins
- Linear Li-ion charging (CC/CV) and why it gets hot
- Battery protection with DW01A, back-to-back MOSFETs, and **setting the over-current trip with a shunt**
- Designing a **synchronous boost** from the datasheet: frequency, current limit, inductor, ceramic-capacitor DC bias, loop compensation
- **Power layout**: hot loop, SW node, copper width vs. current (IPC-2221), thermal vias
- Why a boost needs an output-disconnect switch

## Specs
| | |
|---|---|
| Input | USB-C 5 V (sink, Rd 5.1 kΩ) |
| Charger | TP4056, 1.0 A, 4.20 V |
| Protection | DW01A + 2× CSD16327Q3 + 15 mΩ shunt (≈ 6.5 A trip) |
| Boost | TPS61089, 500 kHz, 5.14 V, 2.4 A, I_LIM 6.5 A |
| Output | USB-A, BC1.2 DCP, P-FET disconnect |
| Checks | ERC 0 · DRC 0 · schematic parity 0 |

## Files
| Path | What |
|---|---|
| `hardware/` | KiCad 9 project (`usb-c-power-bank.kicad_pro`) + project footprint library |
| `fabrication/` | Gerbers + drill (zip), JLCPCB BOM & CPL, full BOM with MPNs, ERC/DRC reports |
| `docs/` | Design notes (EN/FA), test plan, schematic PDF, assembly drawing |
| `images/` | 3D renders and copper view |

| Top | Bottom |
|---|---|
| ![top](images/render-top.png) | ![bottom](images/render-bottom.png) |

> Status: **v1.0, design-checked, not yet prototyped.** See the limitations in [DESIGN.md §4/§7](docs/DESIGN.md).
