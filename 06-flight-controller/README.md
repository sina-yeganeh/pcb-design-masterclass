# 06 · STM32H743 Flight Controller (30.5 × 30.5 mm)

🇮🇷 [فارسی](README.fa.md) · 📐 [Design notes](docs/DESIGN.md) · 🧪 [Test plan](docs/TEST_PLAN.md) · 📄 [Schematic](docs/schematic.pdf)

![render](images/render-iso.png)

**Level 6 / 10** · 4-layer, double-sided assembly · STM32H743VIT6 (480 MHz Cortex-M7) · 38 × 38 mm, 30.5 mm M3 pattern

A drone flight controller in the class of Betaflight / INAV / ArduPilot H7 boards: a 480 MHz MCU, an
ICM-42688-P gyro on its own quiet supply and its own SPI bus, a barometer, 16 MB of blackbox flash,
a 2S–6S → 5 V buck, USB-C, eight motor outputs and JST-SH connectors for a 4-in-1 ESC, an ELRS
receiver, GPS + compass, an HD video transmitter and an AUX port (LED strip, buzzer, motors 5–8).

## What you learn
- **Sensor isolation**: why the gyro sits at the board's centre, on the other side from the MCU, on
  its own LDO and its own SPI bus, as far as possible from the switching regulators
- **Dense double-sided placement** on a fixed mechanical standard (30.5 mm stack) with every
  connector on the edge that its cable comes from
- **Pin planning on a 100-pin MCU by board edge**, and why a timer-capable pin is not just "any GPIO"
  (DShot needs timer channels + DMA; the H7's DMAMUX makes any channel usable)
- **Decoupling a big MCU**: caps on the back, directly under the VDD pins (0.5–4.9 mm of copper)
- **4-layer stack-up strategy**: an unbroken ground plane (In1 carries no tracks at all), a mixed
  signal + 3.3 V layer, ground pours on both outer layers stitched to the plane
- **A wide-input buck from a drone battery** (UVLO divider, ripple, on-time limit, transients)
- Routing a ~240-connection board with a negotiated-congestion router + rip-up, and **reviewing**
  the result like an engineer (current, drops, decoupling, pair match, crystal length)

| Spec | Value |
|---|---|
| MCU | STM32H743VIT6, 2 MB flash, 1 MB RAM, 8 MHz crystal |
| IMU / baro / log | ICM-42688-P (SPI1, own LP5907 rail) · BMP280 (I2C2) · W25Q128JV 16 MB (SPI3) |
| Power in | 2S–6S (6–25.2 V; 36 V abs. max) via the ESC connector, UVLO 5.6 V |
| Rails | 5 V / 3 A buck (LMR33630B, 1.4 MHz) · 3.3 V / 1 A buck (TPS62160) · 3.3 V IMU LDO |
| I/O | 8 motors (DShot), UART1 RX, UART2 GPS + I2C1 mag, UART3 + SBUS HD-VTX, UART7 ESC telemetry, LED strip, buzzer, VBAT/current ADC, USB-C (FS), SWD (Tag-Connect TC2030 + SWO) |
| Board | 38 × 38 mm, 4 layers, 85 parts, 325 vias, rules 0.15/0.15 mm, via 0.45/0.2 mm |
| Checks | ERC 0 errors · DRC 0 errors · unconnected 0 · schematic parity 0 · all parts have 3D models |

| Top | Bottom |
|---|---|
| ![top](images/render-top.png) | ![bottom](images/render-bottom.png) |

![copper](images/pcb-copper.png)

Files: KiCad project in [`hardware/`](hardware), Gerbers/drill/BOM/placement and a full board STEP in
[`fabrication/`](fabrication).

> Status: **v1.0, design-checked, not yet built.** The ICM-42688-P land pattern and the 8 MHz crystal
> part number must be checked against their datasheets before ordering (see Design notes §10).
