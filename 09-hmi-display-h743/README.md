# 09 · Industrial HMI Controller (STM32H743 + 32 MB SDRAM + RGB TFT)

🇮🇷 [فارسی](README.fa.md) · 📐 [Design notes](docs/DESIGN.md) · 🧪 [Test plan](docs/TEST_PLAN.md) · 📄 [Schematic](docs/schematic.pdf)

![render](images/render-iso.png)

**Level 9 / 10** · 4-layer · STM32H743ZIT6 (LQFP-144, 480 MHz Cortex-M7) · MT48LC16M16 SDRAM · 40-pin RGB565 TFT · CAN-FD · RS-485 · 115 × 72 mm

The controller that sits behind a 4.3"–7" touch panel on a machine: it draws a GUI (LVGL / TouchGFX)
from frame buffers in external SDRAM, reads a capacitive (GT911) or 4-wire resistive touch screen,
and talks to the rest of the machine over CAN-FD and RS-485 (Modbus RTU). It runs from the 24 V
cabinet supply (9–36 V) through a 65 V-rated buck, and from USB-C on the bench.

## What you learn
- **External memory on a microcontroller**: the FMC SDRAM interface (16-bit, 100 MHz), what every
  SDRAM pin does, refresh and CAS-latency arithmetic, and why the SDRAM clock gets a series resistor
- **Pin swapping for layout**: data bits may be permuted *inside a byte lane* and the two lanes swapped
  with their masks — that one schematic change turned an unroutable bus into a near-planar one
- **Structured bus routing**: fan-out vias at both ends, a direct top-layer group and an inner-layer
  group — the method that finished 40 SDRAM nets on 4 layers after a free search failed twice
- **LTDC parallel RGB**: RGB565 on an 18/24-bit panel connector, unused LSBs, pixel-clock series
  termination, and the memory bandwidth a frame buffer costs
- **Industrial I/O**: 24 V input protection chain (reverse diode, fuse, TVS, UVLO), CAN-FD and RS-485
  transceivers with ESD and switchable 120 Ω termination, a fail-safe DE pull-down
- **Power OR-ing** of a buck and USB with Schottky diodes, and why the buck is set to 5.3 V
- **Crystals**: gm_crit / gain-margin check for both the 25 MHz HSE and the 32.768 kHz LSE (which
  needs the *medium-high* drive setting) and an RTC backup cell

| Spec | Value |
|---|---|
| MCU | STM32H743ZIT6, 480 MHz, 2 MB flash, 1 MB RAM; LTDC, DMA2D (Chrom-ART), FMC, QUADSPI, FDCAN, USB FS |
| Memory | 32 MB SDRAM MT48LC16M16A2P-6A (16-bit, 100 MHz) · 16 MB QSPI NOR W25Q128JV (XIP, assets) |
| Display | 40-pin 0.5 mm FPC, parallel RGB565 + HSYNC/VSYNC/DE/PCLK, DISP, 4-wire resistive touch on ADC |
| Backlight | TPS61165 boost, constant current 20 mA (0.2 V / 10 Ω), PWM dimming, 38 V open-LED limit |
| Touch | 6-pin FPC for GT911-type capacitive controllers (I2C4 + INT + RST) |
| Field bus | CAN-FD (TJA1051T/3, 5 Mbit/s) · RS-485 half duplex (THVD1450, ±18 kV IEC ESD) · DIP-switch termination |
| Power | 9–36 V (24 V nom.) → 5.3 V / 1 A buck (LMR36510, 65 V) → 3.3 V / 2 A buck · USB-C 5 V alternative |
| Other | CR1220 RTC backup, buzzer, 3 LEDs, user + reset buttons, Tag-Connect SWD + SWO, debug UART |
| Board | 115 × 72 mm, 4 layers (signal / GND / signal / signal + GND pours), 124 parts, 499 vias |
| Checks | ERC 0 · DRC 0 errors, 0 warnings · unconnected 0 · schematic/board parity clean · all parts have 3D models |

| Top | Bottom |
|---|---|
| ![top](images/render-top.png) | ![bottom](images/render-bottom.png) |

![copper](images/pcb-copper.png)

Files: KiCad project in [`hardware/`](hardware), Gerbers/drill/BOM/placement and a board STEP in
[`fabrication/`](fabrication).

> Status: **v1.0, design-checked, not yet built.** Before ordering: confirm the 40-pin and 6-pin FPC
> pinouts against *your* panel's datasheet (they are not standardised — see Design notes §6), and
> read the known limitations in Design notes §11.
