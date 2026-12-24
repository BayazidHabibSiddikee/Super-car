# FreeCAD vehicle models

`Enzo_FPV_v4.py` generates the dual- and single-motor assemblies. Open
`review/Enzo_dual_motor.FCStd` or `review/Enzo_single_motor.FCStd` to inspect
those generated models.

The current assembly includes the integrated KiCad board, ESP32-CAM and camera,
2S charger envelope, chassis and drivetrain. The optional MH-M18/JQ6500 audio
modules were removed because neither module is included in the current KiCad
schematic or BOM. The speaker and enclosure remain as visual concepts only;
the firmware audio prototype does not mean the hardware is integrated. Adding
audio later needs a board/interface and a retained location checked against
the shell and camera.

The ESP32-CAM model uses an 8.5 mm socket-header housing and has about 2.17 mm
model clearance to the shell. The charger is in the rear lower cavity with
USB-C facing rearward. IP2326 and inductor models are package envelopes where
STEP models are unavailable. Physical parts, plug access, cable bend and print
tolerances still need an unpowered dry fit.

Regenerate from the project root with FreeCAD 1.x:

```bash
SUPERCAR_VARIANT=dual FreeCADCmd -c "exec(open('freecad/Enzo_FPV_v4.py').read())"
SUPERCAR_VARIANT=single FreeCADCmd -c "exec(open('freecad/Enzo_FPV_v4.py').read())"
```
