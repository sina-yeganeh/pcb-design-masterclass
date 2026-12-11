# 10 · Linux SBC — Design Notes

## 1. Architecture

```
 USB-C 5 V ─ 2 A polyfuse ─► +5V ─┬─ TLV62569 ─► +3V3  (VDD, I/O, PHY, SD)  ─┬─ RC 10 ms ─► EN TLV62569 ─► +1V25  VDDCORE
                                  │                                          ├─ RC 22 ms ─► EN TLV62569 ─► +1V36  VDDCPU
                                  ├─ TLV62569 (EN from +3V3) ─► +1V35 DDR3L ─┘
                                  └─ TPS2051C ─► USB-A VBUS
 VDDA1V8_REG (internal) ─► ON of TPS22917 ─► VDD3V3_USBHS
 STM32MP135 ─ DDRCTRL ─► MT41K256M16 (16-bit)   ─ SDMMC1 ─► microSD (boot)
            ─ ETH1 RMII ◄─ 50 MHz ─ LAN8742A ─► RJ45     ─ USB1 host ─► USB-A    ─ USB2 OTG ─► USB-C
```

## 2. Power

| Rail | Set point | Divider (V_FB = 0.6 V) | Limits |
|---|---|---|---|
| +3V3 | 3.318 V | 453 k / 100 k | VDD 3.0–3.6 V |
| +1V25 VDDCORE | 1.26 V | 110 k / 100 k | 1.21–1.29 V |
| +1V35_CPU VDDCPU | 1.362 V | 127 k / 100 k | 1.32–1.38 V for 1 GHz |
| +1V35 DDR | 1.344 V | 124 k / 100 k | DDR3L 1.283–1.45 V |

- \(V_{out} = 0.6\,\text{V}\,(1 + R_{top}/R_{bot})\). VDDCPU sits in a 60 mV window, so the regulator is
  next to the ball cluster (U4 at the BGA's top-left corner) and feeds a back-side copper region: the
  measured copper from L4 to the furthest VDDCPU ball is 7.7 mΩ → 8 mV at 1 A.
- **Sequencing** (AN5474): VDD first, then VDDCORE, then VDDCPU. The enables of the core and CPU bucks
  ramp from +3V3 through 100 k / 100 nF and 220 k / 100 nF (τ = 10 ms and 22 ms); the DDR buck starts
  with VDD. PWR_ON / PWR_CPU_ON / PWR_LP are left unused: Standby with the core rails off is not
  supported in v1 (documented trade-off — it saves a PMIC).
- **VDD3V3_USBHS** must not be powered before the internal 1.8 V regulator (VDDA1V8_REG) is up; a
  TPS22917 load switch uses VDDA1V8_REG as its ON signal (ON threshold < 1 V).
- **VREF_DDR** = VDDQ / 2 from a 1 k / 1 k divider, 100 nF at every VREF ball (MPU DDR_VREF, DRAM
  VREFCA and VREFDQ). No VTT: one device, point-to-point, ≤ 40 mm.
- Internal regulators: VDDA1V8_REG 2.2 µF, VDDA1V1_REG 1 µF; BYPASS_REG1V8 tied to VSS (VDD > 2.25 V);
  USB_RREF 3 kΩ 1 %, DDR_ZQ 240 Ω 1 % at both ends.
- **Placement lesson**: the decoupling rule first put the output capacitors of three bucks next to the
  BGA (they share the rail). A buck's high-frequency loop is switch → inductor → *output capacitor* →
  ground → IC; those capacitors were moved beside their inductors (on the back, one via away).

## 3. Planes and stack-up (6 layers)

| Layer | Use |
|---|---|
| F.Cu | BGA escapes of the outer two rings, DDR group 4, peripherals, GND fill |
| In1.Cu | solid GND |
| In2.Cu | DDR group 1 (22 nets), other signals, GND fill |
| In3.Cu | VDDCORE plane; DDR group 2 routed only inside the MPU–DRAM corridor |
| In4.Cu | 3.3 V plane with a 1.35 V island under the DRAM and the MPU's VDDQ_DDR column |
| B.Cu | DDR group 3, VDDCPU copper region, decoupling capacitors, GND fill |

- The 1.35 V island was drawn so that no 3.3 V via falls inside it (a via inside an island of another
  net is cut off from its own plane); one 3.3 V stitch via had to be moved out.
- Zones use a 0.1 mm minimum width so the copper flows between the 0.8 mm-pitch BGA vias.

## 4. BGA escape

- Outer two rings (except supplies) escape on the top layer between balls (0.48 mm gaps → one 0.1 mm
  track). All other balls get a dog-bone via at one of the four diagonal spots.
- Each diagonal spot is shared by four balls. A greedy choice left 9 balls without a spot; a
  **bipartite matching** (augmenting paths) assigned all 131 signal/supply vias with no conflict.
- The DRAM's empty centre columns (4–6) take the vias of its inner columns.

## 5. DDR3L layout — the key decisions

1. **Orientation** (changed in v0.95): for each of the 8 orientations of the DRAM (4 rotations ×
   top/bottom) the bus was first scored by the number of order-preserving groups needed (longest
   decreasing subsequence of the DRAM-side positions taken in MPU order): rotation 0 needed 11,
   180° 8, 270° 4. v0.9 used **270°** because it is almost planar — but it puts the DRAM's data balls
   on the far side, so every DQ line had to run around the address field (lanes 20–31 mm) and
   lengthening the short ones to match would have needed ≈ 490 mm of serpentine. v0.95 turns the DRAM
   to **90°**: data balls face the MPU's DDR edge, the address/command balls are on the far side.
   The bus is no longer planar (more crossings), so it was routed by negotiated rip-up-and-reroute
   followed by an "outlier pass": every net that is more than 30 % longer than its straight-line
   distance is ripped together with its neighbours and re-routed first. Result: data lanes 13–22 mm.
   *Lesson: a planar-but-long bus is not automatically better than a crossing-but-short one —
   score orientations by achievable length spread, not only by the number of crossings.*
2. **Swaps**: byte lanes swapped (MPU lane 0 → device upper byte with UDQS/UDM) and data bits permuted
   inside each lane so that the order matches. Addresses, bank, command and clock are never swapped.
3. **Layer groups** (v0.9 at 270°): the 49 nets were split into 4 increasing chains and each chain routed on its own
   layer (In2: 22, In3: 11, B: 11, F: 5). Without this, negotiated routing of all 49 nets stalled at
   ~40 conflicting nets for over an hour of search.
   At 90° the same idea is used as a starting point, then crossings are resolved by negotiation.
4. The DRAM sits 16 mm from the MPU (centre-to-centre 23 mm) to leave a corridor for the crossings.

## 6. DDR lengths (as routed, v0.95) vs ST AN5692

Full per-net table: [`ddr-lengths.csv`](ddr-lengths.csv) (pad-to-pad track length, vias not counted).

| Group | v0.9 (DRAM 270°) | v0.95 (DRAM 90°) |
|---|---|---|
| Byte lane 0 (DQ0–7, DM0) | 22.6 – 31.4 mm | **13.3 – 19.0 mm** |
| DQS0 P / N | – | 21.5 / 15.4 mm |
| Byte lane 1 (DQ8–15, DM1) | 19.9 – 29.1 mm | **17.0 – 20.9 mm** |
| DQS1 P / N | – | 18.0 / 19.2 mm |
| Address / command / control | 11.2 – 39.0 mm | 19.5 – 39.5 mm |
| CK P / N | 31.0 / 17.0 mm (**14 mm** skew) | 22.9 / 19.9 mm (3.0 mm skew) |
| Vias on the board | ≈ 660 | 727 |

At DDR3L-1066 (533 MHz) one bit lasts 0.94 ns; inner-layer FR-4 delay ≈ 6.7 ps/mm.

| AN5692 rule | Requirement | v0.95 | Status |
|---|---|---|---|
| DQS before CK | DQS 0 – 15 mm shorter than CK | DQS ≈ 2.9 mm shorter | ✅ met |
| CK pair | P/N matched | 3.0 mm (≈ 20 ps) | ⚠️ improved from 14 mm, not tight |
| DQ/DM vs DQS | ± 1.016 mm per lane | lane 0: −5.2/+0.5 mm, lane 1: −1.6/+2.3 mm | ❌ lane 1 close, lane 0 needs serpentines |
| DQS0 pair | P/N matched | 6.1 mm (≈ 41 ps) | ❌ worst item |
| Addr/cmd vs CK | 0 – 1.016 mm shorter than CK | −3 … +18 mm | ❌ |

What was tried and why the rest is left for an interactive pass:

- **Shortening first, lengthening later.** Serpentines only add length, so the long outliers (ODT
  48 → 22 mm, DQ10 38 → 20 mm, DQ6 31 → 18 mm, A7 36 → 28 mm) were fixed first by re-routing them with
  their neighbours. Total serpentine needed fell from ≈ 840 mm to ≈ 160 mm (weighted).
- **The data bundles are packed at 0.3 mm pitch** between the two BGAs on every routing layer, so an
  automatic trombone has no room to grow sideways (see the free-space map in the PCB). Matching the
  rest means *moving the whole bundle* — exactly what KiCad's interactive **Tune Length (7)** and
  **Tune Skew (9)** tools do with push-and-shove. That pass is the open item for v1.0.
- Until then: run ST's **DDR test suite (CubeMX DDR tuning)** on the prototype — the MP13 DDR PHY
  trains DQS gating and has per-byte delay lines — and start the bring-up at a reduced DDR clock
  (e.g. 400 MHz, 1.25 ns per bit) before going to 533 MHz. Address/command skew is the least
  critical item here: one DRAM, point-to-point, sampled once per clock with half a clock of margin.
## 7. Ethernet

LAN8742A in REF_CLK-out mode: nINTSEL (LED2) strapped low, 25 MHz crystal, 50 MHz from pin 14 through
22 Ω to ETH1_REF_CLK (PA1); MDIO 1.5 kΩ pull-up; RBIAS 12.1 kΩ 1 %; TX/RX pairs each terminated
49.9 Ω to a ferrite-filtered 3.3 V that also feeds the magnetics' centre taps; PHY address 0
(RXER strap low), internal 1.2 V regulator on (REGOFF low). The RJ45's LEDs are not connected: the
PHY's LED pins double as straps.

## 8. Boot, console, debug

BOOT0..2 = PI4..PI6 with 10 k pull-downs and a DIP switch to 3.3 V: microSD = ON-OFF-ON (1-0-1).
Console UART4 TX PD6 / RX PD8 on a JST-SH; SWD (PF14/PF15) + SWO (PH5) + NRST on a Tag-Connect.

## 9. Checks performed

ERC 0 errors (2 warnings: power flags on bidirectional supply-type pins); DRC 0 errors, 0 unconnected,
1 warning (J4 USB-A silkscreen trimmed where the connector overhangs the edge, so the footprint differs
from the library copy), schematic ↔ board parity clean (kicad-cli 9.0.7); every footprint has a 3D model (LFBGA-289, FBGA-96,
HR911105A and the microSD socket generated as dimensioned envelopes).

## 10. Known limitations (v0.95)

- **DDR length matching only partly done** (§6): lanes shortened and CK pair improved, but DQ-to-DQS
  ± 1 mm, the DQS0 pair and address/command-to-CK still exceed AN5692 — interactive tuning needed.
- No PMIC: Standby/low-power modes that switch VDDCORE/VDDCPU off are not supported.
- 3.3 V and VDDCORE use full planes, but In2/B carry signals over parts of them; DDR group 2 runs on
  In3 inside the corridor, cutting the VDDCORE plane there (the plane is continuous around it).
- USB host VBUS from a 5 V/2 A input: a USB-C source that offers only 500 mA cannot run the board with
  a USB device attached — use a 5 V / 3 A supply.
- Not built or measured: all figures are calculations or as-routed copper measurements.
