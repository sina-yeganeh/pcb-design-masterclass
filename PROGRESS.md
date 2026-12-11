# Progress log (resume point for the 24-hour build loop)

## Plan
- Phase 1: v1.0 of all 10 projects, in order, commit + tag after each (`pNN-v1.0`)
- Phase 2: optimization pass on all boards (copper pours for high current, DFM, cost, docs polish), `v1.1`
- Phase 3: deeper review of projects 06–10

## Status
| # | Project | State | Tag | Notes |
|---|---|---|---|---|
| 01 | USB-C power bank | v1.0 done | p01-v1.0 | ERC 0, DRC 0, parity 0. TODO v1.1: zones for 4.6 A path, better Q3, VBUS OVP, schematic tidy |
| 02 | Hi-Fi headphone amp | v1.0 done | p02-v1.0 | ERC 0, DRC 0, parity 0, ngspice AC sim. TODO v1.1: shrink board, verify TPS65130 pinout vs SLVS493 PDF, DC servo option |
| 03 | STM32F411 dev board | v1.0 done | p03-v1.0 | ERC 0, DRC 0, parity 0, 4-layer. TODO v1.1: verify crystal ESR (<=60 ohm) or use 3225, LCSC codes for D3/F1/SW/Y1, brighter LED colour for PC13, optional LSE/SPI flash |
| 04 | USB-C PD bench supply | v1.0 done | p04-v1.0 | ERC 0, DRC 0, parity 0, 4-layer. TODO v1.1: verify TCPP01-M12 pinout/land pattern vs PDF, SPICE CC loop, LCSC codes, LC post-filter |
| 05 | LoRa GPS tracker | v1.0 done | p05-v1.0 | ERC 0, DRC 0, unconnected 0, parity 0, 4-layer 64x40. TODO v1.1: VNA tune of match/LPF (C33/C34 DNP pi), verify AS179 + MAX-M10S land patterns vs PDF, measure sleep current, optional TCXO variant |
| 06 | Flight controller | v1.0 done | p06-v1.0 | ERC 0, DRC 0, unconnected 0, parity 0, 38x38 4-layer double-sided, 85 parts, 325 vias, all 3D models. TODO v1.1: verify ICM-42688-P land pattern + crystal MPN vs PDF, CubeMX AF check, DPS310 baro, 10 V BEC, TVS on VBAT |
| 07 | 4-in-1 ESC (AM32) | v1.0 done | p07-v1.0 | ERC 0, DRC 0 errors / 0 warnings, unconnected 0, parity 0, 50x50 6-layer, 186 parts, 661 vias, all 3D models. TODO v1.1: verify BSZ040N06LS5 land pattern vs Infineon TSDSON-8, measure phase ringing (no gate R), optional gate R at FET gates, 2 oz outer copper, LCSC codes |
| 08 | USB oscilloscope (ECP5) | v1.0 done | p08-v1.0 | ERC 0, DRC 0, unconnected 0, netlist = board, 110x80 6-layer, 208 parts, 707 vias, BGA dog-bone fan-out, all 3D models. TODO v1.1: +5V pour (current path 140 mm / 0.26 ohm), validate 25F .lpf in nextpnr, USB impedance from JLC stack-up, measure BW/noise, LCSC codes |
| 09 | Industrial HMI controller (STM32H743 + SDRAM) | v1.0 done | p09-v1.0 | ERC 0, DRC 0 errors/0 warnings, unconnected 0, parity clean, 115x72 4-layer, 124 parts, 499 vias, all 3D models. TODO v1.1: +3V3 plane (6-layer option), confirm panel pinout, LCSC codes |
| 10 | STM32MP135 Linux SBC | v0.95 routed + DDR optimised | p10-v0.95 | ERC 0 errors, DRC 0 errors / 0 unconnected (1 warning: J4 silk trimmed), parity clean, 100x70 6-layer, 170 parts, 727 vias, all 3D models. DRAM turned 90 deg: lanes 13-21 mm, CK skew 3 mm, DQS<CK met. OPEN: DQ-DQS +-1 mm (lane 0), DQS0 pair 6 mm, A/C vs CK (AN5692) |

## Log
- 2026-12-09: repo created; project 01 v1.0 complete (schematic, hand-laid boost loop + routed PCB, fab files, EN/FA docs, test plan).

- 2026-12-09: project 02 v1.0 complete (found & fixed 17.5 Hz coupling-cap corner during design check).
- 2026-12-10: project 03 v1.0 complete (4-layer; right-side QFN escape re-planned by hand with nested L routing; PC13 LED moved next to SWD; custom DRC rule for crystal-cap courtyard).
- 2026-12-10: project 04 v1.0 complete (custom TCPP01-M12 symbol; hand-laid power path + USB-C corner; Negotiator + rip-up for signals; analog traces kept out from under the inductor).
- Toolkit lesson: never edit a zone-filled board with BoardFile (save corrupted zones, pcbnew could not load). Strip zones with Document first, edit, re-add + refill.
- 2026-12-10: project 05 WIP pushed (schematic complete; board placed with RF front end hand-laid; signal routing in progress). Changed 32 MHz TCXO to crystal to free the radio's top-side escape (documented trade-off).

- 2026-12-10: project 05 v1.0 complete. GPIOs re-assigned by direction (planar pin-out), crystal instead of TCXO,
  Fine netclass (0.15/0.15, via 0.45/0.2) only for boxed-in QFN pins, In2 used as mixed signal + 3V3 layer.
- IMPORTANT toolkit bug found: kicad-cli DRC / zone fill silently ignore the .kicad_pro net classes unless the
  project file has `meta {filename, version:1}` and `net_settings.meta {version:3}`. Fixed in P1-P5 project files and
  re-ran DRC on all. P4 then showed Power-class (0.25 mm) clearance hits on USB-C footprint pads -> P4 Power clearance
  set to 0.20 mm (JLC 4-layer capability is 0.09 mm), zones refilled, DRC 0 / parity 0, fab files re-exported.
- Lesson: BoardFile.check() does not apply .kicad_dru custom rules; always confirm with kicad-cli DRC.
- v1.1 cleanup list (all boards, warnings only, 0 errors): mounting-hole/TC2030 'exclude from BOM' flag differs
  between symbol and footprint (parity warning), silkscreen-to-edge / silk-over-copper / small text height warnings.
- 2026-12-10: project 06 WIP: schematic + design calculations (buck ripple 0.61 A pp @6S, UVLO 5.64 V, HSE gm_crit 0.23 mA/V).
- 2026-12-10: 3D completeness pass on P1-P5: 20 footprints pointed to model files KiCad 9 does not ship.
  Fixed by re-pointing to identical-body library models or generating dimensioned STEP envelopes
  (library/3dmodels). Every physical part now has a loading model; board STEP exported to fabrication/ for each project;
  renders regenerated. New checklist item for every board: audit_3d() must return [] before release.
- Lesson: never re-save a .kicad_pcb with the generic S-expression tree writer (P4 became unloadable);
  model paths are now patched with a text-level edit inside each footprint block.
- 2026-12-10: project 06 v1.0 complete. Lessons: (1) a '_ThermalVias' footprint on the BOTTOM side puts its
  back-side copper slug on the TOP layer -> collided with connector pads; use the plain footprint + hand vias.
  (2) Run a courtyard-overlap pass (KiCad DRC) BEFORE routing; dense 0402 rows need >= 1.9 mm pitch.
  (3) Footprint-internal keep-outs (Tag-Connect) are invisible to BoardFile.room(): add a board-level rule area.
  (4) An interrupt-only GPIO is the cheapest thing to move: GYRO_INT PB0 -> PB5 finished the board.
  (5) Widen supply tracks natively with SetWidth + DRC revert; never via take_up/add_track (broke joints).
- 2026-12-10: P7 placement: generate four channels by rotating one template; bottom-side parts use rot - angle (verified on FET drain/source pads). A placement solver must clamp X and Y separately (a shared clamp pushed parts off the board).
- 2026-12-10: project 07 v1.0 complete. Lessons: (1) never put a part that needs a via under a QFN (24 gate resistors
  under the driver made the channel unroutable -> removed, documented trade-off). (2) Driver output order must match the
  FET order: swapping the A/C FET pairs removed all gate-trace crossings. (3) Put high-voltage divider resistors at the
  phase node, not at the MCU. (4) Route one channel inside its rotation wedge with obstacles from all four rotations,
  then copy by rotation. (5) BoardFile models custom (polygon) pads by their anchor rect only -> extract real polygons
  with pcbnew and use them as router keep-outs. (6) BoardFile.save() writes very long lines; KiCad's reader rejects a
  line > 1 MB ("Failed to load board") -> insert newlines before top-level items. (7) remove_tracks(net) on a power net
  also deletes its via arrays -> rip only the branch (by width / via size).
- 2026-12-10: project 08 v1.0 complete. Lessons: (1) a 0.8 mm BGA escapes with quadrant dog-bones + 0.1 mm tracks; zone min width must be 0.1 mm or the plane webs between BGA vias vanish. (2) A power island must not contain vias of the surrounding plane's net (they become open). (3) Region-by-region negotiated routing (bounds per subset) keeps a 200-part board tractable. (4) BoardFile.save() copies the source board's .kicad_pro/.kicad_dru next to the target: never load a board from another project's folder and save it into this one. (5) A fine-pitch IC whose pins all need wide tracks (LM27762) needs its passives placed so every pin has an escape: moving C83 under the chip and EN pins to their own +3V3 vias finished it.

- 2026-12-10: project 09 v1.0 complete. Lessons: (1) an SDRAM's data bits may be permuted inside a byte lane and the
  lanes swapped together with DQML/DQMH; re-wiring them to face their MCU pins turned 14-17 conflicting nets into a
  near-planar bus. (2) Structured bus routing: fixed fan-out vias at both ends + an inner-layer group (In2/B) and a
  direct top group, each routed separately, finished 40 nets in < 2 min where a free 3-layer search failed twice.
  (3) Route crystals before buses (address lines on F.Cu enclosed the oscillator pins). (4) Use a 0.25 mm grid for
  LQFP (pins on grid) and 0.1 mm for the last enclosed nets; a 0.2 mm grid missed the 0.5 mm-pitch lanes.
  (5) BoardFile.mark()/check() is very slow with an unfilled zone in the file: do all copper work zone-free,
  add zones + fill at the end. (6) Remove fan-out vias that end up dangling (stub only) after routing.

- 2026-12-10: project 10 v0.9 (routed, DRC-clean; DDR length tuning open). Lessons: (1) score every DRAM orientation by the
  number of order-preserving net groups (longest decreasing subsequence) BEFORE placing it: rot 0 needed 11 groups, rot 270
  only 4 = one per signal layer. (2) Assign BGA dog-bone via spots with a bipartite matching (augmenting paths), not
  greedily (greedy left 9 balls without a spot). (3) Route each order-preserving group alone on its own layer; free
  negotiated routing of all 49 DDR nets stalled for over an hour. (4) The power-rail decoupling heuristic must not grab a
  buck's output capacitors. (5) Check the BGA escape capacity: inner layers offer one track per ball channel. (6) A Vector
  restart loses interpreter state: keep fan-out maps and stage boards on disk (fan10.json, stage_*.kicad_pcb).
- 2026-12-11: project 10 v0.95 (DDR optimisation pass). Lessons: (1) the orientation with the fewest crossings
  (270 deg, 4 planar groups) put the data balls on the far side and made every lane long; 90 deg (data balls facing
  the MPU) is not planar but gives lanes 13-21 mm instead of 20-31 mm - score orientations by achievable length spread,
  not only by crossings; (2) serpentines only add length, so shorten outliers first: rip each net that is >30 % longer
  than its straight distance together with its neighbours, route it first, then re-route the neighbours and accept only
  if the weighted serpentine budget drops (840 -> 160 mm); (3) a finer search grid (0.05 mm) found escapes between
  inner BGA vias that 0.1 mm missed (DQ6 31 -> 18 mm); (4) DDR bundles between two BGAs end up at 0.3 mm pitch on every
  layer, so automatic trombones have no room - the last +-1 mm needs push-and-shove tuning (KiCad Tune Length/Skew);
  (5) after rip-up passes, re-check power nets that rely on zones: some +1V35 stitching vias had been removed while the
  board was zone-free and only the zoned DRC showed it.
- 2026-12-11: sourcing pass over all 10 projects. LCSC numbers looked up in the JLCPCB catalogue by exact MPN
  (Basic and in-stock preferred), written into every schematic symbol; BOM coverage went from 74 to 406 BOM lines
  (948 of 1068 placed parts). Out-of-stock exact parts replaced by same-spec equivalents (crystals, LEDs, 33 pF/2.4 pF,
  226k, 10 mOhm shunt) with the MPN field updated; LMR51430 MPN corrected to XDDCR (500 kHz). Remaining gaps listed in
  SOURCING.md. Lesson: an MPN in the schematic is not a BOM - stock and Basic/Extended status decide the assembly cost.
