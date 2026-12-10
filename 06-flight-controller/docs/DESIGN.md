# 06 · STM32H743 Flight Controller — Design Notes

## 1. Block diagram

```
 4-in-1 ESC (J1, bottom)                                   USB-C (J2) ─ USBLC6 ─┐
  VBAT ──┬─ LMR33630B buck 1.4 MHz ── +5V ──┬── TPS62160 ── +3V3 ── MCU, flash, baro │
         │   (UVLO 5.6 V)                    ├── LP5907 ──── +3V3_IMU ── ICM-42688-P │
         ├─ 100k/10k ── VBAT_SNS (PC5)       ├── RX / GPS / AUX connectors           │
         └──────────── VTX connector (J6)    └◄─ B5819W ◄── VBUS ───────────────────┘
  CURR ── 1k/100n ── PC4      TLM ── UART7 RX      M1–M4 ── TIM1 CH1–4

                    ┌──────────── STM32H743VIT6 (LQFP-100, 480 MHz) ───────────┐
 ICM-42688-P ─SPI1──┤ PA4–PA7, INT PB5 (EXTI), CLKIN PB1 (TIM3_CH4)            │
 BMP280 ────I2C2────┤ PB10/PB11                   USART1 PA9/10 ── J4 receiver  │
 W25Q128 ───SPI3────┤ PC10–12, CS PD3             USART2 PD5/6 + I2C1 PB6/7 ── J5 GPS
 TC2030 ────SWD─────┤ PA13/PA14, SWO PB3, NRST    USART3 PD8/9 + USART6 RX PC7 ── J6 VTX
 8 MHz crystal ─────┤ PH0/PH1                     TIM5 PA0–3 (M5–M8), TIM15 PE5 LED strip,
                    └──────────────────────────── PE3 buzzer, PE4/PC13 LEDs ── J7 AUX
```

## 2. Mechanics first
A flight controller is defined by its mechanics before its electronics:

- **30.5 × 30.5 mm M3 hole pattern** (the "30×30 stack"); board 38 × 38 mm. Holes are plain
  3.2 mm NPTH; the frame's rubber grommets do the soft mounting.
- **The ESC connector (J1) is on the bottom**, because the 4-in-1 ESC sits directly under the FC in
  the stack: the cable is 2–3 cm and does not cross the board.
- Every other connector sits on the **edge its cable comes from**: GPS and receiver at the front edge
  (they go to the top/back of the frame), USB-C and HD-VTX on the right, AUX on the left.
- The board is **double-sided**: top = MCU + connectors + LEDs, bottom = gyro, regulators, sensors and
  passives. Double-sided assembly costs more at the fab but is the only way to fit this function in
  38 × 38 mm (and it is what commercial FCs do).

## 3. The gyro is the reason the board exists
Everything about the ICM-42688-P placement is about **noise reaching the PID loop**:

1. **At the board centre** (150, 100 = the stack's centre). A gyro measures rotation rate everywhere
   the same, but the *accelerometer* off the rotation axis sees centripetal and tangential
   acceleration; at the centre that error is smallest and symmetric.
2. **Its own LDO (LP5907, 6.5 µV rms noise, high PSRR) fed from 5 V**, not from the MCU's 3.3 V buck.
   The gyro's analog front end turns supply ripple into rate noise. VDDIO stays on the MCU rail so
   the logic levels match.
3. **Its own SPI bus (SPI1)**: nothing else shares it, so a flash write or a baro read can never delay a
   gyro sample (Betaflight reads the gyro at 8 kHz; SPI runs up to 24 MHz on this part).
4. **Far from switching nodes**: the 5 V buck is in the opposite corner (≈ 15 mm), the 3.3 V buck in the
   other corner; no switching track runs under the gyro.
5. **Data-ready interrupt (INT1 → PB5, EXTI)** so the loop runs on the sensor's clock; **CLKIN** (pin 9)
   goes to a timer output (PB1) so an external 32 kHz reference can be supplied later.
6. Bypass exactly as the datasheet asks: VDD 2.2 µF + 100 nF, VDDIO 10 nF; RESV pin 7 to GND, the other
   RESV pins left open.

What the PCB cannot do: **mechanical isolation**. Soft-mount the stack, keep the frame stiff, and
filter in software (RPM filter + dynamic notch). Board resonance is measured with blackbox logs.

## 4. Power tree

### 4.1 Battery → 5 V: LMR33630B (36 V, 3 A, 1.4 MHz)
| Quantity | Formula | Value |
|---|---|---|
| Output | \(V_{out} = 1.0\,(1 + 100\,k/24.9\,k)\) | 5.016 V |
| UVLO (EN divider) | \(V_{on} = 1.2\,(1 + 100\,k/27\,k)\) | 5.64 V — the buck stays off below 2S |
| Inductor ripple, 6S full (25.2 V), L = 4.7 µH | \(\Delta I = \frac{(V_{in}-V_{out})\,D}{f\,L}\) | 0.61 A p-p (0.31 A at 2S) |
| Minimum on-time at 25.2 V | \(D/f = 0.198 / 1.4\,MHz\) | 142 ns (part limit ≈ 70 ns) ✔ |
| Output ripple, 2 × 22 µF (≈ 20 µF effective) | \(\Delta I/(8 f C)\) | ≈ 3 mV |

- **6S is the limit**: 25.2 V charged plus ESC regeneration spikes must stay below the regulator's 36 V
  rating (38 V abs. max). The ESC must have its **low-ESR bulk capacitor** (and ideally a TVS) at the
  battery pads. Do not use this FC above 6S.
- The exposed pad gets **5 thermal vias into the In1 ground plane** (placed by hand where the top side
  is free — the stock "ThermalVias" footprint put a copper slug under the VTX connector pads when the part
  sits on the bottom side).

### 4.2 5 V → 3.3 V: TPS62160 buck, not an LDO
The H743 at 480 MHz draws ≈ 150–250 mA. An LDO from 5 V would burn
\((5 - 3.3) \times 0.25 \approx 0.43\) W in a SOT package (≈ +100 °C); the buck wastes ≈ 0.1 W.
\(V_{out} = 0.8\,(1 + 470\,k/150\,k) = 3.307\) V.

### 4.3 Clean rails
- **+3V3A** (VDDA, VREF+): ferrite bead (220 Ω @ 100 MHz) + 1 µF + 2 × 100 nF — the ADC measures VBAT and
  current against this reference.
- **+3V3_IMU**: LP5907 from 5 V, 1 µF in/out; it loses only \((5-3.3) \times 6\,mA \approx 10\) mW.

### 4.4 USB power
VBUS → B5819W Schottky → +5 V, so the board (and receiver/GPS) runs from USB for configuration. Note:
with USB only, +5 V back-feeds the LMR33630's high-side body diode, so **VBAT reads ≈ 4.3 V on USB** —
normal for this class of board (Betaflight shows it as "USB powered"). The diode prevents the battery
side from back-powering the PC.

## 5. MCU support circuit
- **LDO supply mode only** (the H743 has no SMPS): VCAP1 and VCAP2 each get 2.2 µF directly at the pin.
- **8 MHz crystal** (3225, CL 12 pF): load caps \(C = 2\,(C_L - C_{stray}) = 2\,(12 - 3) = 18\) pF.
  Oscillator margin: \(g_{m,crit} = 4\,ESR\,(2\pi f)^2 (C_0 + C_L)^2 = 0.23\) mA/V for ESR = 100 Ω —
  well inside the H7 HSE driver's capability. USB needs an accurate 48 MHz, which is why the board uses a
  crystal and not the internal RC.
- **BOOT0** button (10 k pull-down) for DFU flashing over USB; **TC2030 SWD** with **SWO** (PB3) for
  trace output — the Tag-Connect cable needs no connector on the board.
- **Decoupling**: one 100 nF per VDD pin, all on the bottom directly under the pin's fan-out via. Measured
  copper from cap to pin: 0.5–4.9 mm.

## 6. Pin plan — by board edge
Pins were assigned *before* routing, by where each signal has to go:

| MCU side | Signals | Destination |
|---|---|---|
| Bottom (pins 26–50) | M1–M4 = PE9/11/13/14 (TIM1 CH1–4), ESC TLM = PE7 (UART7 RX), CURR = PC4, VBAT = PC5, IMU SPI1 = PA4–PA7, CLKIN = PB1, BARO I2C2 = PB10/11 | J1 (bottom edge), gyro + baro below |
| Right (51–75) | USB PA11/12, USB_DET PA8, RX USART1 PA9/10, VTX USART3 PD8/9 + SBUS USART6 RX PC7, SWDIO | J2, J4, J6 |
| Top (76–100) | GPS USART2 PD5/6 + I2C1 PB6/7, flash SPI3 PC10–12 + PD3, SWCLK, SWO PB3, BOOT0, **GYRO_INT PB5** | J5, flash, J3 |
| Left (1–25) | Buzzer PE3, LEDs PE4/PC13, LED strip PE5 (TIM15 CH1), M5–M8 PA0–PA3 (TIM5), HSE, NRST | J7 AUX, crystal |

**DShot and timers.** A motor output needs a *timer channel with DMA*. On F4/F7 boards that limits which
pins can be motors; the H7's **DMAMUX** routes any timer channel to any DMA stream, so the choice was
driven by geometry: TIM1 CH1–4 all sit on the bottom edge next to the ESC connector. The LED strip uses
its own timer (TIM15), because it runs at 800 kHz, not at the DShot rate.

**Layout lesson (again).** The gyro interrupt started on PB0 (bottom edge). It was the last connection the
router could not finish: the pin's escape ran straight into the gyro's SPI fan-out. Moving it to **PB5**, on
the top edge directly above the gyro, gave a straight 6 mm path. A GPIO used only as an interrupt is the
cheapest thing on the board to move — change the pin, not the board.

## 7. Stack-up and routing
| Layer | Use |
|---|---|
| F.Cu | MCU, connectors; signals; GND pour |
| In1.Cu | **solid GND plane — no tracks at all** (reference for F and In2) |
| In2.Cu | signals + the remaining area poured as +3V3 |
| B.Cu | gyro, regulators, passives; signals; GND pour |

- Rules (JLCPCB 4-layer capable): 0.15 mm track / 0.15 mm gap, vias 0.45/0.2 mm; supplies 0.3 mm (3.3 V)
  and 0.5–0.8 mm (VBAT, 5 V, SW node). 325 vias, of which 80 are ground stitching.
- Routing: ground pads first (one via each into In1), the MCU's VDD/VSS pins fanned **inward** to vias so the
  outer ring stays free for signals, then a negotiated-congestion search over 66 nets on three layers,
  then exact rip-up for the last few, then a review pass.
- **Review numbers** (from the routed board):

| Check | Result |
|---|---|
| VBAT J1 → VTX connector, 1.2 A | narrowest 0.5 mm, drop 8 mV |
| VBAT J1 → buck input, 0.8 A | 0.8 mm, drop 3 mV |
| +5 V inductor → AUX (LED strip), 1 A | 0.5 mm, drop 79 mV — AUX 5 V rated 1 A |
| +5 V → receiver / GPS / 3.3 V buck | drops 35 / 13 / 40 mV |
| USB D+ / D− | 15.0 / 15.3 mm (0.2 mm mismatch; irrelevant at 12 Mbit/s) |
| Crystal OSC_IN / OSC_OUT | 3.3 / 5.7 mm, on the bottom, no switching copper nearby |
| Decoupling cap → pin copper | 0.5–4.9 mm |

## 8. Sensing
- **VBAT**: 100 k / 10 k → \(V_{adc} = V_{bat}/11\): 25.2 V → 2.29 V; full scale 36.3 V; 230 µA load.
  Betaflight `vbat_scale = 110`. 100 nF gives the ADC's sample capacitor a stiff source.
- **Current**: the ESC's analog current output through 1 k / 100 nF (\(f_c\) = 1.6 kHz anti-alias).
  The scale depends on the ESC.

## 9. Draft Betaflight resource map (untested)
```
resource MOTOR 1 E09
resource MOTOR 2 E11
resource MOTOR 3 E13
resource MOTOR 4 E14
resource MOTOR 5 A00
resource MOTOR 6 A01
resource MOTOR 7 A02
resource MOTOR 8 A03
resource LED_STRIP 1 E05
resource BEEPER 1 E03
resource LED 1 E04
resource LED 2 C13
resource SERIAL_TX 1 A09
resource SERIAL_RX 1 A10
resource SERIAL_TX 2 D05
resource SERIAL_RX 2 D06
resource SERIAL_TX 3 D08
resource SERIAL_RX 3 D09
resource SERIAL_RX 6 C07
resource SERIAL_RX 7 E07
resource I2C_SCL 1 B06
resource I2C_SDA 1 B07
resource I2C_SCL 2 B10
resource I2C_SDA 2 B11
resource SPI_SCK 1 A05
resource SPI_SDI 1 A06
resource SPI_SDO 1 A07
resource SPI_SCK 3 C10
resource SPI_SDI 3 C11
resource SPI_SDO 3 C12
resource GYRO_CS 1 A04
resource GYRO_EXTI 1 B05
resource GYRO_CLKIN 1 B01
resource FLASH_CS 1 D03
resource ADC_BATT 1 C05
resource ADC_CURR 1 C04
resource USB_DETECT 1 A08
set vbat_scale = 110
set baro_bustype = I2C
set baro_i2c_device = 2
set baro_hardware = BMP280
```
LEDs are active-low (the pin sinks the current); the buzzer pin drives a MOSFET gate (active-high).

## 10. Verified vs. not verified
| Item | Status |
|---|---|
| ERC, DRC, unconnected, schematic parity | 0 errors — KiCad 9 |
| Courtyards | no overlaps (fixed by a placement pass before routing) |
| 3D | every physical part has a loading 3D model; board STEP in `fabrication/` |
| ICM-42688-P land pattern | **arrangement from the datasheet as reported by web sources** (CCW 4-3-4-3, 0.5 mm); the Bosch LGA-14 land pattern is used — compare with DS-000347 §14 before ordering |
| 8 MHz crystal MPN / CL | **not confirmed** — choose a 3225 crystal with CL 12 pF, ESR ≤ 100 Ω and keep 18 pF caps |
| H743 alternate functions | from the ST AF table as commonly used on H743 FCs; confirm in CubeMX before ordering |
| LCSC codes | not filled in; MPNs are given for every part |
| Buck stability, gyro noise, thermal | calculations only; to be measured (Test plan) |

## 11. Ideas for v1.1
- DPS310 / BMP388 baro (lower noise) with a foam cover; second gyro footprint (dual-gyro averaging)
- 10 V / 2 A BEC for analog VTX + cameras; analog OSD (AT7456E) for analog systems
- TVS (SMBJ33A class) at VBAT, current-sense shunt on board for stand-alone use
- microSD blackbox (SDMMC1) instead of 16 MB NOR flash
- Panelise with mouse-bites and add fiducials for assembly
