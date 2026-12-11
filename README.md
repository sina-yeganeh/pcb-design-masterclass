# PCB Design Masterclass — 10 practical KiCad projects

🇮🇷 [فارسی](README.fa.md)

Ten real, useful hardware projects, ordered from a first power board to a Linux single-board computer with DDR3L. Each one adds a new skill. Someone who can build, read and *understand* all ten has seen almost every kind of PCB and schematic work there is.

Every project ships with:
- a **KiCad 9** project (schematic + PCB), ERC/DRC clean, schematic ↔ PCB parity checked
- **manufacturing files** (Gerbers, drill, JLCPCB BOM + CPL, full BOM with MPNs)
- **design notes in English and Persian** that explain the circuit, the calculations, part choices, layout decisions, mistakes to avoid, and what was *not* verified
- a **bring-up / test plan**
- 3D renders

| # | Project | Main chip | New skills | Layers | Status |
|---|---|---|---|---|---|
| 01 | [USB-C Li-ion power bank](01-usb-c-power-bank/) | TP4056 + DW01A + TPS61089 (no MCU) | USB-C sink, Li-ion charge/protection, sync boost design, power layout, copper sizing | 2 | ✅ v1.0 |
| 02 | [Hi-Fi headphone amplifier](02-hifi-headphone-amp/) | TPS65130 + TPS7A47/33 + OPA1612 + BUF634A (no MCU) | quiet rails from SMPS, composite amp, anti-pop, SPICE | 2 | ✅ v1.0 |
| 03 | [STM32F411 USB-C dev board](03-stm32f411-devboard/) | STM32F411CEU6 | MCU minimum system, crystal/PLL, USB-C sink, 4-layer, 0.5 mm QFN escape | 4 | ✅ v1.0 |
| 04 | [USB-C PD bench supply](04-usb-pd-bench-supply/) | STM32G0B1 (UCPD) + LMR33630 | PD sink + protection, sync buck, DAC-programmed regulator, analog CC loop | 4 | ✅ v1.0 |
| 05 | [LoRa + GNSS asset tracker](05-lora-gps-tracker/) | STM32WL55CC + u-blox MAX-M10S | sub-GHz RF matching/filter, 50 Ω CPWG, RF switch, active GNSS antenna bias, power gating, ultra-low power | 4 | ✅ v1.0 |
| 06 | [Drone flight controller](06-flight-controller/) | STM32H743VIT6 + ICM-42688-P | 30.5 mm stack mechanics, double-sided dense layout, IMU isolation, DShot/timer pin planning, wide-input buck | 4 | ✅ v1.0 |
| 07 | [4-in-1 ESC (AM32)](07-4in1-esc/) | 4 × STM32G071 + FD6288Q | half-bridge layout, 6-layer power planes, bootstrap gate drive, sensorless BEMF/neutral, one channel rotated ×4, honest current rating | 6 | ✅ v1.0 |
| 08 | [USB oscilloscope](08-usb-scope-ecp5/) | ECP5 LFE5U-25F + 2 × AD9283 + FT2232H | 0.8 mm BGA fan-out, FPGA power islands, scope front end (1 MΩ, compensated divider, offset), mixed-signal partitioning, USB HS | 6 | ✅ v1.0 |
| 09 | [Industrial HMI controller](09-hmi-display-h743/) | STM32H743ZI + 32 MB SDRAM + RGB TFT | FMC SDRAM bus, byte-lane pin swapping, structured bus routing, LTDC RGB565, 24 V input protection, CAN-FD + RS-485 | 4 | ✅ v1.0 |
| 10 | [Linux SBC](10-linux-sbc-mp135/) | STM32MP135 + DDR3L + LAN8742A | 0.8 mm BGA escape by bipartite matching, DDR3L orientation trade-off, outlier re-routing & AN5692 length budget, discrete power sequencing, split planes, RMII Ethernet | 6 | 🟡 v0.95 (DDR lengths optimised; final ±1 mm tuning open) |

Shared conventions (rules, naming, how the files are produced): [docs/CONVENTIONS.md](docs/CONVENTIONS.md) · Progress log: [PROGRESS.md](PROGRESS.md) · Part sourcing (JLCPCB/LCSC numbers, out-of-stock list): [SOURCING.md](SOURCING.md)

> **Status of the designs**: every board is *design-checked* (ERC/DRC, calculations, datasheet cross-checks). None has been built and measured yet. Each project's DESIGN.md lists exactly what is verified and what is not. Treat them as reference designs and learning material, not certified products.

License: hardware under [CERN-OHL-P-2.0](https://ohwr.org/cern_ohl_p_v2.txt), documentation under CC BY 4.0.
