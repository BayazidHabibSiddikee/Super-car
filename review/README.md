# Hardware review — build on hold

The root v2 PCB has 48 pairs of overlapping different-net straight traces.
At x = 15 mm, the VBAT and HORN_TRIG centerlines are 0.10 mm apart
on B.Cu. Their half-widths add to 0.525 mm, leaving 0.425 mm of overlap.
See [line references](tracks.txt). Run `python3 review/track_check.py` from the
repository root with Shapely installed. This counts pairs, not distinct shorts.
It omits pads, vias, zones, and connectivity. The older root DRC names another file.

## Fit study

Run `python3 kicad/fit_fixture.py` to recreate the unpowered coupon.
Each socket pad connects only to its own probe. The coupon has no regulator,
driver, audio or programming circuit. Never connect a battery. Check continuity
of all 16 pairs and isolation to every other pair before inserting any module.

The v4 macro uses the v3 dual-motor chassis as a starting assumption.
The board spans x = ±16 and y = 68–114 mm. Map PCB (x,y) to vehicle
(x − 16, 114 − y). Four Ø2.2 mm holes at 27 × 41 mm centers sit on
Ø4.6 mm bosses. The nominal battery gap is 0.6 mm and the under-board
gap is 1.5 mm. Verify battery wrap, lead protrusion, screw lengths, socket
height, module overhang, antenna position and cable routing on real parts.
The 1.7 mm pilot holes assume thread-forming screws and require a test print.
The board outline represents a bare board. No allowance has been validated
for component tolerance, solder, vibration or movement.

Run `bash review/check.sh` with both Flatpaks installed. Review every failed
boolean, invalid solid, disconnected part and overlap. Static fit cannot
validate steering travel, wheel retention, motor torque or camera ribbon reach.

## Before a powered revision

Reconcile the motor count and measured stall loads with driver ratings.
Confirm exact supply module, camera header order and pitch, audio board,
and available GPIOs. Firmware GPIO34 belongs to the camera. Battery
monitoring is unavailable. Verify the protection circuit independently.
After schematic review, ERC, DRC and assembly checks, test a prototype
with current limiting, wheels lifted, and measured supply rails. Record
startup behavior, motor reversal, steering endpoints, radio loss, camera
stream stability, peak current and temperatures against component ratings.
No physical tests have been performed.

## V4 controller candidate

[PCB](carrier_v4.kicad_pcb) · [Connector schedule](carrier_v4.csv) · [FreeCAD source](../freecad/Enzo_FPV_v4.py)

This design uses separately wired modules. It does not contain a regulator,
motor bridge, light power switches, speaker amplifier or battery protection.
It cannot replace the entire v2 system on its own. The original BOM and
assembly guide do not apply. Do not apply power until the header orientation,
external interfaces, startup states and supply limits are confirmed.

J1 and J2 are 1×8 sockets at 2.54 mm pitch, 22.86 mm across. The working
orientation puts 5V opposite 3V3 at the square pads. Check against the
[AI-Thinker module drawing](https://datasheet.lcsc.com/lcsc/Ai-Thinker-ESP32-CAM-C277946.pdf)
and the actual camera module before assembly. The initial offset of 4.58 mm
between the module end and the first row needs physical confirmation.
The test coupon shares these hole centers but has a different probe layout.

| J3 wire | Function | Interface |
|---|---|---|
| 1, 2 | Regulated 5 V input, common ground | Controller supply only. No raw battery connection |
| 3 | GPIO12 to DFPlayer RX | R1 1 kΩ. Check reset level and receiver threshold |
| 4 | GPIO13 servo PWM | R2 330 Ω. Separate servo power |
| 5, 6 | GPIO15 reverse, GPIO14 forward | R3–R4 100 Ω. Logic to external bridge |
| 7, 8 | GPIO2 tail, GPIO4 head | R5–R6 100 Ω. Logic to external switches |

J4 is a sparse group of solder pads for flashing. See CSV for numbering.
R7–R12 are 4.7 kΩ output pulldowns. C1 is 100 nF, C2 is 10 µF.
Assumed passives are 0805, capacitors rated 10 V or above. Select exact
parts and verify capacitance at operating bias. Wire pads need strain relief.
Confirm the driver cannot energize the motors through boot or a brownout.
The pulldowns alone do not establish this. Use no microSD card in the ESP32.
The DFPlayer uses its own card. Audio is TX only. No GPIO16 connection.

Rebuild with Python 3 from the repository root, in this order.

    python3 kicad/carrier_v4.py
    python3 kicad/schematic_v4.py
    python3 kicad/fit_fixture.py
    python3 review/track_check.py > review/tracks.txt
    python3 review/copper.py
    bash review/check.sh

The independent Shapely check covers nominal copper connectivity, selected
signal assignments and spacing for these simple primitives. It has no model
of external modules, board tolerances, startup transients or thermal behavior.
The firmware compiled for esp32:esp32:esp32cam with ESP32 core 4.0.0,
Async TCP 3.6.1, ESP Async WebServer 3.12.1 and ArduinoJson 6.21.5.
It has not run on hardware.

## Steering

Run `python3 review/steering.py` for a planar linkage closure check.
The right wheel is swept from −18° to +18° in 0.1° steps. The opposite
wheel follows the rigid tie rod. The servo follower travels −1.145 to
+0.006 mm within a slot whose end centers lie at −1.5 and +0.5 mm.
These are nominal dimensions without backlash or compliance. Firmware
endpoints still require physical calibration. The FreeCAD audit checks
neutral and six turned poses and reports positive overlap volume in mm³.
It does not certify continuous motion or pin retention.

## Roof camera fit update

The camera housing now sits above the roof and the body shell has a cutout
for the ribbon. The CAD includes only a straight section of ribbon through
that cutout. Its bend, connector and attachment to the ESP32-CAM are not yet
modelled. Camera and ribbon measurements are assumptions. The housing is a
separate part and its mounting method remains to be designed.

The latest FreeCAD boolean checks are in `fit_single.json` and `fit_dual.json`.
Neither reports a camera intersection or other stationary overlaps. The rocker
panels and rear wing are fused into the shell as one solid, sharing its body
color. The integrated wing needs print supports and its strength is untested.
The ESP32-CAM placeholder, chassis, lamp housings and exhaust do not overlap
the shell in the nominal geometry. The PCB stand-offs
are 1.5 mm high. Check solder protrusions and fasteners before assembly.
The six sampled steering poses report no intersections. These results do not
establish continuous-motion clearance, physical fit, camera view or function.
The single-motor model uses the right motor to drive its wheel. It now has a
2 mm fixed stub axle and chassis support for the free-spinning left wheel.
The support includes a radial screw pilot and the outer end has a washer and
E-clip groove. The fixing screw, chosen hardware, motor coupling and durability
still need a physical test.

The verification script returns a nonzero exit status when KiCad reports
violations, a CAD calculation fails, or a model contains overlapping solids.
It checks both variants and reports all results before exiting. A clean run
would still require physical fit, electrical and operational testing.

## Combined electrical study status — 2026-12-21

`complete_study.kicad_sch` joins the controller, DRV8833 motor bridge, and
TPS563211 regulator studies. `complete_study.kicad_pcb` is still an integration
staging file, not a manufacturer-ready layout. The 27 added motor and regulator
parts are outside the 32 × 46 mm carrier outline. KiCad 10 reports 61
unconnected items and zero schematic parity errors. The zero ordinary DRC
violations do not establish board fit or routing because the staged parts are
outside the board and there is no completed routing for them.

Run `flatpak run --filesystem="$PWD" --command=python3 org.kicad.KiCad
review/check_complete_layout.py` from the project root. The checker confirms
that each electrical PCB pad has the net assigned by the combined schematic
and reports pads outside the outline. It does not test routability, copper
clearance, component body or courtyard collisions, connector access, soldering
clearance, or a manufactured board. Its expected nonzero result means the
current staging PCB fails the board-outline gate.

The FreeCAD variants still use `carrier_v4_board.step`, exported from the
controller-only 32 × 46 mm PCB. They do not contain this combined circuit's
component placement or a physically integrated motor/power board. The larger
electronics deck measures 52 × 75 mm, but that volume alone does not prove the
combined board can be laid out: connectors, mounting holes, components on both
sides, routing, clearances, and battery/module access all remain to be placed
and checked together. No full-car physical verification has been performed.

The camera visibility audit casts 35 rays from the modeled lens face in a
150 mm forward projection. It samples horizontal angles from -30 to +30 degrees
and vertical angles from -20 to +20 degrees. Both variants have seven blocked
rays, all at -20 degrees, where the body and wheels enter the view. The center
and other sampled rays are clear. This is a geometric sample based on an assumed
lens position and orientation. The real lens field of view, image, mounting
angle and moving parts need physical testing.

## PCB transfer into FreeCAD

`carrier_v4_board.step` is exported from the current KiCad carrier with
`kicad-cli pcb export step --board-only`. Both FreeCAD variants import that
solid and place it at x=-16..16, y=68..114 mm. `check_board_fit.py` checks
that the imported solid contains the 29 connector holes listed in the CSV
and the four mounting holes at their expected coordinates. The export does
not contain mounted component models. The ESP32-CAM and sockets remain
simplified placeholders.

The board-only STEP substrate measures 1.51 mm thick. A KiCad STEP export
including copper, pads and solder mask measures 1.61 mm overall. The model
seats the substrate 0.05 mm above the bosses and allows 0.05 mm above it
for the outer layers. Confirm the final stackup and tolerances with the
manufacturer. The board-only solid omits the outer layers in collision checks.
Hole-position checks do not establish fastener clearance, solder-joint
clearance, board functionality, or assembly readiness.

## Project libraries

The carrier schematic and board use the local `Supercar.kicad_sym` and
`Supercar.pretty` libraries. The two wire-pad footprints are separate because
their pad counts differ. Run `python3 kicad/carrier_v4.py` and
`python3 kicad/schematic_v4.py`, then run `kicad/export_review_footprints.py`
with the KiCad Python environment to rebuild the libraries.

With the project tables present, KiCad 10 reports zero ERC violations, zero
ordinary DRC violations and no unconnected pads. J2 pins 1, 2 and 5 have separate single-pad nets matching the schematic
no-connect markers. The independent checker verifies that none has a track.
The latest KiCad run also reports zero schematic parity issues.
The carrier remains a draft and does not include the motor, power or audio
circuits needed for the complete car.

The single-motor stub axle assumes a 2 mm metal rod, a 2.2 mm blind support
bore and a 2.4 mm wheel bore. The nominal radial clearances are 0.1 mm at the
support and 0.2 mm at the hub. The model includes a radial screw pilot, washer and an envelope for a 1.5 mm
groove E-clip. The axle groove is 1.5 mm diameter by 0.44 mm wide and the
clip envelope is simplified. The wheel runs directly on the rod with no modeled
bearing. Choose a screw and confirm the clip and groove dimensions with the
actual supplier.
Actual hardware, printed-hole accuracy, wear and motor shaft coupling must be
checked before this can be treated as a buildable drivetrain.

The groove study follows the nominal [DIN 6799 E-clip dimensions](https://eicac.co.uk/d1500-and-n1500-circlips/)
for a 2 mm shaft and 1.5 mm groove. The modeled full ring is only an envelope,
not a representation of the actual E-shaped part. The nominal wheel-to-washer
gap is 0.1 mm and the washer-to-clip gap is 0.08 mm. The radial screw pilot
is 1.6 mm diameter. Screw thread engagement, shaft damage, retaining strength,
free rotation and printed tolerances are untested.
