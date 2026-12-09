# 02 · Hi-Fi Headphone Amplifier (USB-C powered)

🇮🇷 [فارسی](README.fa.md) · 📐 [Design notes](docs/DESIGN.md) · 🧪 [Test plan](docs/TEST_PLAN.md) · 📄 [Schematic](docs/schematic.pdf)

![render](images/render-iso.png)

**Level 2 / 10** · 2-layer · no MCU · 110 × 65 mm

A stereo headphone amp that runs from any USB-C charger. A TPS65130 makes ±9 V, ferrite π-filters and TPS7A47/TPS7A33 ultra-low-noise LDOs clean it to ±7.5 V, and an OPA1612 + BUF634A composite stage (buffer inside the loop) drives 16–300 Ω headphones. A delay relay removes power-on and power-off pops.

## What you learn
- Making **quiet analog rails from a switching converter**: forced PWM, π-filters, LDO headroom/PSRR
- Ultra-low-noise LDO programming (TPS7A47 ANY-OUT)
- **Composite amplifier**: op-amp + buffer inside one feedback loop, stability
- Audio details: RF input filter, film vs ceramic capacitors, coupling-cap corner frequency (and the bug found while designing it)
- Anti-pop relay timing with instant release
- Mixed-signal **2-layer layout**: zoning, ground pours + via stitching, hot loops
- **SPICE** AC simulation of the signal chain in KiCad's ngspice

![frequency response](images/sim-frequency-response.png)

| Spec | Value |
|---|---|
| Gain | 3× (9.2 dB) |
| −3 dB | 3.4 Hz – 2.2 MHz |
| Output | ≈ 530 mW / 32 Ω, 60 mW / 300 Ω, Z_out 1 Ω |
| Rails | ±7.5 V from 5 V USB-C |
| Checks | ERC 0 · DRC 0 · parity 0 · ngspice AC sim |

| Top | Bottom |
|---|---|
| ![top](images/render-top.png) | ![bottom](images/render-bottom.png) |

> Status: **v1.0, design-checked + simulated, not yet built.**
