# Generic order review package

This folder contains the current KiCad board and schematic, fabrication outputs,
assembly BOM, and the dual and single N20 car CAD variants.

## PCB order files

- `complete_study.kicad_sch`, `.kicad_pcb`, `.kicad_pro` — editable KiCad design.
- `fabrication/` — Gerbers for both copper, solder mask, silkscreen and board
  outline; separate PTH and NPTH drill files; drill maps; and top placement CSV.
- `BOM.csv` — generic manufacturer-neutral assembly BOM with candidate MPNs.
- `complete_study.drc` and `complete_study.erc` — KiCad design checks.
- `complete_study_board.step` and `complete_study_assembly.step` — board-only
  and component assembly CAD exports.

For a dual-motor build, populate J21 and J22. For a single-motor build, leave
J22 unpopulated. J1/J2 are sockets for a plug-in ESP32-CAM module; the module
and camera are not part of the PCB PCBA BOM. Solder motor leads to the numbered
J3/J4 wire pads. J41 is the protected 2S battery input.

## Battery and motor interface

Use a protected 2-series-cell Li-ion pack (8.4 V fully charged) with a matching
2S BMS and charger. The board does not contain a BMS, charger, fuse, or reverse
polarity protection. Do not connect loose cells directly. The PCB's DRV8833
current sense is set to approximately 1 A per motor channel. N20 motors vary by
voltage, winding and stall current; confirm the exact motor's rated voltage and
stall current before use. A 6 V N20 must not be driven continuously from the
raw 8.4 V battery rail. Firmware PWM/current and thermal behaviour need bench
validation with the chosen motors and load.

The DRC reports zero violations, zero unconnected pads and zero schematic
parity issues. ERC reports zero errors and warnings. These checks establish
electrical-rule and layout consistency; they do not certify component sourcing,
thermal performance, motor compatibility, camera view, print tolerances, or
physical operation. Treat this as a reviewed prototype package, and inspect the
Gerbers and BOM in the fabricator's preview before placing a paid order.

## FreeCAD models

- `Enzo_dual_motor.FCStd` — two rear N20 motor bays.
- `Enzo_single_motor.FCStd` — one powered rear bay and one passive axle.
- `Enzo_FPV_v4.py` — source generator for both variants.

The models contain simplified motor, battery, ESP32-CAM and OV2640 envelopes.
They are fit placeholders; verify the purchased module, motor can/shaft,
fasteners, battery pack dimensions and camera cable bend before printing the
full chassis. The camera ray check is a geometric estimate, not an optical test.
