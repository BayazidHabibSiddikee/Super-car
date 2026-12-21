# Review files for the car

## FreeCAD chassis options

- `Enzo_single_motor.FCStd` — single motor chassis.
- `Enzo_dual_motor.FCStd` — dual motor chassis.

These are editable CAD models. They still need physical fit checks with the
actual motors, camera, fasteners, and print process before printing a full car.

## KiCad electronics draft

- `complete_study.kicad_sch` — combined controller, motor driver, and regulator schematic.
- `complete_study.kicad_pcb` — combined PCB layout.
- `complete_study.kicad_pro` — KiCad project settings.
- `complete_study.drc` — latest design rule report.
- `complete_study_board.step` and `complete_study_assembly.step` — CAD exchange models.

**Do not order this PCB yet.** The latest DRC report has 16 violations,
including a short and track width flags. This folder has no fabrication files
because the PCB has not passed review. Generate Gerbers, drill files, BOM, and
pick and place data only after correcting the violations and confirming the
parts and footprints.

Neither CAD fit checks nor DRC can prove the finished car will work physically.
Prototype and test the assembly before treating the design as production ready.
