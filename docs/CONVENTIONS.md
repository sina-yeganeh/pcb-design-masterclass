# Conventions used in every project

## Tools
- **KiCad 9.0** (schematic, PCB, ERC/DRC, Gerber/drill/CPL export, 3D render)
- Designs target **JLCPCB** standard process and **JLCPCB PCBA** (LCSC part numbers in the `LCSC` field)

## Folder layout per project
```
NN-project-name/
  README.md / README.fa.md     overview, what you learn
  hardware/                    KiCad project (+ project-local symbol/footprint libraries)
  fabrication/                 gerbers zip, bom.csv (MPN), bom-jlcpcb.csv, positions-jlcpcb.csv, erc/drc reports
  docs/                        DESIGN.md / DESIGN.fa.md, TEST_PLAN.md, schematic.pdf, assembly drawing
  images/                      3D renders, copper view
```

## Design rules (2-layer baseline, JLCPCB-compatible)
| Rule | Value | JLCPCB capability (standard) |
|---|---|---|
| Track / clearance (default) | 0.25 / 0.20 mm | 0.10 / 0.10 mm |
| Via | 0.6 mm pad / 0.3 mm drill | 0.3 mm min drill on 2-layer |
| Copper to edge | 0.4 mm | 0.3 mm |
| Board-minimum clearance | 0.12 mm (only where a package forces it) | 0.10 mm |

Multilayer boards state their own stack-up and impedance targets in their DESIGN.md.

## Naming
- Global supply nets use power symbols: `GND`, `VBUS`, `VBAT`, `+3V3`, …
- Local nets use labels (KiCad prefixes them with `/`); net-class patterns therefore use `/NAME`.
- Reference designators live on the **Fab** layer on dense boards; the assembly drawing is exported to `docs/`.

## Verification levels used in the docs
1. **Checked**: ERC/DRC clean, calculations done, footprints compared with datasheets.
2. **Simulated**: SPICE / field-solver results included.
3. **Validated**: built and measured against TEST_PLAN.md.

Every project states which level it has reached. None of them claims level 3 until a prototype has been measured.

## Part numbers & stock
LCSC numbers were looked up at design time. Stock changes daily: confirm each one on lcsc.com / jlcpcb.com before ordering. Parts without an LCSC number are listed as "not confirmed" in the DESIGN.md.

## 3D models
- Every footprint that is a physical part must have a 3D model that loads (`audit_3d` returns nothing).
- Missing library models: re-point to an identical-body library model, or generate an envelope STEP in
  `library/3dmodels` (see its README). Each release includes `fabrication/<board>.step`.
