# FreeCAD vehicle models

`Enzo_FPV_v4.py` is the current source for both motor variants. The checked-in
`review/Enzo_dual_motor.FCStd` and `review/Enzo_single_motor.FCStd` are the files
to open for inspection.

The ESP32-CAM plugs into J1/J2 on the integrated PCB. The fit model uses the
8.5 mm housing height of the listed WR-PHD socket header and reports 2.17 mm
minimum clearance from the ESP32-CAM placeholder to the shell. The charger is
inside the rear lower cavity; its USB-C receptacle faces the rear opening.

The model still reports intersections between the integrated PCB and the
MH-M18/JQ6500 module placeholders. Those intersections must be resolved with
real component envelopes before ordering. Other blocks represent simplified
purchased parts. See `docs/PROTOTYPE_ORDER_CHECKLIST.md` for the remaining gates.

Regenerate the CAD from the project root with FreeCAD 1.x:

```bash
SUPERCAR_VARIANT=dual flatpak run --filesystem="$PWD" --command=FreeCADCmd org.freecad.FreeCAD -c "exec(open('freecad/Enzo_FPV_v4.py').read())"
SUPERCAR_VARIANT=single flatpak run --filesystem="$PWD" --command=FreeCADCmd org.freecad.FreeCAD -c "exec(open('freecad/Enzo_FPV_v4.py').read())"
```
