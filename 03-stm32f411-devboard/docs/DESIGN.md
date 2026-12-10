# 03 · STM32F411 USB-C Dev Board — Design Notes

🇮🇷 [فارسی](DESIGN.fa.md) · [Test plan](TEST_PLAN.md) · [Schematic PDF](schematic.pdf)

This is the first board in the series with a microcontroller. The circuit is small (35 parts), but it contains everything that every later MCU board repeats: power entry, a regulator, decoupling, a crystal, reset/boot, SWD, USB and an escape route out of a fine-pitch QFN. Learn it well here; projects 04–10 only add to it.

---

## 1. Block diagram

```
USB-C ──► PTC 500 mA ──► B5819W ──► +5V ──► AP2112K-3.3 ──► +3V3 ──► STM32F411CEU6 (VDD ×3, VDDA, VBAT)
  │  CC1/CC2: 5.1 kΩ to GND (sink)        │                                   │
  └─ D+/D− ──► USBLC6-2SC6 (ESD) ─────────┼──────────── PA11/PA12 (USB FS) ───┤
                                          └── header +5V pins                 ├── 25 MHz crystal (HSE)
                                                                              ├── SWD header (SWDIO/SWCLK/3V3/GND)
                                                                              ├── RST, BOOT0, KEY (PA0) buttons
                                                                              └── 2 × 20-pin headers, 0.9" apart
```

| Item | Value |
|---|---|
| MCU | STM32F411CEU6, Cortex-M4F, 100 MHz max, 512 KB flash, 128 KB RAM, UFQFPN-48 |
| Board | 55.88 × 30.48 mm, 4 layers, 1.6 mm (JLC04161H-7628 stack-up assumed) |
| Supply | USB-C 5 V (sink, default USB current) or +5 V on the header pins |
| 3V3 budget | ≈ 200 mA continuous for the whole board (limited by LDO heat, see §3) |
| Checks | ERC 0 · DRC 0 · unconnected 0 · schematic ↔ PCB parity 0 |

---

## 2. USB-C power entry

**CC resistors.** A USB-C *sink* must pull each CC pin to GND through **5.1 kΩ (Rd)**. The source sees Rd on one CC line, knows a device is attached and only then turns VBUS on. Without Rd a proper USB-C charger gives **0 V** — the most common USB-C mistake. Each CC pin needs its own resistor; tying CC1 and CC2 together to one resistor breaks cable-orientation detection (and e-marked cables).

**Both D+/D− pairs.** The receptacle has A6/A7 and B6/B7 so the plug works either way round. They are joined *right at the connector* (A6↔B6, A7↔B7) with short loops, so there is no long stub on either pair.

**PTC fuse (F1, 500 mA hold).** Protects the host port and the cable if something on the headers shorts. A PTC resets itself — good for a dev board that gets abused.

**Schottky diode D1 (B5819W).** Lets you power the board from the header +5V pin without back-feeding the PC's USB port. Cost: ≈ 0.3–0.45 V drop, so +5V is really ≈ 4.6 V. That is fine because the LDO only needs ≈ 3.6 V.

**ESD (U2 USBLC6-2SC6).** Placed immediately behind the connector so a discharge is clamped before it travels across the board. Its pinout is *flow-through* (I/O1 on pins 1/6, I/O2 on 3/4): the data lines pass straight through the package.

---

## 3. 3.3 V regulator and its thermal limit

AP2112K-3.3: 600 mA, low dropout (≈ 250 mV at 600 mA, reported), stable with ceramic capacitors (C1/C2 10 µF). EN is tied to VIN.

The current limit that matters is **heat**, not the 600 mA rating. SOT-23-5 has \(\theta_{JA} \approx 250\,^\circ\mathrm{C/W}\) (typical, depends on copper):

\[
P = (V_{in} - V_{out})\, I = (4.6 - 3.3)\,\mathrm{V} \times 0.2\,\mathrm{A} = 0.26\,\mathrm{W}
\quad\Rightarrow\quad \Delta T \approx 0.26 \times 250 = 65\,^\circ\mathrm{C}
\]

So ≈ 200 mA of total 3.3 V load is the practical continuous maximum. The MCU itself uses only ≈ 25–35 mA at 96 MHz with USB running. Powering a Wi-Fi module or LED strip from the 3V3 header pins is *not* a good idea on this board.

---

## 4. Decoupling — why each capacitor is where it is

| Pin(s) | Capacitor | Why |
|---|---|---|
| VDD 24 / 36 / 48 | 100 nF each (C4, C5, C6) | high-frequency current for the core and I/O switching; each one sits **next to its pin**, connected with a short trace before going to the plane |
| +3V3 bulk | 4.7 µF (C8) + 1 µF (C3) | slower load steps; also the LDO output capacitor C2 |
| VDDA 9 | 1 µF + 100 nF (C9, C10) | the ADC reference/supply; ST asks for 1 µF + 10 nF/100 nF |
| VCAP1 22 | 4.7 µF low-ESR (C11) | output of the **internal 1.2 V core regulator**. Required — without it the chip will not start reliably. Not connected to any other net |
| VBAT 1 | 100 nF (C12) via R4 0 Ω to +3V3 | no backup battery on this board; R4 lets you cut it and add a coin cell |
| NRST 7 | 100 nF (C17) | filters reset noise; the internal pull-up (≈ 40 kΩ) plus this capacitor give a clean power-on reset |

**VDDA tied to +3V3 directly** (no ferrite). A ferrite + capacitor filter on VDDA is only worth it when the ADC must reach full 12-bit accuracy with noisy digital loads; a bad ferrite choice can resonate and make it *worse*. A dev board gets the simple, reliable version.

The 4-layer stack-up does **not** add useful decoupling. The plane pair capacitance is tiny:

\[
C = \frac{\varepsilon_0 \varepsilon_r A}{d} = \frac{8.85\times10^{-12} \times 4.4 \times 1.70\times10^{-3}\,\mathrm{m^2}}{1.07\times10^{-3}\,\mathrm{m}} \approx 62\,\mathrm{pF}
\]

(L2–L3 are separated by the ≈ 1.07 mm core.) The planes help because they give **low-inductance distribution and a return path under every signal**, not because they are a capacitor.

---

## 5. HSE crystal: 25 MHz, and why the load capacitors are 12 pF

**Why 25 MHz.** The F411 must produce exactly **48 MHz for USB**. With a 25 MHz crystal:

\[
f_{VCO} = 25\,\mathrm{MHz} \cdot \frac{N}{M} = 25 \cdot \frac{192}{25} = 192\,\mathrm{MHz},\qquad
f_{SYS} = \frac{192}{P=2} = 96\,\mathrm{MHz},\qquad f_{USB} = \frac{192}{Q=4} = 48\,\mathrm{MHz}
\]

(96 MHz rather than 100 MHz because 100 MHz cannot give an exact 48 MHz.) The internal RC (HSI) is not accurate enough for USB.

**Load capacitors.** The crystal is specified for \(C_L = 10\,\mathrm{pF}\). The two capacitors are in series as seen by the crystal, plus the stray capacitance of pins and traces (≈ 3–5 pF):

\[
C_L = \frac{C_1 C_2}{C_1 + C_2} + C_{stray}
\;\Rightarrow\; C_1 = C_2 = 2\,(C_L - C_{stray}) = 2\,(10 - 4) = 12\,\mathrm{pF}
\]

Using \(C_L\) itself (10 pF) for each capacitor — a very common mistake — would pull the frequency high by tens of ppm.

**Oscillator gain margin — check the crystal's ESR.** ST's AN2867 asks for

\[
g_{m,crit} = 4\,\mathrm{ESR}\,(2\pi f)^2\,(C_0 + C_L)^2 < G_{m,crit\,max}
\]

With \(f = 25\,\mathrm{MHz}\), \(C_0 = 2\,\mathrm{pF}\), \(C_L = 10\,\mathrm{pF}\) and ESR = 60 Ω: \(g_{m,crit} \approx 0.85\,\mathrm{mA/V}\). With ESR = 80 Ω it becomes ≈ 1.14 mA/V. The F4 oscillator is specified at about 1 mA/V (reported), so a **2016 crystal with ESR ≤ 60 Ω** is required. Small crystals have higher ESR — this is the hidden cost of the tiny package. If a low-ESR 2016 part is not available, use a 3225 crystal (ESR ≈ 40–50 Ω). ⚠ The exact ESR of the chosen part (Yangxing X2016, 25 MHz, CL 10 pF) is **not verified** — check before ordering.

**No LSE (32.768 kHz).** PC14/PC15 are left unconnected. An RTC crystal is rarely used on a dev board and it would occupy two header-capable pins next to the most crowded corner.

**Layout.** The crystal sits right next to OSC_IN/OSC_OUT (pins 5/6), load capacitors next to the crystal, crystal GND pads (2 and 4) go straight down to the GND plane with vias. No signal crosses the crystal area on any layer.

---

## 6. Reset, BOOT0 and the user button

- **SW1 RST** pulls NRST to GND.
- **BOOT0** has a 10 kΩ pull-down (R5) → normal boot from flash. Holding **SW2** while pressing RST starts the **ROM bootloader**, which supports **USB DFU** on PA11/PA12. So the board can be programmed with nothing but a USB-C cable (`dfu-util` or STM32CubeProgrammer). The F411 bootloader detects the HSE frequency automatically (reported in AN2606).
- **SW3 KEY** on PA0 pulls to GND → enable the internal pull-up in firmware; pressed = 0.
- **D3** (PC13) is driven *low* to light (PC13 can only sink a few mA — ST limits PC13–PC15 to 3 mA). R6 = 1 kΩ gives \((3.3 - 2.8)/1000 \approx 0.5\,\mathrm{mA}\): dim but within the limit. D2 shows +3V3.

---

## 7. Why 4 layers

| Layer | Use |
|---|---|
| F.Cu | components, signals, GND pour |
| In1.Cu | **solid GND plane** (nothing routed) |
| In2.Cu | **+3V3 plane** |
| B.Cu | signals, GND pour |

- For a small board, JLCPCB's 4-layer price is close to 2-layer, and it removes most layout problems: every signal on F.Cu has its return current right underneath on In1.
- 0.5 mm-pitch QFN pins must escape in a 2.4 mm-wide zone; with power on a plane you do not need to route 3V3 to five pins through that zone.
- USB at 12 Mbit/s does **not** need impedance control here. The critical length (where a trace starts to behave as a transmission line) for an edge of \(t_r \approx 4\,\mathrm{ns}\) is

\[
l_{crit} \approx \frac{t_r}{6\,t_{pd}} = \frac{4000\,\mathrm{ps}}{6 \times 6\,\mathrm{ps/mm}} \approx 110\,\mathrm{mm}
\]

  and our D+/D− traces are ≈ 40 mm. Length mismatch between D+ and D− is ≈ 3 mm (≈ 20 ps) against a bit time of 83 ns — irrelevant at full-speed. (USB High-Speed, 480 Mbit/s, is a different story — see project 08.)

---

## 8. Pinout decision: planar, not Black-Pill compatible

The popular "Black Pill" uses the same chip, but its header order forces many crossings around the QFN. Here the header order **follows the physical pin order around the package**, so almost every signal escapes on F.Cu without crossing another one:

**J3 (top, left → right):** +5V, GND, +3V3, PB0, PA7, PA6, PA5, PA4, PA3, PA2, PA1, PA0, NRST, PC13, PB9, PB8, PB7, GND, +3V3, +5V

**J2 (bottom, left → right):** +5V, GND, +3V3, PB1, PB2, PB10, PB12, PB13, PB14, PB15, PA8, PA9, PA10, PA15, PB3, PB4, PB5, PB6, GND, +3V3

**J4 SWD:** 3V3, SWDIO, SWCLK, GND

Rows are 0.9" apart (fits a breadboard with one free row each side). USB pins PA11/PA12 and the SWD pins are not on the long headers.

---

## 9. Layout lessons from routing a 0.5 mm QFN

These cost hours on this board; they are worth remembering:

1. **Put the QFN centre on the routing grid** (here 0.25 mm). Then pad centres land on the grid and fan-out stubs are straight.
2. **Fan out first.** A 1.25 mm straight stub outward from each pad, before any other routing. Everything else connects to the stub end.
3. **Parallel 45° tracks do not fit at 0.5 mm pitch.** Two horizontal tracks at 0.5 mm pitch with 0.2 mm width have 0.3 mm gap. Turn both by 45° and the perpendicular spacing becomes \(0.5/\sqrt{2} = 0.354\,\mathrm{mm}\), i.e. only a 0.154 mm gap — a DRC error. Leave the row horizontally, then turn in **nested L-shapes**: the lowest pin turns first (innermost column), the next pin goes one column further (0.5 mm), etc.
4. **A via cannot sit between two neighbouring pin rows.** A 0.6 mm via needs 0.6 mm from the centre of the next 0.2 mm track; neighbouring rows are 0.5 mm apart. So a pin that must change layer (here BOOT0, in the middle of the right side) has to wait until its neighbours have turned away, then jog diagonally to a via.
5. **Pin-order planning beats routing effort.** The right side was solved by grouping pins 38–42 to the bottom header and 43/45/46 to the top header *in the same order as the package pins*, and moving the PC13 LED next to the SWD header so it did not need to cross them.
6. Keep the area directly around the QFN free of passives other than decoupling caps; every 0402 in the escape zone blocks 3–4 signals.

A custom DRC rule (`hardware/stm32f411-devboard.kicad_dru`) allows C14 to sit 0.11 mm inside the (generous) courtyard of the 2016 crystal. The component bodies do not touch; the exception is documented instead of hidden.

---

## 10. Verified vs. not verified

| Verified (design check) | Not verified |
|---|---|
| ERC 0, DRC 0, parity 0, all nets connected | Board not built or measured |
| STM32F411CEU6 pinout = KiCad official symbol + ST UFQFPN48 package | Crystal ESR ≤ 60 Ω (see §5) |
| PLL math for 48 MHz USB | LCSC stock/codes for D3, F1, SW1–3, Y1, headers (BOM marks them empty) |
| Load-cap and LDO thermal calculations | MCU 3D model missing in render (cosmetic) |
| CC pull-downs, VCAP1, VDDA, BOOT0 per ST AN4488 checklist | USB enumeration and DFU in practice |

## 11. Ideas for v1.1
- 3225 crystal with guaranteed low ESR, or an 8 MHz crystal (more margin)
- Higher-current 3.3 V (e.g. a small buck) if the headers must power modules
- Optional LSE footprint, QSPI/SPI flash footprint on the back side
- Black-Pill-compatible variant as a separate configuration
