# 04 · USB-C PD Bench Power Supply

🇮🇷 [فارسی](README.fa.md) · 📐 [Design notes](docs/DESIGN.md) · 🧪 [Test plan](docs/TEST_PLAN.md) · 📄 [Schematic](docs/schematic.pdf)

![render](images/render-iso.png)

**Level 4 / 10** · 4-layer · STM32G0B1 (UCPD) + LMR33630 · 100 × 70 mm

Turns any USB-C PD charger into a programmable lab supply: **1–19 V, 0–3 A, CV/CC**. The STM32G0B1 negotiates PD itself, sets voltage by injecting a DAC current into the buck's feedback node, and an analog op-amp loop gives a fast, real current limit. USB data works on the same connector for PC control.

## What you learn
- **USB PD without a PD chip**: STM32 UCPD, dead-battery Rd, CC-to-VBUS short protection (TCPP01), VBUS OVP switch orientation
- **Synchronous buck design**: inductor ripple, minimum on-time, input/output capacitors, hot-loop layout
- **Programming a regulator with a DAC** (FB current injection) and the safe-startup problem it creates
- **Analog CC loop**: high-side Kelvin current sensing, diode-OR of CV and CC loops
- Low-side output switching, protection diodes, measurement dividers
- Power layout on 4 layers: current capacity, keeping analog away from the switch node

| Spec | Value |
|---|---|
| Input | USB-C PD 5–20 V (OVP ≈ 21.8 V) |
| Output | 1.0–19.2 V, 0–3 A, CV/CC, ripple ≈ 24 mV pp (est.) |
| Control | DAC VSET/ISET, ADC V/I/VIN/temperature, OLED + encoder, USB |
| Checks | ERC 0 · DRC 0 · unconnected 0 · parity 0 |

| Top | Bottom |
|---|---|
| ![top](images/render-top.png) | ![bottom](images/render-bottom.png) |

![copper](images/pcb-copper.png)

Files: [`hardware/`](hardware/) (KiCad 9, includes custom `TCPP01-M12` symbol) · [`fabrication/`](fabrication/)

> Status: **v1.0, design-checked, not yet built.** Verify the TCPP01-M12 pinout/land pattern against the ST datasheet and simulate the CC loop before ordering — see DESIGN §5 and §9.
