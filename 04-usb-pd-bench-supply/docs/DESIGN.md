# 04 · USB-C PD Bench Power Supply — Design Notes

🇮🇷 [فارسی](DESIGN.fa.md) · [Test plan](TEST_PLAN.md) · [Schematic PDF](schematic.pdf)

A programmable bench supply that takes power from any USB-C PD charger (5–20 V) and delivers **1.0–19 V, 0–3 A** with a real constant-current (CC) limit. An STM32G0B1 negotiates the PD contract itself (built-in **UCPD** peripheral), sets voltage and current with its two DAC channels, measures everything with its ADC and talks to a PC over USB on the same connector.

---

## 1. Architecture

```
USB-C ─► TVS ─► [VBUS_C] ─► Q1 (OVP switch, driven by TCPP01) ─► [VBUS_SYS 5–20 V] ─► LMR33630 sync buck ─► [VBUCK] ─► 10 mΩ shunt ─► OUT+
  │CC1/CC2                         │                                                     ▲ FB                     │INA181 (×50)
  └► TCPP01-M12 (CC OVP, dead-battery Rd) ─► STM32G0B1 UCPD                              │                          ▼
                                   └► LMR51430 ─► +3V3 (always on)        DAC1 (VSET) ─► R12 ─┤◄─ diode ◄─ TLV9061 CC error amp ◄─ DAC2 (ISET)
OUT− ─► Q2 low-side output switch ─► GND
```

| Item | Value |
|---|---|
| Input | USB-C PD sink, 5 / 9 / 15 / 20 V fixed PDOs (PPS possible in firmware) |
| Output | 1.0 – 19.2 V, 0 – 3 A (limited by the charger's PDO), CV / CC |
| Main converter | LMR33630ADDA, 36 V / 3 A synchronous buck, 400 kHz |
| MCU | STM32G0B1CBT6: UCPD, USB FS device, 2 × 12-bit DAC, 12-bit ADC |
| UI | 0.96" I²C OLED header, EC11 encoder, ON/OFF key, OUT and CC LEDs |
| Board | 100 × 70 mm, 4 layers (F sig/power · In1 GND · In2 +3V3 · B sig) |
| Checks | ERC 0 · DRC 0 · unconnected 0 · parity 0 |

---

## 2. USB-C PD input and why the TCPP01-M12 is there

**PD negotiation by the MCU.** The STM32G0 UCPD peripheral contains the CC line PHY (BMC encoder/decoder), the Rd resistors and the PD packet logic. With ST's USB-PD stack the firmware reads the charger's capabilities and requests e.g. 20 V / 3 A. No separate PD controller chip is needed — but you inherit two hardware problems:

1. **Dead battery.** Before the MCU runs, *something* must present Rd on CC, otherwise the charger never turns VBUS on and the MCU never gets power. The TCPP01 presents dead-battery Rd while its `DB` pin is low (pulled down by R4). After boot, the MCU drives `DB` high and its own UCPD takes over. The STM32's own dead-battery pins (DBCC1/2, PA9/PA10) are therefore *not* used here; they are tied to GND through R33.
2. **CC short to VBUS.** In the receptacle CC (A5/B5) sits right next to VBUS (A4/B4). A tilted plug can put 20 V on CC — the STM32 pin would die instantly. TCPP01 clamps CC (connector side CC1c/CC2c → MCU side CC1/CC2) and survives up to 22 V.

**VBUS over-voltage protection.** TCPP01 drives the gate of Q1 (CSD17581Q3A, 30 V). Its VBUS_CTRL pin compares a divider against ≈ 1.27 V (reported):

\[
V_{OVP} = 1.27\,\mathrm{V}\left(1 + \frac{R_1}{R_2}\right) = 1.27 \left(1 + \frac{100\,\mathrm{k}}{6.2\,\mathrm{k}}\right) \approx 21.8\,\mathrm{V}
\]

just above the 20 V PDO + 5 % tolerance (21 V). Q1 is placed with its **drain on the connector side**: the body diode then blocks current from the connector into the system when Q1 is off. Placing it the other way round makes the OVP switch useless.

**TVS D1 (SMAJ22A).** Stand-off 22 V (does not conduct at 21 V), clamps hot-plug ringing. Its clamp voltage (≈ 35 V at full surge current) stays below the 36 V rating of both regulators.

**Input capacitance before the switch is kept ≤ 10 µF** (1 µF + 4.7 µF on VBUS_C): the USB-C specification limits sink capacitance at attach. The big 2 × 10 µF buck input capacitors are behind Q1.

**All four VBUS pins are used.** The 16-pin receptacle has two VBUS pads; each contact is rated about 1.25 A, so at 3 A both pads must carry current. The upper pad feeds Q1 directly; the lower pad is linked through a 0.8 mm B-layer track with two vias at each end.

---

## 3. 3.3 V rail — from the connector, always on

LMR51430 (36 V, SOT-23-6) powers the MCU, TCPP01 and the analog parts. It is fed from **VBUS_C, before Q1**, because Q1 only turns on after the MCU is running — otherwise there is a chicken-and-egg deadlock.

\[
V_{OUT} = V_{FB}\left(1 + \frac{R_5}{R_6}\right) = 0.6 \left(1 + \frac{100\,\mathrm{k}}{22.1\,\mathrm{k}}\right) = 3.31\,\mathrm{V}
\]

(\(V_{FB} = 0.6\) V reported.) A buck instead of an LDO because at 20 V in, an LDO supplying 40 mA would dissipate \((20 - 3.3) \times 0.04 = 0.67\) W.

Layout: the SW pin sits between VIN and GND on one side of the SOT-23-6, so the SW trace leaves *between the pads of the input capacitor* C8. The input loop (C8 ↔ VIN/GND) is therefore only a few millimetres.

---

## 4. Main buck and how the MCU sets the voltage

**Voltage programming by current injection.** A DAC cannot replace the feedback resistor, but it can inject current into the FB node. Writing the node equation at FB (\(V_{FB} = 1.0\,\mathrm{V}\) for LMR33630):

\[
V_{OUT} = V_{FB} + R_{10}\left(\frac{V_{FB}}{R_{11}} + \frac{V_{FB} - V_{SET}}{R_{12}}\right)
\]

With \(R_{10} = 100\,\mathrm{k}\), \(R_{11} = 8.25\,\mathrm{k}\), \(R_{12} = 16.5\,\mathrm{k}\):

- \(V_{SET} = 0\): \(V_{OUT} = 1 + 100 \times (0.1212 + 0.0606) = 19.2\,\mathrm{V}\)
- \(V_{SET} = 3.0\,\mathrm{V}\): \(V_{OUT} = 1 + 100 \times (0.1212 - 0.1212) = 1.0\,\mathrm{V}\)

Design rule used: \(R_{12} = 2 R_{11}\) makes the top of the DAC range land exactly on \(V_{FB}\), and \(R_{10} = 12 R_{11}\) sets the maximum. Note the inversion: higher DAC voltage = lower output. **If the MCU is in reset, the DAC pin floats → output would go to maximum.** That is why EN of the buck has a 100 k pull-down (R8) and the output switch Q2 has one too (R20): at power-up the converter stays off until firmware has written a safe DAC value.

**Inductor.** Worst ripple is at \(D = 0.5\) (20 V → 10 V):

\[
\Delta I_L = \frac{(V_{IN} - V_{OUT})\,V_{OUT}}{V_{IN}\,L\,f_{sw}} = \frac{10 \times 10}{20 \times 10\,\mu\mathrm{H} \times 400\,\mathrm{kHz}} = 1.25\,\mathrm{A}
\]

Peak current \(3 + 0.63 = 3.6\) A, well below the saturation current of the 12.5 mm MWSA1265S-100 (reported ≈ 9 A).

**Minimum on-time.** At 20 V in and 1 V out: \(t_{on} = \frac{D}{f_{sw}} = \frac{0.05}{400\,\mathrm{kHz}} = 125\,\mathrm{ns}\) — above the LMR33630 minimum on-time (≈ 70–90 ns, reported). The 400 kHz version (A) was chosen instead of 1.4 MHz exactly for this reason.

**Output capacitance kept small on purpose.** 2 × 22 µF (≈ 16 µF effective at high voltage). Output ripple:

\[
\Delta V \approx \frac{\Delta I_L}{8\,f_{sw}\,C} = \frac{1.25}{8 \times 400\,\mathrm{k} \times 16\,\mu} \approx 24\,\mathrm{mV_{pp}}
\]

A bench supply wants *little* output capacitance: when you short the output, all of that stored energy flows into your circuit before the CC loop can react. Lower ripple would be achieved with a second LC stage, not with more capacitance (v1.1).

**Hot loop layout.** C4 (100 nF) sits directly across VIN (pin 2) and PGND (pin 1), C2/C3 right behind it, the SW trace goes straight to the inductor, C13 (boot) is between pins 7 and 8. FB components sit below the IC, away from the SW node and the inductor; analog traces are explicitly kept out of the area under the inductor.

---

## 5. Current measurement and the analog CC loop

**Sense.** 10 mΩ shunt (1206) on the high side, INA181A2 (gain 50):

\[
V_{ISENSE} = I \times 10\,\mathrm{m\Omega} \times 50 = 0.5\,\mathrm{V/A}
\]

so 3.3 A → 1.65 V, half the ADC range. Shunt dissipation at 3 A is \(3^2 \times 0.01 = 90\,\mathrm{mW}\). The INA inputs are routed as a **Kelvin connection**: separate thin traces from the inside of the shunt pads, not from the power copper.

**Why the CC loop is analog.** A software CC loop (ADC → compute → DAC) reacts in tens of microseconds at best. An analog loop reacts in a few microseconds — the difference between "the LED survived" and "the LED is dead". The TLV9061 compares ISENSE with ISET (DAC2). While the current is below the limit its output sits at 0 V and diode D2 is reverse-biased. When the current exceeds ISET, the output rises, D2 conducts and current is pushed into the FB node through R15 — the converter sees "output too high" and reduces the voltage until the current equals ISET. This is the classic **diode-OR of a CV and a CC loop**. R14/C21 make it an integrator with a zero (PI); R16 lets the MCU read the CC amplifier output to light the CC LED.

⚠ **Not verified:** CC-loop stability and transient response. They depend on the buck's internal compensation and need a SPICE simulation and bench tuning of R14/C21 (planned).

---

## 6. Output switch on the low side — why

A high-side switch would need a gate voltage above the output (up to 19 V + 5 V) → charge pump or bootstrap driver. A low-side N-MOSFET (Q2, CSD16327Q3, 25 V, specified for 3 V gate drive) switches OUT− directly from a 3.3 V GPIO. Trade-off: when the output is off, OUT− floats instead of being ground. For a bench supply that is acceptable and common. D3 (SS34) across the output protects against a reversed external source.

---

## 7. MCU pin plan

| Function | Pin | Function | Pin |
|---|---|---|---|
| UCPD CC1 / CC2 | PA8 / PB15 | VSET (DAC1) / ISET (DAC2) | PA4 / PA5 |
| USB DM / DP | PA11 / PA12 | VOUT / ISENSE / VIN / NTC (ADC) | PA0 / PA1 / PA2 / PA3 |
| TCPP01 DB / FLT | PC6 / PC7 | BUCK_EN / OUT_EN / PG / CC_MON | PB0 / PB1 / PB2 / PB10 |
| Encoder A / B / SW | PA6 / PA7 (TIM3) / PB3 | OLED SCL / SDA | PB6 / PB7 |
| LEDs OUT / CC | PB13 / PB14 | Key / SWD | PB4 / PA13, PA14 |

Measurement dividers: \(100\,\mathrm{k}/15\,\mathrm{k}\) → 19.2 V reads as 2.50 V; VIN up to 21 V reads 2.74 V.

---

## 8. Layout decisions

- **4 layers**: In1 is an unbroken GND plane under the whole power stage, so every hot loop has its return directly underneath; In2 carries +3V3.
- Power path on F.Cu as 1.5–2 mm tracks. IPC-2221 estimate for 1.5 mm, 1 oz outer layer at 3 A: ≈ 13 °C rise.
- Left = input/protection, top = power flow left→right, right edge = output terminal, middle/bottom = MCU, analog and UI. Power never crosses the analog area.
- USB data: both pairs joined at the connector, dropped to B.Cu next to the pads, ESD chip used as flow-through.

## 9. Verified vs. not verified

| Verified (design check) | Not verified |
|---|---|
| ERC 0, DRC 0, parity 0, all nets connected | Board not built |
| Vout range, OVP, 3V3, ripple, on-time, shunt calculations | CC loop stability (needs SPICE + bench) |
| STM32G0B1 pin functions from KiCad symbol alternates | TCPP01-M12 pinout & land pattern from datasheet text only (custom symbol, generic QFN-12 footprint) — **check against the PDF** |
| Gate/OVP topology, dead-battery path | V_FB values (LMR33630 1.0 V, LMR51430 0.6 V), TCPP01 1.27 V threshold — reported, verify |
| | LCSC codes for many parts; thermal of LMR33630 at 36 W out |

## 10. Ideas for v1.1
- SPICE model of the CC loop; tune R14/C21
- Post-filter LC for < 5 mV ripple; PPS support for finer pre-regulation
- Fill in LCSC numbers, check JLC stock for TCPP01-M12
- Optional fan/thermal shutdown from the NTC
