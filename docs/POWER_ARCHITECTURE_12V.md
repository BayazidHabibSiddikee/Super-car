# Supercar 12 V motor power architecture

**Status: design basis and CAD fit reservation only. The motor and power PCB are not orderable yet.**

## Chosen system

- Battery: protected, balanced 2S pack made from two 18650 cells, 7.4 V nominal and 8.4 V fully charged, with two output wires. This preserves the selected battery arrangement.
- Motors: 12 V N20 gearmotors. The reference envelope is the Kamami 300 RPM, 50:1, medium-power GA12-N20-0025 listing (item 582309): 70 mA no-load and 0.82 A maximum/stall current, 3 mm D shaft, 10 mm shaft length. The listing currently says awaiting delivery, so source the exact specification elsewhere if needed; do not substitute an N20 based on voltage alone.
- Motor rail: a regulated 12 V boost rail from the 2S pack. Do not connect a 12 V motor to the existing 5 V rail.
- Drivers: one TI DRV8876 H-bridge per motor, with hardware current regulation and a common motor-enable safe state. These drivers support 4.5–37 V, so they cover a 12 V rail. The existing DRV8833 stage is not the replacement design.
- Logic: keep the existing ESP32-CAM and 5 V buck path. The motor stage is reserved as a separate 42 × 26 mm board so motor switching and return currents can be kept away from camera and audio wiring.

## Power budget to close

At the reference motor's listed maximum current, two motors can demand 1.64 A at 12 V (about 19.7 W) before allowance for boost losses. At a 6.4 V pack endpoint and 85% assumed conversion efficiency, that corresponds to about 3.6 A from the pack. These are sizing estimates, not measured operating values. Specify at least a 5 A continuous pack/BMS path to leave practical transient margin, then confirm it against the exact cells and protection board. The boost converter must be thermally validated at the intended load.

The existing generic 2S pack description does not specify cell discharge rating, BMS current limit, low-voltage cutoff, or exact dimensions. Those details are required before choosing the boost inductor, current limit, fuse, copper width, thermal vias and connector. The 500 mA charger remains a separate charging path and is not the motor supply.

## CAD reservation

Both FreeCAD variants reserve a 42 × 26 mm, 9.5 mm tall motor-power stage inside an extended removable rear-wing pod. Four M2-class mounting holes and pod standoffs are modeled. The envelope is a layout reservation, not a component model or a completed board. The CAD audit must show clearance to the shell, battery, charger, audio modules and controller before this location is accepted.

## Order gate

Do not order the old main PCB or its Gerbers for the 12 V design. It contains a DRV8833 and does not contain a 12 V boost converter or the two DRV8876 drivers. Replace it with a routed KiCad schematic and PCB, regenerate fabrication outputs and BOM, and verify DRC/ERC, thermal/current design, exact motor/pack compatibility and the assembled CAD fit before releasing a fabrication package.

References:

- [TI DRV8876 datasheet](https://www.ti.com/lit/ds/symlink/drv8876.pdf)
- [Kamami 12 V 300 RPM N20 listing, item 582309](https://kamami.pl/en/micro-metal-gearmotors/582309-300rpm-12v-n20-miniature-gearmotor-5906623474295.html)
- [TI TPS61088 datasheet](https://www.ti.com/lit/ds/symlink/tps61088.pdf)
