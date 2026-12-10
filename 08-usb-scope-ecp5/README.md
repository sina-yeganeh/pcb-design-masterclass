# 08 · 2-Channel 100 MSa/s USB Oscilloscope (ECP5 FPGA)

🇮🇷 [فارسی](README.fa.md) · 📐 [Design notes](docs/DESIGN.md) · 🧪 [Test plan](docs/TEST_PLAN.md) · 📄 [Schematic](docs/schematic.pdf)

![render](images/render-iso.png)

**Level 8 / 10** · 6-layer · Lattice ECP5 LFE5U-25F (caBGA-381, 0.8 mm) · 2 × AD9283 (8-bit, 100 MSa/s) · FT2232H USB 2.0 HS · 110 × 80 mm

A two-channel PC oscilloscope: each BNC input goes through a relay-switched AC/DC coupling and a
compensated 1 MΩ / 10:1 attenuator, a FET-input buffer, a gain-of-1-or-5 stage with a DAC-set
offset, and an 8-bit 100 MSa/s ADC. The FPGA clocks both ADCs from a PLL, triggers and stores the
samples in its block RAM, and streams captures to the PC through an FT2232H, whose second port is
the FPGA's JTAG programmer — one USB-C cable does everything.

## What you learn
- **Escaping a 0.8 mm BGA**: dog-bone fan-out by quadrant, 0.1 mm tracks between balls, which
  rings escape on the top layer and which need vias, and choosing FPGA pins *for* the layout
- **Power planes for an FPGA**: a 1.1 V core island inside a 3.3 V I/O plane on one layer, where the
  island may and may not go (a 3.3 V via inside a 1.1 V island is an open circuit), and why plane
  webs between BGA vias need a 0.1 mm minimum zone width
- **A scope front end**: 1 MΩ input standard, compensated divider (the RC-equal rule), relay
  switching, clamp protection and its power limits, DC offset injection, ADC common mode
- **Mixed-signal partitioning**: analog at the BNC edge, ADCs between analog and FPGA, the
  FPGA in the middle, USB at the other edge, solid GND planes under everything
- **USB 2.0 High-Speed** layout basics: a 90 Ω pair over a solid plane, ESD at the connector
- Routing a 208-part, 6-layer board region by region with a negotiated-congestion router, and
  fixing a crowded charge-pump IC by re-placing one capacitor and re-thinking two pins

| Spec | Value |
|---|---|
| Channels | 2 × BNC, 1.009 MΩ ∥ ≈ 20 pF, AC (1.6 Hz) / DC, ×1 or ÷10 (relays), gain 1 or 5 |
| Ranges (full scale) | ±0.10 / ±0.51 V (×1), ±1.0 / ±5.1 V (÷10) — ×10 more with a 10:1 probe |
| Sampling | 2 × AD9283 8-bit, up to 100 MSa/s, clocks from the FPGA PLL (25 MHz reference) |
| Analog bandwidth | ≈ 50 MHz estimated (ADA4817 stages + 33 Ω / 47 pF anti-alias) — not measured |
| FPGA | LFE5U-25F-6BG381C (24 k LUT, 126 KB block RAM ≈ 48 k samples/ch), 4 MB SPI config flash |
| PC link | USB-C → FT2232H: port A FT245 FIFO (≈ 8 MB/s), port B MPSSE JTAG (openFPGALoader) |
| Supplies | USB 5 V → 1.1 V and 3.3 V bucks, 2.5 V VCCAUX LDO, 3.0 V ADC LDO, ±4 V (LM27762) — ≈ 2.6 W |
| Board | 110 × 80 mm, 6 layers, 208 parts (178 top / 30 bottom), 707 vias, 0.12 mm clearance, 0.1 mm min track |
| Checks | ERC 0 · DRC 0 errors · unconnected 0 · schematic/board nets identical · all parts have 3D models |

| Top | Bottom |
|---|---|
| ![top](images/render-top.png) | ![bottom](images/render-bottom.png) |

![copper](images/pcb-copper.png)

Files: KiCad project in [`hardware/`](hardware), Gerbers/drill/BOM/placement and a full board STEP in
[`fabrication/`](fabrication).

> Status: **v1.0, design-checked, not yet built.** Before ordering: run the pin constraints through
> nextpnr/Diamond for the 25F (the KiCad symbol is the pin-compatible 85F one), order JLC's 6-layer
> impedance stack-up and set the USB pair width from it, and read Design notes §10.
