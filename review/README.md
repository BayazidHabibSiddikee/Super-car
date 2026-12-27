# Previous electrical order package — HOLD

This folder contains a previous KiCad board and schematic, fabrication outputs,
assembly BOM, and the dual and single N20 car CAD variants.

**Do not order these PCB files or the existing ZIP.** This board uses a DRV8833 and has no 12 V boost converter. It cannot power the selected 12 V N20 motors from the selected 2S pack at their rated voltage. The replacement architecture and fit reservation are tracked in `../docs/POWER_ARCHITECTURE_12V.md`.

## PCB order files

- `complete_study.kicad_sch`, `.kicad_pcb`, `.kicad_pro` — editable KiCad design.
- `fabrication/` — Gerbers for both copper, solder mask, silkscreen and board
  outline; separate PTH and NPTH drill files; drill maps; and top placement CSV.
- `BOM.csv` — generic manufacturer-neutral assembly BOM with candidate MPNs.
- `complete_study.drc` and `complete_study.erc` — KiCad design checks.
- `complete_study_board.step` and `complete_study_assembly.step` — board-only
  and component assembly CAD exports.
- `usb_c_charger.kicad_sch`, `.kicad_pcb`, `.kicad_pro` — separate 2S charger
  daughterboard with USB-C 5 V input, thermistor input, and fused pack output.
- `usb_c_charger.drc` and `.erc` — charger-board KiCad checks.
- `charger_fabrication/` — charger Gerbers, PTH/NPTH drills, drill maps, and
  top-side placement file.
- `usb_c_charger_board.step` — charger-board STEP export; some component models
  are missing from the local KiCad model library.

For the older DRV8833 study only, a dual-motor build populates J21 and J22. For a single-motor build, leave
J22 unpopulated. J1/J2 are sockets for a plug-in ESP32-CAM module; the module
and camera are not part of the PCB PCBA BOM. Solder motor leads to the numbered
J3/J4 wire pads. J41 is the protected 2S battery input.

## Battery and motor interface

For the older DRV8833 study only, use a prebuilt protected and balanced 2S Li-ion pack (8.4 V fully charged),
made from the two 18650 cells. The main board does not contain a BMS. The
separate charger board is set to 500 mA CC/CV and needs an external 100 kOhm
B4100 NTC probe attached to the pack. Charge with the vehicle switched off.
Do not connect loose cells directly. The PCB's DRV8833
current sense is set to approximately 1 A per motor channel. N20 motors vary by
voltage, winding and stall current; confirm the exact motor's rated voltage and
stall current before use. A 6 V N20 must not be driven continuously from the
raw 8.4 V battery rail. Firmware PWM/current and thermal behaviour need bench
validation with the chosen motors and load.

The saved main and charger PCB DRC reports have zero violations and zero unconnected
pads; schematic parity is clean. ERC reports zero errors and warnings. These checks establish
electrical-rule and layout consistency; they do not certify component sourcing,
thermal performance, motor compatibility, camera view, print tolerances, or
physical operation. Treat this as a reviewed prototype package, and inspect the
Gerbers and BOM in the fabricator's preview before placing a paid order.

## FreeCAD models

- `Enzo_dual_motor.FCStd` — two rear N20 motor bays.
- `Enzo_single_motor.FCStd` — one powered rear bay and one passive axle.
- `Enzo_FPV_v4.py` — source generator for both variants.

The models contain simplified motor, battery, ESP32-CAM, OV2640, charger and 12 V motor-power-stage envelopes. The low-profile 42 × 26 mm power-stage location inside the chassis is only a fit reservation, not a completed PCB. MH-M18 and JQ6500-16P module envelopes are located in the compact removable rear-wing pod; the speaker/enclosure remains a concept. These are external modules, not populated on the previous PCB. Exact variants and audio wiring need review before powering the car.
The ESP32-CAM uses the 8.5 mm socket-header housing height in the fit model;
the modeled board-to-shell clearance is about 2.1 mm. Verify it with the exact
ESP32-CAM module and printed body before final assembly.
The charger daughterboard sits inside the rear lower cavity, with USB-C facing
the rear opening. The IP2326 and inductor are package envelopes because their
STEP models are unavailable locally. Check the purchased parts and cable fit
before printing or ordering the board.
Verify the purchased module, motor can/shaft,
fasteners, battery pack dimensions and camera cable bend before printing the
full chassis. The camera ray check is a geometric estimate, not an optical test.
