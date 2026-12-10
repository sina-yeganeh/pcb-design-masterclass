# 03 · STM32F411 USB-C Dev Board

🇮🇷 [فارسی](README.fa.md) · 📐 [Design notes](docs/DESIGN.md) · 🧪 [Test plan](docs/TEST_PLAN.md) · 📄 [Schematic](docs/schematic.pdf)

![render](images/render-iso.png)

**Level 3 / 10** · 4-layer · STM32F411CEU6 · 55.88 × 30.48 mm (breadboard-friendly, rows 0.9" apart)

A compact Cortex-M4F development board: USB-C (sink, with ESD and PTC), 3.3 V LDO, 25 MHz crystal for exact 48 MHz USB, SWD header, RESET / BOOT0 / USER buttons and two 20-pin headers. Programmable with just a USB-C cable through the ROM DFU bootloader.

## What you learn
- The **minimum system of any MCU**: decoupling per pin, VCAP1, VDDA, VBAT, NRST, BOOT0
- **Crystal design**: PLL plan for 48 MHz USB, load-capacitor formula, oscillator gain margin (ESR!)
- **USB-C as a sink**: CC pull-downs, joining both D+/D− pairs, ESD placement, back-power diode
- Regulator **thermal limit** vs. its datasheet current
- Why and when to use **4 layers**; when impedance control is *not* needed
- **Escaping a 0.5 mm QFN**: grid alignment, fan-out, nested L routing, via spacing, pin-order planning

| Spec | Value |
|---|---|
| MCU | STM32F411CEU6 · 96 MHz with USB (100 MHz max) · 512 KB / 128 KB |
| Power | USB-C 5 V or header +5V · 3.3 V LDO, ≈ 200 mA usable |
| I/O | 28 GPIO on headers, SWD, USB FS |
| Stack-up | F sig · In1 GND · In2 +3V3 · B sig |
| Checks | ERC 0 · DRC 0 · unconnected 0 · parity 0 |

| Top | Bottom |
|---|---|
| ![top](images/render-top.png) | ![bottom](images/render-bottom.png) |

![copper](images/pcb-copper.png)

Files: [`hardware/`](hardware/) KiCad 9 project · [`fabrication/`](fabrication/) Gerbers, drill, BOM, CPL, DRC/ERC reports.

> Status: **v1.0, design-checked, not yet built.** Check crystal ESR (≤ 60 Ω) before ordering — see DESIGN §5.
