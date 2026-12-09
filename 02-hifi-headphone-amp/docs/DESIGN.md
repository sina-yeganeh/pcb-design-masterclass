# 02 · Hi-Fi Headphone Amplifier — Design Notes

> Level 2 of 10 · 2-layer · no microcontroller · KiCad 9
> 🇮🇷 Persian: [DESIGN.fa.md](DESIGN.fa.md)

A stereo headphone amplifier powered from **USB-C 5 V**. It makes its own **±7.5 V low-noise rails** and drives anything from 16 Ω IEMs to 300 Ω studio cans. The lesson of this board is **analog cleanliness**:
* how to get quiet audio rails out of a noisy switching converter,
* how to design an op-amp + buffer composite stage,
* how to keep ground currents where they belong,
* how to avoid the "thump" at power-on.

---

## 1. Requirements

| Item | Target | v1 (calculated / simulated) |
|---|---|---|
| Supply | USB-C 5 V | Rd 5.1 kΩ, PTC 0.75 A, TVS |
| Rails | ±7.5 V, ultra-low noise | TPS65130 ±9.1 V → TPS7A4701 / TPS7A3301 |
| Gain | ≈ 10 dB | 3.0 × (9.17 dB into 32 Ω, simulated) |
| Bandwidth | 20 Hz – 20 kHz ± 0.2 dB | 3.4 Hz – 2.2 MHz (−3 dB), −0.12 dB at 20 Hz |
| Output | > 400 mW into 32 Ω | ≈ 530 mW into 32 Ω, 60 mW into 300 Ω |
| Output impedance | < 2 Ω | 1 Ω (damping factor 32 on 32 Ω) |
| Turn-on pop | none | relay closes ≈ 0.75 s after power-up |

## 2. Block diagram

```mermaid
flowchart LR
  USB[USB-C 5V] --> F[PTC + TVS] --> SMPS[TPS65130<br/>+9.1 V boost / -9.1 V inverter<br/>1.38 MHz forced PWM]
  SMPS --> PI1[ferrite π-filter] --> LDOP[TPS7A4701 +7.5 V]
  SMPS --> PI2[ferrite π-filter] --> LDON[TPS7A3301 -7.5 V]
  IN[3.5 mm IN] --> RF[100 Ω / 470 pF RF filter] --> POT[10 k log dual pot] --> CAP[1 µF film + 47 k]
  CAP --> OPA[OPA1612 G=3] --> BUF[BUF634A<br/>inside the loop] --> R1[1 Ω] --> RLY[delay relay] --> OUT[3.5 mm PHONES]
  LDOP --> OPA & BUF
  LDON --> OPA & BUF
```

## 3. Power: from a noisy 5 V to quiet ±7.5 V

### 3.1 Why switch then regulate linearly
USB 5 V is full of digital noise, and a headphone amp wants a symmetrical ± supply. A **boost + inverting converter** (TPS65130, one chip) makes ±9.1 V. Switching converters ripple at their switching frequency, so each rail then passes through:
1. a **ferrite-bead π-filter** (10 µF – BLM21PG221 – 10 µF), which attenuates the 1.38 MHz ripple and its harmonics,
2. an **ultra-low-noise LDO** (TPS7A47 ≈ 4 µV_RMS, TPS7A33 ≈ 16 µV_RMS per TI), whose PSRR mops up what is left.

The LDOs get **≈ 1.6 V headroom** (9.1 → 7.5 V). LDO PSRR collapses when the headroom gets close to dropout, so never run a low-noise LDO with only a few hundred mV across it.

### 3.2 TPS65130 settings (equations reported from TI SLVS493)
| | Equation | Value |
|---|---|---|
| Positive rail | $V_{POS}=1.213\,(1+R4/R5)=1.213\,(1+649\text{k}/100\text{k})$ | **+9.09 V** |
| Negative rail | $V_{NEG}=-1.213\cdot R6/R7=-1.213\cdot 750\text{k}/100\text{k}$ | **−9.10 V** |
| Inductors | 3.3–6.8 µH recommended | 4.7 µH, I_sat ≥ 1.5 A (Sunlord SWPA4030) |
| Diodes | 1 A Schottky | SS14 (40 V) |
| Compensation | CP 10 nF, CN 4.7 nF | as recommended |

**PSP = PSN = GND (forced PWM).** In power-save mode the converter skips pulses at light load, and the "burst" frequency can drop into the **audible band**. Forced PWM keeps the noise at 1.38 MHz, where the π-filter and LDO kill it. This costs a few mA of efficiency, a good trade in audio.

Input current at full output into 32 Ω on both channels is about $\dfrac{2\cdot 9.1\,\text{V}\cdot0.2\,\text{A}}{5\,\text{V}\cdot0.8}\approx0.9\,\text{A}$ peak. Music averages far lower, but **use a USB-C charger that advertises ≥ 1.5 A**. A computer port limited to 500 mA may brown out on loud bass.

### 3.3 LDO programming
* **TPS7A4701, ANY-OUT**: $V_{OUT}=1.4\,\text{V}+\sum(\text{grounded pins})$. Grounding 3.2 + 1.6 + 0.8 + 0.4 + 0.1 V gives **7.50 V** with no resistors, so there is no divider noise. Unused ANY-OUT pins (6.4 V, 0.2 V) are left **open**.
* **TPS7A3301**: $V_{OUT}=-1.18\,(1+R8/R9)=-1.18\,(1+53.6\text{k}/10\text{k})=$ **−7.50 V**.
* NR/SS capacitors (1 µF) filter the internal reference (the dominant LDO noise source) and give a soft start.
* TPS7A33 EN is tied to IN (allowed per datasheet). Its thermal pad goes to **GND**, not to IN (reported from the TI pin table; verify against your datasheet revision).

## 4. Signal path

### 4.1 Input and volume
* **RF filter** 100 Ω + 470 pF C0G: corner $1/(2\pi\cdot100\cdot470\text{p})\approx3.4\,\text{MHz}$. It keeps phone/Wi-Fi RF out of the op-amp inputs (bipolar inputs rectify RF and turn it into audible hum).
* **Dual log (A-taper) 10 kΩ pot** *before* the coupling capacitor.
* **Design catch found while checking this board**: with the 1 µF cap placed *before* the pot, the cap sees $10\text{k}\parallel100\text{k}\approx9.1\,\text{k}\Omega$, which puts the high-pass corner at **17.5 Hz**. That is audible bass loss. Moving the cap after the wiper with a 47 kΩ bias resistor gives $f_{HP}=\dfrac{1}{2\pi\cdot47\text{k}\cdot1\,\mu\text{F}}=$ **3.4 Hz**.
* **Film capacitors** (WIMA MKS2), not electrolytic or X7R ceramic. A ceramic's capacitance changes with signal voltage (piezo/DC-bias effects), and that produces distortion.

### 4.2 Gain stage + buffer (composite amplifier)
* **OPA1612** (1.1 nV/√Hz, 27 V/µs) non-inverting, $G=1+R16/R14=1+2\text{k}/1\text{k}=3$.
* **BUF634A** (±250 mA, 210 MHz in wide-BW mode: BW pin to V−) sits **inside the feedback loop**: feedback is taken from the buffer output. The op-amp corrects the buffer's offset, distortion and output impedance. The buffer must be much faster than the op-amp (210 MHz vs 40 MHz GBW), otherwise its phase shift destabilizes the loop.
* **C22 = 22 pF** across R16 limits the closed-loop bandwidth to ~3.6 MHz, which gives extra phase margin with capacitive headphone cables.
* **1 Ω output resistor** *outside* the loop isolates the cable capacitance, and still gives a damping factor of 32 on a 32 Ω load.
* Low resistor values (1 k / 2 k) keep thermal noise low: $\sqrt{4kTR}$ for 667 Ω ≈ 3.3 nV/√Hz.

### 4.3 Output capability
* Swing ≈ ±6 V (±7.5 V rails minus about 1.5 V buffer headroom).
* Into 32 Ω + 1 Ω: $I_{pk}=6/33=0.18\,\text{A}$ (within the 250 mA rating), giving **≈ 530 mW**.
* Into 300 Ω: ≈ 60 mW (voltage-limited).
* BUF634A worst-case dissipation (sine, max level, 32 Ω) ≈ 0.45 W including quiescent current. The DDA PowerPAD with thermal vias into the bottom pour handles that (estimated +25–30 °C).

### 4.4 Anti-pop relay
* At power-up the rails ramp and the op-amps swing until everything settles. A DPDT relay (Omron G6K-2F-Y, 5 V coil) connects the headphones only after $R20\cdot C32$ charges the AO3400A gate:
  $t\approx\tau\ln\frac{5}{5-V_{th}}=2.2\,\text{s}\cdot\ln\frac{5}{3.55}\approx0.75\,\text{s}$ (worst-case V_th 1.45 V).
* **D6 discharges the timing capacitor into the collapsing 5 V rail**, so on unplugging the relay opens immediately, *before* the LDO outputs collapse. Without D6 you would hear the power-off thump.
* D5 is the coil flyback diode.
* Relay pinout (Omron, as reported): coil 1/8, COM 2/7, NC 3/6, NO 4/5. The headphones are on **NO**.

### 4.5 Simulation
ngspice AC analysis of the whole signal chain (OPA1612 as a 40 MHz-GBW macromodel, BUF634A ideal, 32 Ω load):

![frequency response](../images/sim-frequency-response.png)

* Mid-band gain 9.17 dB
* −3 dB at 3.46 Hz and 2.19 MHz
* −0.12 dB at 20 Hz, −0.0003 dB at 20 kHz

## 5. PCB layout

![copper](../images/pcb-copper.png)

* **Zoning**: the switching converter sits in the **back-right corner**, as far as possible from the input jack and volume pot, which are front-left. The signal flows left → right along the front: IN → pot → film caps → OPA1612 → BUF634A → relay → PHONES.
* **Hot loops of the TPS65130**: the boost inductor and diode are top-left of the IC (next to INP/VPOS). The inverting inductor and diode are bottom-right (next to OUTN/VNEG). FB/VREF/CP/CN parts are on the quiet sides, and these nets were routed *first*, so they stay short.
* **Ground**: one GND net, solid pour on both layers, **~190 stitching vias** on a 5 mm grid, and a via at every SMD ground pad. With a 2-layer board this is the honest version of a "star ground": every return current finds a low-impedance path directly under its own trace, so SMPS currents do not flow under the audio input.
* **Fine-pitch GND pins** of the QFNs are tied straight into their exposed pads (0.2 mm tracks). The exposed pads get 4 × 0.3 mm vias each.
* The volume pot footprint has copper keep-outs, which the router respects.
* The jack footprints' built-in board-edge lines were removed (they conflicted with our outline). That is why DRC shows 2 "footprint differs from library" warnings.

| Check | Result |
|---|---|
| ERC | 0 errors / 0 warnings |
| DRC + schematic parity | **0 errors, 0 unconnected** (silkscreen + 2 library-mismatch warnings) |

## 6. Bill of materials highlights
| Ref | Part | Note |
|---|---|---|
| U1 | TPS65130RGER | LCSC C54989 |
| U2 / U3 | TPS7A4701RGWR / TPS7A3301RGWR | C278553 (not confirmed) / C90082 |
| U4 | OPA1612AIDR | not confirmed on LCSC |
| U5, U6 | BUF634AIDDAR | not confirmed on LCSC |
| K1 | Omron G6K-2F-Y DC5 | signal relay, gold contacts |
| RV1 | Alps RK09L dual 10 kA | choose the exact shaft/ detent variant |
| C20/C21 | WIMA MKS2 1 µF 63 V | film, through-hole |

## 7. Not verified / limitations
* TPS65130 pin functions and equations were **taken from datasheet summaries** (TI's PDF could not be downloaded in this environment). Check them against SLVS493 before ordering.
* No DC servo or DC-fault detection. With a film-coupled input, the output offset is ≈ OPA1612 I_B × 47 k × 3 ≈ 8 mV typical, which is fine for headphones.
* Noise and THD were not simulated (no vendor macromodels). Measure them with an audio analyzer per TEST_PLAN.md.
* The board has free area (v1.1: shrink to ~85 × 55 mm).

## 8. Common mistakes avoided
* PFM/power-save on an audio supply, which gives audible "chirps".
* LDO with < 0.5 V headroom, which kills its PSRR.
* Coupling cap loaded by the volume pot, which gives a hidden 17 Hz bass cut.
* X7R ceramics in the signal path, which add distortion.
* Buffer outside the loop, so its offset/distortion goes uncorrected.
* No turn-on delay, so you get the "thump" in the headphones.
* SMPS next to the input jack, so its switching noise couples into the audio.
