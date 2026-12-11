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

1. **Orientation**: for each of the 8 orientations of the DRAM (4 rotations × top/bottom) the bus was
   scored by the number of order-preserving groups needed (longest decreasing subsequence of the
   DRAM-side positions taken in MPU order). Rotation 0 needed 11, 180° 8, **270° 4** — one per signal
   layer. ST designed the MP135 ball-out for this orientation.
2. **Swaps**: byte lanes swapped (MPU lane 0 → device upper byte with UDQS/UDM) and data bits permuted
   inside each lane so that the order matches. Addresses, bank, command and clock are never swapped.
3. **Layer groups**: the 49 nets were split into 4 increasing chains and each chain routed on its own
   layer (In2: 22, In3: 11, B: 11, F: 5). Without this, negotiated routing of all 49 nets stalled at
   ~40 conflicting nets for over an hour of search.
4. The DRAM sits 16 mm from the MPU (centre-to-centre 23 mm) to leave a corridor for the crossings.

## 6. DDR lengths (as routed)

| Group | Min | Max | Spread | Max vias |
|---|---|---|---|---|
| Byte lane 0 (DQ0–7, DQS0, DM0) | 22.6 mm | 31.4 mm | 8.8 mm | 4 |
| Byte lane 1 (DQ8–15, DQS1, DM1) | 19.9 mm | 29.1 mm | 9.2 mm | 4 |
| Address / command / control | 11.2 mm | 39.0 mm | 27.8 mm | 5 |
| CK P / N | 31.0 / 17.0 mm | | **14 mm** | 3 |

At 533 MHz (DDR3L-1066) one bit is 0.94 ns; FR-4 delay ≈ 6.7 ps/mm, so 9 mm ≈ 60 ps and the clock-pair
skew ≈ 94 ps. ST's guideline (AN5692) asks for DQ-to-DQS matching within a few mm per lane and a
tightly matched CK pair. **These lengths are not acceptable for fabrication yet**: v1.1 must add
serpentines (or re-route the CK pair side by side), then re-check against AN5692. Running the DDR at
a lower clock (e.g. 400 MHz) widens the margins but does not remove the need to match the CK pair.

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
schematic ↔ board parity clean (kicad-cli 9.0.7); every footprint has a 3D model (LFBGA-289, FBGA-96,
HR911105A and the microSD socket generated as dimensioned envelopes).

## 10. Known limitations (v0.9)

- **DDR length matching not done** (§6) — required before ordering.
- No PMIC: Standby/low-power modes that switch VDDCORE/VDDCPU off are not supported.
- 3.3 V and VDDCORE use full planes, but In2/B carry signals over parts of them; DDR group 2 runs on
  In3 inside the corridor, cutting the VDDCORE plane there (the plane is continuous around it).
- USB host VBUS from a 5 V/2 A input: a USB-C source that offers only 500 mA cannot run the board with
  a USB device attached — use a 5 V / 3 A supply.
- Not built or measured: all figures are calculations or as-routed copper measurements.
