# 05 · LoRa + GNSS Asset Tracker

🇮🇷 [فارسی](README.fa.md) · 📐 [Design notes](docs/DESIGN.md) · 🧪 [Test plan](docs/TEST_PLAN.md) · 📄 [Schematic](docs/schematic.pdf)

![render](images/render-iso.png)

**Level 5 / 10** · 4-layer · STM32WL55 (LoRa SoC) + u-blox MAX-M10S · 64 × 40 mm

A battery-powered LoRaWAN tracker: the STM32WL55 runs the radio and the application, the MAX-M10S gives the position, a LIS2DH12 wakes it on motion, a Li-ion cell is charged from USB-C. First board in the series with real **RF design**.

## What you learn
- **50 Ω grounded coplanar waveguide** on a 4-layer stack-up — why it is 0.38 mm wide here
- **PA matching, harmonic notch and low-pass filter**, differential-RX **balun**, GaAs **antenna switch**, π tuning pad
- RF layout discipline: solid reference plane, forbidden zones, shunt vias, short lines vs. wavelength
- **Ultra-low-power design**: sleep budget, switched GNSS with backup supply, divider leakage
- Li-ion charging and **reverse-battery protection with a P-MOSFET**
- The decisive layout lesson: **assign MCU pins by destination direction before routing**; fine-pitch escape with a dedicated net class

| Spec | Value |
|---|---|
| Radio | 868 MHz LoRa, up to +22 dBm, RF on u.FL |
| GNSS | MAX-M10S, active antenna on u.FL |
| Power | 1S Li-ion, 455 mA USB-C charging, ≈ 45 µA sleep (estimate) |
| Checks | ERC 0 · DRC 0 · unconnected 0 · parity 0 |

| Top | Bottom |
|---|---|
| ![top](images/render-top.png) | ![bottom](images/render-bottom.png) |

![copper](images/pcb-copper.png)

> Status: **v1.0, design-checked, not yet built.** RF matching values are starting values (ST AN5457 / MB1389) and must be tuned with a VNA on the first boards.
