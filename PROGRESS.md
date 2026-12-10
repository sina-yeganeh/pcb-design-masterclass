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
| 05 | LoRa GPS tracker | WIP | | Schematic done (ERC 0, 87 parts). PCB 64x40 4-layer placed; RF chain, power, crystal, QFN fan-out hand-laid; 39 signal nets left to route. Lesson: assign MCU GPIOs by destination direction BEFORE routing (planar pinout), keep decoupling caps out of the pin escape zone, use In2 as mixed signal/+3V3 layer. |
| 06 | Flight controller | | | |
| 07 | 4-in-1 ESC | | | |
| 08 | USB oscilloscope (FPGA) | | | |
| 09 | HMI display board | | | |
| 10 | STM32MP135 Linux SBC | | | |

## Log
- 2026-12-09: repo created; project 01 v1.0 complete (schematic, hand-laid boost loop + routed PCB, fab files, EN/FA docs, test plan).

- 2026-12-09: project 02 v1.0 complete (found & fixed 17.5 Hz coupling-cap corner during design check).
- 2026-12-10: project 03 v1.0 complete (4-layer; right-side QFN escape re-planned by hand with nested L routing; PC13 LED moved next to SWD; custom DRC rule for crystal-cap courtyard).
- 2026-12-10: project 04 v1.0 complete (custom TCPP01-M12 symbol; hand-laid power path + USB-C corner; Negotiator + rip-up for signals; analog traces kept out from under the inductor).
- Toolkit lesson: never edit a zone-filled board with BoardFile (save corrupted zones, pcbnew could not load). Strip zones with Document first, edit, re-add + refill.
- 2026-12-10: project 05 WIP pushed (schematic complete; board placed with RF front end hand-laid; signal routing in progress). Changed 32 MHz TCXO to crystal to free the radio's top-side escape (documented trade-off).
