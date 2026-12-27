# FreeCAD vehicle models

`Enzo_FPV_v4.py` generates the dual- and single-motor assemblies. Open
`review/Enzo_dual_motor.FCStd` or `review/Enzo_single_motor.FCStd` to inspect
them.

The MH-M18 and JQ6500-16P module envelopes now sit side-by-side inside a
removable, screw-fastened rear-wing pod. A center slot through the pod base and
hidden body roof gives their leads a route into the car. The pod uses nominal
23 × 16 mm and 22 × 18 mm board outlines; exact module variants, component
heights, pin layouts and retention still need confirmation against the actual
parts. The speaker/enclosure remains a separate concept.

The audio modules are external to the current KiCad PCB. The current board has
no module-specific connector or reviewed audio power/mixing/amplifier wiring.
The retained firmware is a DFPlayer prototype, not proof that the JQ6500 and
MH-M18 audio path works. Complete that electrical and firmware integration
before powering an assembled car.

The main assembly also includes the integrated KiCad board, ESP32-CAM and
camera, 2S charger envelope, chassis and drivetrain. The ESP32-CAM model uses
an 8.5 mm socket-header housing and has about 2.17 mm model clearance to the
shell. The charger is in the rear lower cavity with USB-C facing rearward.
IP2326 and inductor models are package envelopes where STEP models are
unavailable. Physical parts, plug access, cable bend and print tolerances still
need an unpowered dry fit.

Regenerate from the project root with FreeCAD 1.x:

```bash
SUPERCAR_VARIANT=dual FreeCADCmd -c "exec(open('freecad/Enzo_FPV_v4.py').read())"
SUPERCAR_VARIANT=single FreeCADCmd -c "exec(open('freecad/Enzo_FPV_v4.py').read())"
```

Both variants reserve a low-profile 42 × 26 mm, 4.8 mm tall 2S-to-12 V
boost and dual-H-bridge board inside the chassis, under the body shell. Printed
side ledges support this placeholder. The legacy PCB contains a
DRV8833 and is not suitable for the selected 12 V motor architecture.

The rear wing keeps a smaller, tapered removable fairing over the two audio
modules. It covers their boards and allows service access; the chassis belly
uses side rails and a strapped battery tray instead of a continuous full-width
plate.
