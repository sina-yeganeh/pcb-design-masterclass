# 01 · USB-C Li-ion Power Bank — Design Notes

> Level 1 of 10 · 2-layer · no microcontroller · KiCad 9
> 🇮🇷 Persian version: [DESIGN.fa.md](DESIGN.fa.md)

This board turns one 1S Li-ion cell into a 10 W USB power bank. It is the first project in the series because it teaches the **power fundamentals every later board depends on**: how USB-C tells a source what you are, how a Li-ion cell is charged and protected, how a synchronous boost converter is designed *and laid out*, and how to size copper for amps rather than milliamps.

---

## 1. Requirements

| Item | Target | Achieved in v1 (by calculation) |
|---|---|---|
| Input | USB-C, 5 V | Type-C sink, Rd = 5.1 kΩ on CC1/CC2 |
| Charge current | 1 A CC / 4.20 V CV | 1.0 A (R_PROG = 1.2 kΩ), 4.2 V ±1 % |
| Cell | 1S Li-ion/LiPo, ≥ 5 A continuous | protected on board (DW01A) |
| Output | USB-A, 5 V / 2.4 A | 5.14 V, I_LIM = 6.5 A peak switch |
| Output when OFF | 0 V (true disconnect) | P-MOSFET load switch |
| Phone fast-charge ID | BC1.2 DCP | D+ shorted to D− |
| Board | 75 × 45 mm, 2 layers, 1.6 mm, 1 oz | JLCPCB standard process |

## 2. Block diagram

```mermaid
flowchart LR
  USBC[USB-C IN<br/>5 V] --> TVS[SMF5.0A TVS] --> CHG[TP4056<br/>linear charger 1 A]
  CHG --> VBAT((VBAT))
  VBAT --- CELL[1S Li-ion cell]
  CELL --- PROT[DW01A + 2× NexFET<br/>+ 15 mΩ shunt]
  PROT --- GND((GND = pack −))
  VBAT --> BOOST[TPS61089<br/>sync boost 500 kHz]
  BOOST --> VBOOST((5.14 V))
  VBOOST --> LS[AO3401A<br/>load switch]
  LS --> USBA[USB-A OUT<br/>DCP]
  SW1[ON/OFF slide] --> BOOST
  SW1 --> LS
```

## 3. Circuit walk-through

### 3.1 USB-C input (J1, R1, R2, D1, C1)
* A USB-C source only turns VBUS on after it sees a **pull-down Rd = 5.1 kΩ** on a CC pin. We fit one on **each** CC pin so the plug works in both orientations. Without them a C-to-C cable gives you 0 V. This is the most common USB-C beginner mistake.
* No USB-PD controller: we only need 5 V. The source's advertised current (default/1.5 A/3 A) is ignored because we never draw more than about 1.1 A.
* **D1 SMF5.0A** (unidirectional TVS, 5 V standoff, ~6.4 V breakdown) catches hot-plug spikes. Note that its *clamping* voltage at full pulse current (~9.2 V) is above the TP4056 absolute maximum (8 V). It protects against ESD and short spikes, not against a broken 9 V/12 V charger. A crowbar or OVP switch is in the v1.1 roadmap.
* D+/D− are left open: this is a power-only input.

### 3.2 Charger (U1 TP4056, R5, D2/D3, C2)
* The TP4056 is a **linear** CC/CV charger: $I_{CHG} = \dfrac{1200\,\text{V}}{R_{PROG}} = \dfrac{1200}{1200\,\Omega} = 1.0\,\text{A}$.
* **Power loss is the real limit.** A linear charger burns the voltage difference:
  $P = (V_{BUS} - V_{BAT})\cdot I_{CHG} = (5.0 - 3.0)\cdot 1.0 = 2.0\,\text{W}$ at the start of a charge.
  An ESOP-8 cannot hold that, so the chip's thermal regulation **reduces the current by itself**. This is safe but slow. That is why the exposed pad gets 6 thermal vias (0.3 mm) into both GND pours, and why a switching charger is the natural upgrade (see §7).
* Status LEDs (open-drain outputs):

  | State | CHRG (red D2) | STDBY (green D3) |
  |---|---|---|
  | Charging | ON | off |
  | Full / terminated | off | ON |
  | No cell / fault | blinks / off | depends |

  LED current ≈ $(5 - 2)/1\text{k} = 3\,\text{mA}$, which is enough for an indicator.
* **TEMP is tied to GND**, which disables NTC monitoring. If your cell pack has a 10 k NTC, cut that connection and fit the divider described in the TP4056 datasheet. The schematic note marks the place.
* While charging with the output ON, the boost load shares the 1 A. The charger may then never see the C/10 termination current. That is normal for "pass-through" use with this simple topology.

### 3.3 Cell protection (U2 DW01A, Q1/Q2 CSD16327Q3, RSH1)
The DW01A watches the cell and opens one of two MOSFETs in the **negative** lead:

* **Q1 = discharge FET (OD)**, **Q2 = charge FET (OC)**, drains tied together (**back-to-back**). Each FET's body diode still lets current flow the *other* way. So after an over-discharge cut-off the charger can still revive the cell through Q1's body diode, and after over-charge the load can still drain it through Q2's body diode.
* Typical DW01A thresholds (check your vendor's datasheet; clones differ): over-charge ≈ 4.25 V, over-discharge ≈ 2.4 V, over-current ≈ **150 mV** across CS–GND, short-circuit ≈ 1.35 V.
* The DW01A measures over-current as a **voltage drop** across the FETs (CS pin via R7 = 1 kΩ). Modern NexFETs are so good (≈ 4 mΩ each at V_GS ≈ 3.6 V) that the trip point would be about 19 A, which protects nothing. So we **add a 15 mΩ shunt** (RSH1) in series:

  $$R_{path} = R_{SH} + 2\,R_{DS(on)} \approx 15 + 2\cdot 4 = 23\,\text{m}\Omega \quad\Rightarrow\quad I_{trip} = \frac{0.15\,\text{V}}{23\,\text{m}\Omega} \approx 6.5\,\text{A}$$

  The maximum battery current is 4.6 A (below), so there is about 40 % margin. Shunt loss at 4.6 A is $4.6^2 \cdot 0.015 = 0.31\,\text{W}$, which a 1 W 2512 handles easily.
* R6 = 100 Ω + C3 = 100 nF filter the DW01A supply, so that load steps do not make it trip falsely.
* **Ground naming matters**: `BAT_N` is the raw cell minus (DW01A ground). `GND` is the protected pack minus that everything else uses. Never connect them directly; the protection would be bypassed.

### 3.4 Synchronous boost (U3 TPS61089, L1, C4–C13)
All equations are from the TI datasheet (SLVSD38C, §9.2.2).

| Parameter | Equation | Value |
|---|---|---|
| Output voltage | $V_{OUT}=V_{REF}(1+R9/R10)=1.212\,(1+324\text{k}/100\text{k})$ | **5.14 V** (cable-drop headroom; USB allows 4.75–5.25 V) |
| Switching frequency | $R_{FSW}=\dfrac{4\left(\frac{1}{f_{SW}}-t_{DELAY}\frac{V_{IN}}{V_{OUT}}\right)}{C_{FREQ}}$, $C_{FREQ}=24\,\text{pF}$, $t_{DELAY}=86\,\text{ns}$ | R8 = 324 k → **501 kHz** @ 3 V, 496 kHz @ 4.2 V |
| Current limit | $I_{LIM}=1\,030\,000/R_{ILIM}$ | R13 = 158 k → **6.5 A** typ (5.7 A worst case) |
| Inductor DC current | $I_{DC}=\dfrac{V_{OUT}I_{OUT}}{V_{IN}\eta}=\dfrac{5.14\cdot2.4}{3.0\cdot0.9}$ | 4.57 A |
| Ripple | $\Delta I_L=\dfrac{1}{L\left(\frac{1}{V_{OUT}-V_{IN}}+\frac{1}{V_{IN}}\right)f_{SW}}$ | 1.13 A p-p (L = 2.2 µH) |
| Peak current | $I_{L,pk}=I_{DC}+\Delta I_L/2$ | **5.13 A** < 5.7 A min limit ✔ |
| RHP zero | $f_{RHPZ}=\dfrac{R_O(1-D)^2}{2\pi L}$, D = 0.475 | 42.8 kHz |
| Crossover | $f_C=\min(f_{SW}/10,\ f_{RHPZ}/5)$ | 8.6 kHz |
| Compensation R | $R_C=\dfrac{2\pi V_{OUT}R_{SENSE}f_C C_O}{(1-D)V_{REF}G_{EA}}$, $R_{SENSE}=80\,\text{m}\Omega$, $G_{EA}=190\,\mu\text{S}$, $C_O\approx45\,\mu\text{F}$ effective | R11 = **8.2 k** |
| Compensation C | $C_C=R_O C_O/(2R_C)$ | C9 = **5.6 nF** |
| HF pole C | $C_P=R_{ESR}C_O/R_C$ | C10 = **27 pF** |
| Output ripple | $\Delta V=\dfrac{(V_{OUT}-V_{IN})I_{OUT}}{V_{OUT}f_{SW}C_O}$ | ≈ 44 mV p-p |

Why these parts:
* **Inductor** Würth 744311220 (2.2 µH, I_sat 13 A, 12.5 mΩ) is from TI's recommended table. **The saturation current must exceed the current-limit setting, not just the peak current**, because during a short circuit the switch reaches I_LIM every cycle.
* **Output capacitors** 3 × 22 µF / 25 V / 1206. The DC-bias effect cuts a 10 V-rated 0805 22 µF to about 40 % at 5 V. A 25 V 1206 keeps ~15 µF each, giving ~45 µF effective. This number goes into the compensation.
* **Feedback divider current** $5.14/424\text{k} = 12\,\mu\text{A}$ (datasheet asks ≥ 10 µA).
* The TPS61089 runs in PFM at light load, so standby current is low.

### 3.5 ON/OFF and true output disconnect (SW1, Q3, Q4, R12, R14)
* A boost converter **cannot switch its output off**. When EN = 0 the high-side FET's body diode still passes $V_{BAT} - 0.7\,\text{V}$ to the output (datasheet §8.3.2). A phone would see ~3 V and misbehave.
* Fix: a **P-MOSFET high-side switch** (Q3 AO3401A) whose body diode points *backwards*. EN drives Q4 (AO3400A), which pulls Q3's gate low. R14 = 100 k holds Q3 off when EN = 0.
* Loss in Q3 at 2.4 A: $P = I^2 R_{DS(on)} \approx 2.4^2\cdot0.06 = 0.35\,\text{W}$. That is warm for a SOT-23 (≈ +40 °C). A lower-R_DS(on) part is on the v1.1 list.

### 3.6 USB-A output — BC1.2 DCP
Shorting D+ to D− (net `DCP_D`) tells BC1.2 phones "Dedicated Charging Port, take up to 1.5 A". Apple devices use different divider voltages on D+/D− (2.0/2.7 V). Adding those resistors is an optional variant.

## 4. PCB layout

![PCB copper](../images/pcb-copper.png)

| Item | Value |
|---|---|
| Stack-up | 2 layers, 1.6 mm FR-4, 1 oz (35 µm) outer copper |
| Default rules | track 0.25 mm / clearance 0.2 mm / via 0.6/0.3 mm |
| Power class | 0.8 mm (VBUS, +5V_OUT) |
| HighCurrent class | 1.5 mm (VBAT, BAT_N, SH_N, FET_D, SW, VBOOST, GND) |
| Board minimum | 0.12 mm clearance (only used inside the NexFET footprints; JLCPCB min 0.10 mm) |
| Pours | GND on **both** layers, stitched with vias at every GND pad |

**Placement logic** (left → right is the power flow): USB-C at the left edge → charger → battery/protection along the bottom edge → boost in the middle-right → load switch → USB-A at the right edge.

**The boost "hot loop" was placed and routed by hand**, following the TI layout example (§11):
1. **L1 sits directly above U3**, so the SW node is one 1.2 mm-wide, 5 mm-long track. SW is the noisiest net on the board (0 ↔ 5 V in nanoseconds). Its copper area is an antenna, so keep it small.
2. The three output capacitors sit directly below U3's VOUT/GND pads, joined by a 1 mm bar. The loop *high-side FET → C_OUT → GND → low-side FET* is what radiates EMI. It is the shortest loop on the board.
3. U3's GND pad gets its own via straight into the bottom plane.
4. COMP, FB, FSW and VCC parts are on the *left* of U3, away from SW. FB is taken from the output capacitors, not from the noisy switch pad.
5. Project footprint `Texas_VQFN-RNR0011A-11_NoSWVia`: the stock KiCad footprint has a 0.2 mm via inside the SW pad, below JLCPCB's 0.3 mm 2-layer minimum. Our SW node is routed on top, so the via was removed.

**Copper sizing (IPC-2221, external layer, ΔT = 10 °C)**: measured from the routed board.

| Net | Current | Needed width | Narrowest in v1 | Drop |
|---|---|---|---|---|
| VBAT (J2 → L1) | 4.6 A | 2.5 mm | 1.5 mm | 50 mV |
| BAT_N / SH_N / FET_D | 4.6 A | 2.5 mm | 0.8–1.5 mm | 6–12 mV |
| SW | 5.1 A pk | 2.8 mm | 1.2 mm (5 mm long) | 10 mV |
| VBOOST | 2.4 A | 1.0 mm | 0.45 mm (at IC pad) | 19 mV |
| +5V_OUT | 2.4 A | 1.0 mm | 0.5 mm | 35 mV |

⚠️ **Honest limitation**: the 4.6 A battery path is 1.5 mm wide, so it will run about 20 °C above ambient rather than 10 °C. Because the tracks are short and sit inside copper pours this is acceptable for a prototype. Replacing the trunks with filled copper zones is the first v1.1 task.

**Manufacturing notes**
* All reference designators are on the **Fab layer** (assembly drawing: `docs/pcb-assembly-top.pdf`), so silkscreen does not land on pads of 0603 parts.
* Q1/Q2 (VSON 0.65 mm pitch) have a 0.14 mm gap between gate and source pads **by package design**. The pads carry a local 0.12 mm clearance so DRC accepts them.
* The TP4056 exposed pad has 6 × 0.3 mm thermal vias (via-in-pad, untented). Ask for "via-in-pad not filled" or accept some solder wicking.

## 5. Bill of materials highlights
Full BOM: [`fabrication/bom.csv`](../fabrication/bom.csv) (with MPN) and [`fabrication/bom-jlcpcb.csv`](../fabrication/bom-jlcpcb.csv).

| Ref | Part | Why this one | LCSC |
|---|---|---|---|
| U1 | TP4056-42-ESOP8 | cheapest standalone CC/CV charger, exposed pad | C16581 |
| U2 | DW01A | industry-standard 1S protector | C351410 (PUOLOP) |
| U3 | TPS61089RNRR | 7 A switch, synchronous, 2×2.5 mm | C165129 |
| Q1, Q2 | CSD16327Q3 | 25 V, ≈ 3.4 mΩ, low V_th (works from a 2.5 V cell) | C2860421 |
| Q3 / Q4 | AO3401A / AO3400A | basic parts | C15127 / C20917 |
| J1 | HRO TYPE-C-31-M-12 | 16-pin, cheap, JLCPCB stock | C165948 |
| L1 | Würth 744311220 | TI-recommended, 13 A sat | not confirmed |

Stock figures were not checked; confirm every LCSC number on the listing before ordering. Passives carry Yageo/Samsung MPNs built from the makers' part-number schemes.

## 6. Verification status
| Check | Result |
|---|---|
| ERC (KiCad 9) | **0 errors, 0 warnings** (`fabrication/erc-report.txt`) |
| DRC + schematic parity | **0 errors, 0 unconnected** (`fabrication/drc-report.txt`); silkscreen warnings only |
| Boost design | hand calculation above; **not** SPICE-simulated (no TI model in KiCad's ngspice) |
| Footprints | checked against KiCad library land patterns; TPS61089 pin map checked against datasheet Table 6-1 |
| Thermal | estimated only; measure on the first prototype |

**This is a checked design, not a validated product.** Build one and run `TEST_PLAN.md` before trusting it with a cell.

## 7. What a v1.1 / v2 would change (optimization loop)
1. Copper zones instead of tracks for VBAT / BAT_N / SW / VBOOST (≥ 2.5 mm equivalent).
2. Lower-R_DS(on) P-FET (or an integrated load switch) for Q3.
3. Over-voltage protection on VBUS (TP4056 abs-max 8 V).
4. Switching charger (e.g. IP2312 / BQ25895) for 2–3 A charge with < 0.5 W loss.
5. 4-LED fuel gauge (comparator ladder) and NTC input.

## 8. Common mistakes this board avoids
* Single CC resistor, so the board only charges in one plug orientation.
* Boost without output disconnect, so the output stays "live" at V_BAT − 0.7 V.
* DW01A + very low-R_DS(on) FETs with no shunt, so the over-current protection never trips.
* 0805 10 V capacitors on a 5 V rail (DC-bias derating), so the loop goes unstable.
* Inductor rated for peak current but not for the current limit, so it saturates on a short.
* SW node routed long or across the board, giving EMI and ringing.
