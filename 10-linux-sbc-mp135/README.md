# 10 · Linux Single-Board Computer (STM32MP135 + 512 MB DDR3L)

🇮🇷 [فارسی](README.fa.md) · 📐 [Design notes](docs/DESIGN.md) · 🧪 [Test plan](docs/TEST_PLAN.md) · 📄 [Schematic](docs/schematic.pdf)

![render](images/render-iso.png)

**Level 10 / 10** · 6-layer · STM32MP135FAE7 (Cortex-A7 1 GHz, LFBGA-289 0.8 mm) · MT41K256M16TW DDR3L 4 Gbit · discrete power tree · 10/100 Ethernet · USB HS host + OTG · microSD boot · 100 × 70 mm

A small Linux computer that boots OpenSTLinux / Buildroot from a microSD card: Ethernet (LAN8742A RMII
PHY + RJ45 with magnetics), a USB-A host port with a current-limited switch, a USB-C port that powers
the board and works as a USB device (DFU flashing, gadget Ethernet), a UART console, SWD, a boot-mode
switch and a 20-pin expansion header (I2C, SPI, UART, PWM, GPIO).

## What you learn
- **Escaping a 289-ball 0.8 mm BGA** on six layers: which balls escape on the top layer, dog-bone vias
  for the rest, and *assigning* the via positions with a bipartite matching so that no two balls fight
  for the same spot
- **DDR3L routing**: why the DRAM's orientation matters — 270° is almost planar but makes every data
  line long, 90° puts the data balls face to face with the MPU and halves the lane spread; byte-lane and
  bit swapping; order-preserving layer groups; and fixing length outliers by re-routing them with their
  neighbours *before* adding serpentines (lengths compared rule by rule with ST AN5692)
- **Discrete power for an application processor** (ST AN5586 style): 3.3 V, VDDCORE 1.25 V, VDDCPU
  1.36 V (1 GHz window 1.32–1.38 V), DDR 1.35 V, VREF = VDDQ/2, sequencing VDD → VDDCORE → VDDCPU,
  and the VDD3V3_USBHS load switch that must wait for the internal 1.8 V regulator
- **Split planes**: GND on In1, VDDCORE on In3, 3.3 V on In4 with a 1.35 V DDR island, VDDCPU as a
  back-side copper region under its ball cluster
- **Ethernet PHY in REF_CLK-out mode** (25 MHz crystal, 50 MHz to the MPU), strap pins, 49.9 Ω
  terminations and the magnetics' centre taps
- Why buck output capacitors belong at the inductor, not at the load (a placement bug found and fixed)

| Spec | Value |
|---|---|
| MPU | STM32MP135FAE7: Cortex-A7 up to 1 GHz, 168 KB SRAM, DDR3L 16-bit, 2 × SDMMC, 2 × ETH, 2 × USB HS |
| Memory | 512 MB DDR3L MT41K256M16TW-107 (point-to-point, no VTT), boot from microSD (SDMMC1, 4-bit) |
| Network / USB | 10/100 Ethernet (LAN8742A + HR911105A) · USB-A host (TPS2051C 0.5 A) · USB-C device/power |
| Power | USB-C 5 V → 4 × TLV62569 bucks: 3.3 V, 1.25 V (VDDCORE), 1.36 V (VDDCPU), 1.35 V (DDR) |
| Debug | UART4 console (JST-SH), SWD + SWO (Tag-Connect TC2030), boot DIP switch (SD = 1-0-1) |
| Board | 100 × 70 mm, 6 layers (F / GND / sig / VDDCORE+sig / 3.3 V+1.35 V / B), 170 parts, 727 vias |
| Checks | ERC 0 errors · DRC 0 errors · unconnected 0 · schematic/board parity clean · all parts have 3D models |

| Top | Bottom |
|---|---|
| ![top](images/render-top.png) | ![bottom](images/render-bottom.png) |

![copper](images/pcb-copper.png)

Files: KiCad project in [`hardware/`](hardware), Gerbers/drill/BOM/placement and a board STEP in
[`fabrication/`](fabrication).

> Status: **v0.95 — fully routed, rule-clean, DDR lengths optimised but not yet fully matched.**
> Data lanes are now 13–21 mm (v0.9: 20–31 mm), CK pair skew 3 mm (v0.9: 14 mm) and DQS reaches the
> DRAM before CK as AN5692 requires. Still open before ordering: DQ-to-DQS ± 1 mm (lane 0), the DQS0
> pair (6 mm) and address/command-to-CK — see Design notes §6 for the rule-by-rule table.
