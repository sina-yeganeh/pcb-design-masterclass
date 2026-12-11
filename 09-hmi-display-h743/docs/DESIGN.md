# 09 · HMI Controller — Design Notes

## 1. Architecture

```
 24 V ─► SS36 ─► 1 A fuse ─► SMAJ33A ─► LMR36510 buck 5.3 V ─► SS34 ─┐
                                                                    ├─► +5V ─► TLV62569 ─► +3V3 ─► MCU, SDRAM, QSPI, panel logic
 USB-C VBUS ──────────────────────────────────────────────► SS34 ──┘      ├─► TPS61165 backlight boost (LED+ up to 38 V)
                                                                          └─► TJA1051 CAN (VCC 5 V, VIO 3.3 V)
 STM32H743ZI ─ FMC ─► 32 MB SDRAM      ─ LTDC ─► 40-pin RGB FPC ─ panel
             ─ QSPI ─► 16 MB NOR        ─ I2C4 ─► 6-pin CTP FPC (GT911)
             ─ FDCAN2 ─► TJA1051 ─┐     ─ USART2 + DE ─► THVD1450 ─┐
                                  └──────── 6-pin terminal ◄────────┘  (24V, GND, CANH, CANL, A, B)
```

Why this MCU: the H743 has a TFT controller (LTDC) that reads the frame buffer by DMA and drives
the panel with no CPU time, a 2-D graphics accelerator (DMA2D) that fills, blends and converts pixel
formats, an SDRAM controller (FMC) and a memory-mapped QSPI — the four blocks a GUI needs. An
LQFP-144 is used instead of a BGA so the board stays 4-layer and hand-reworkable.

## 2. Power

| Rail | Source | Load (est.) | Notes |
|---|---|---|---|
| VIN | 9–36 V terminal | 3–4 W | SS36 reverse protection, 0466001 1 A fast fuse, SMAJ33A TVS |
| +5V3 | LMR36510 buck 400 kHz | ≤ 1 A | \(V_{out} = 1.0\,\text{V}\,(1 + 100\text{k}/23.2\text{k}) = 5.31\,\text{V}\) |
| +5V | SS34 OR of +5V3 and VBUS | ≈ 0.75 A | ≈ 4.95 V from the buck, ≈ 4.65 V from USB |
| +3V3 | TLV62569 buck from +5V | ≈ 0.45 A | \(0.6\,\text{V}\,(1 + 453\text{k}/100\text{k}) = 3.32\,\text{V}\) |
| +3V3A | ferrite + 1 µF + 100 nF | ADC / VREF+ | VREF+ tied to VDDA |
| VBAT | BAT54C OR of +3V3 and CR1220 | µA | RTC + backup registers keep time when off |

- **Why 5.3 V and two Schottky diodes**: the diode drop (~0.35 V) brings the buck to ≈ 4.95 V on +5V,
  just above the ≈ 4.65 V that USB gives through its diode — so whenever 24 V is present the buck
  carries the load and USB is reverse-biased; nothing back-feeds a PC's VBUS. The CAN transceiver
  (VCC 4.5–5.5 V) is in spec from the buck; from USB alone it is at its lower edge (bench use only).
- **Input UVLO**: EN divider 100 k / 20 k: \(V_{on} = 1.263\,(1 + 100/20) \approx 7.6\,\text{V}\) — the
  buck does not start on a sagging supply and draw high current.
- **Why a 65 V buck for a 24 V supply**: a 24 V cabinet line carries load-dump and inductive spikes.
  The SMAJ33A clamps at ≈ 53 V at its rated pulse current — above a 36 V part's rating but inside
  the LMR36510's 65 V. The fuse opens if a sustained over-voltage keeps the TVS conducting.
- **Inductor**: \(\Delta I_L = (V_{in} - V_{out})\,D / (L f)\) with \(D = V_{out}/V_{in}\): 0.25 A at 9 V,
  0.47 A at 24 V, 0.51 A at 36 V for 22 µH at 400 kHz → peak 1.26 A at full load, inside the
  SRN6045TA's saturation rating.
- **Backlight**: TPS61165 regulates the LED string current through FB (0.2 V):
  \(I_{LED} = 0.2\,\text{V}/R_{16}\) → 20 mA with 10 Ω. Change R16 for your panel (5 Ω → 40 mA).
  Inductor peak \(\approx P/(\eta V_{in}) + \Delta I/2 \approx 0.35\,\text{A}\) for 0.8 W (20 V × 40 mA).
  PWM on CTRL (TIM3_CH3) dims it; R15 keeps it off while the MCU is in reset. The chip's 38 V
  over-voltage limit protects it when the panel is unplugged.

## 3. The SDRAM (FMC)

MT48LC16M16A2P-6A: 4 banks × 8192 rows × 512 columns × 16 bit = 32 MB, 166 MHz grade, run at
100 MHz (SDCLK = HCLK/2 with HCLK = 200 MHz).

| FMC setting | Value | Why |
|---|---|---|
| Column / row / banks / width | 9 / 13 / 4 / 16 bit | from the part's organisation |
| CAS latency | 2 | −6A meets CL2 at 100 MHz |
| Refresh count | 761 | \(64\,\text{ms}/8192 \times 100\,\text{MHz} - 20\) |
| Read burst / pipe delay | enabled / 0 | |

- **Bandwidth**: an 800 × 480 RGB565 panel at 60 Hz reads \(800 \times 480 \times 2 \times 60 = 46\,\text{MB/s}\)
  — about a quarter of the SDRAM's ≈ 200 MB/s peak, leaving room for DMA2D drawing into a second
  (back) buffer: double buffering needs 2 × 768 kB of the 32 MB.
- **The clock** leaves the MCU through R8 = 22 Ω at the pin (series termination: the source
  impedance plus 22 Ω ≈ the trace impedance, so the reflection from the SDRAM's input dies at the
  source). The clock trace is 44 mm, the data lines 20–40 mm: the skew (≈ 0.1 ns) is ~1 % of the
  10 ns period, so no length matching is needed at 100 MHz.
- **The pin swap (the key layout decision)**: an SDRAM stores whatever bit pattern it is given, so
  the data lines can be permuted freely **inside a byte lane**, and the two byte lanes can be
  swapped if their masks (DQML/DQMH) are swapped with them. Address lines cannot be swapped — the
  mode register is written through them. The first wiring (FMC D0→DQ0 …) left 14–17 nets in
  conflict after two routing passes. Re-wiring FMC D8–D15 (PE11–PE15, PD8–PD10) to the SDRAM
  pins *facing* those MCU pins (DQ7…DQ0 in order) and FMC D0–D7 to the far row (DQ8–15, with
  NBL0→DQMH and NBL1→DQML) made the bus almost planar. Firmware sees no difference.

## 4. Display (LTDC) and touch

- RGB565: R3–R7, G2–G7, B3–B7 to the panel's top bits; the panel's unused LSBs (R0–R2, G0–G1,
  B0–B2) are tied to GND — full white becomes 0xF8/0xFC/0xF8 (97–98 %), invisible in practice.
- Pixel clock (PG7) through R10 = 22 Ω at the source, for the same reason as the SDRAM clock;
  800 × 480 @ 60 Hz needs ≈ 33 MHz.
- DISP (PE4) is pulled low by R11: the panel stays blank until firmware has a picture ready.
- Resistive touch: X+ PA0 (ADC1_INP16), Y+ PA1 (ADC1_INP17), X− PC0, Y− PC1 (ADC123_INP10/11):
  drive one axis as a voltage divider with GPIOs, read the other with the ADC.
- Capacitive touch: I2C4 (PD12/PD13) with 2.2 kΩ pull-ups, INT on PD11 (EXTI), RST on PG3; R14 holds
  the controller out of reset. The GT911 picks its I2C address from INT's level at reset.

## 5. Field bus

- **CAN-FD**: TJA1051T/3 (5 Mbit/s data phase), VCC 5 V, VIO 3.3 V so its logic pins match the MCU.
  S (silent) on PG9 with a pull-down: the node listens only, never drives the bus, until firmware
  says so. NUP2105L bus ESD.
- **RS-485**: THVD1450 runs from 3.3 V, has ±18 kV IEC ESD and fail-safe receivers built in. DE and
  /RE are tied and driven by USART2's hardware DE (PD4) — the UART turns the driver on and off at
  exactly the right bit time. R22 keeps the driver off during reset, so a booting HMI never jams
  the bus. SM712 (−7/+12 V asymmetric TVS, the RS-485 common-mode range) on A/B.
- **Termination**: one 120 Ω per bus, switched in by SW2 only on the two physical ends of the line.

## 6. Connectors — check against your panel

| 40-pin RGB FPC (J1) | 1 LED−, 2 LED+, 3 GND, 4 VDD 3.3 V, 5–12 R0–R7, 13–20 G0–G7, 21–28 B0–B7, 29 GND, 30 PCLK, 31 DISP, 32 HSYNC, 33 VSYNC, 34 DE, 35 NC, 36 GND, 37 X+, 38 Y−, 39 X−, 40 Y+ |
|---|---|
| 6-pin CTP FPC (J2) | 1 VDD 3.3 V, 2 SCL, 3 SDA, 4 INT, 5 RST, 6 GND |
| Terminal J4 | 1 24 V, 2 GND, 3 CANH, 4 CANL, 5 RS-485 A, 6 RS-485 B |

The 40-pin layout is the common one of 4.3" 480 × 272 and many 5"/7" 800 × 480 RGB panels; some
panels reverse the pin order or put LED± elsewhere, and the 6-pin touch connectors vary even more.
Read the panel datasheet before ordering; a mirrored panel needs only a reversed-contact FPC cable
or a footprint swap.

## 7. Clocks

- HSE 25 MHz, CL = 10 pF: load caps \(C = 2(C_L - C_{stray}) \approx 2(10 - 4) = 12\,\text{pF}\).
  Oscillator margin (AN2867): \(g_{m,crit} = 4\,ESR\,(2\pi f)^2 (C_0 + C_L)^2 = 0.83\,\text{mA/V}\) with
  ESR 50 Ω, C0 3 pF — below the H7's 1.5 mA/V limit.
- LSE 32.768 kHz Epson X1A0000610006 (FC-12M class, 2012, LCSC C99009 — replaces ABS06, which JLCPCB no longer stocks), CL = 7 pF → 10 pF caps. \(g_{m,crit} = 1.05\,\mu\text{A/V}\) (ESR 90 kΩ): above
  the *medium-low* drive (0.75 µA/V) — **set RCC LSEDRV = medium-high (1.7 µA/V)** in firmware, or
  the RTC may not start on some boards.

## 8. Layout

| Layer | Use |
|---|---|
| F.Cu | SDRAM data D8–D15 + NE0/NRAS (direct), crystals, LCD lines from the top/right pins, power |
| In1.Cu | **solid GND, no tracks** — the reference for everything on F.Cu |
| In2.Cu | SDRAM address/control and the other byte lane, LCD lines from the bottom/left pins, GND fill |
| B.Cu | decoupling capacitors (under the MCU and the SDRAM), crossing signals, GND fill |

- **Decoupling on the back**: one 100 nF under each VDD pin pair, inside the pin ring, reached by a
  via 1.6–2.5 mm in from the pad; the via is the only inductance between pin and capacitor. The
  SDRAM's seven supply pins get the same treatment between its pin rows.
- **SDRAM routing method**: (1) fan-out vias just outside the MCU pins and above/inside the SDRAM
  rows for every net of the "inner" group; (2) route that group on In2/B only, terminals at the
  vias; (3) route the "direct" group on F only. Each sub-problem is close to planar and the
  negotiated router finished each in under 2 minutes; a free 3-layer search of all 40 nets had left
  14–17 in conflict.
- **Lesson — route the crystals first**: the first full pass routed SDRAM address lines on F.Cu
  between the crystals and the MCU and enclosed the oscillator pins. Crystals, then buses.
- **Lesson — enclosed pins**: after the two buses, seven MCU pins (NRST, CAN_TX, DBG_TX, …) had no
  free escape. A global rip-up of everything except the SDRAM group (93 nets) fixed it in two runs.
- Fine-pitch work used a 0.25 mm grid (LQFP pins sit on it) and 0.1 mm for the last nets.

## 9. Checks performed

- ERC 0; DRC 0 errors / 0 warnings; 0 unconnected; schematic ↔ board parity clean (kicad-cli 9.0.7).
- Every footprint has a 3D model (buzzer body generated: 8.5 × 8.5 × 4.0 mm per CUI drawing).
- Supply copper: +3V3 from L2 to the farthest MCU VDD pin 102 mΩ → ≈ 30 mV at 0.3 A (≈ 1 %);
  +5V D3 → U2 7 mΩ; tracks: Power class 0.5 mm, Supply 0.3 mm, signals 0.15 mm / 0.15 mm.
- Pinouts checked against the symbol pin tables and, for TPS61165 (DBV), against TI's datasheet
  (pin 1 VIN, 2 CTRL, 3 SW, 4 GND, 5 COMP, 6 FB, reported by the datasheet page).

## 10. Firmware notes

- Clock tree: HSE 25 MHz → PLL1 400 MHz (VOS1) or 480 MHz (VOS0); FMC from HCLK/2.
- MPU: mark the SDRAM region as normal, write-back cacheable for the CPU and clean the D-cache
  before DMA2D/LTDC read a buffer (or make the frame buffers non-cacheable).
- OTG_FS VBUS sensing must be **disabled** (PA9 is LCD_R5).
- USART2 in RS-485 mode (DEM bit) with DE on PD4; FDCAN2 on PB12/PB13.
- LSEDRV = medium-high (see §7).

## 11. Known limitations (v1.0)

- In2 carries signals, so B.Cu tracks reference a GND fill that has slots (the stack-up's In2–B gap
  is the thin one). Sensitive nets (crystals, clocks) are on F over the solid In1 plane; the 94
  slot crossings found are on slow or low-edge-rate nets and the USB FS pair (12 Mbit/s).
- +3V3 is distributed by 0.3 mm tracks, not a plane: ≈ 1 % drop at full load — fine for this
  current, but a v2 with a 6-layer stack would give +3V3 its own plane.
- With USB power only, the CAN transceiver supply is ≈ 4.65 V (TJA1051 minimum 4.5 V): use USB for
  bench work and the 24 V input in the field.
- The panel and touch connector pinouts must be confirmed for the chosen display.
- Not built or measured: all electrical figures are calculations.
