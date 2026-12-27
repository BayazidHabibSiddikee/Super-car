# Supercar 12 V motor power architecture

**Status: design basis and CAD fit reservation only. The motor and power PCB are not orderable yet.**

## Chosen system

- Battery: protected, balanced 2S pack made from two 18650 cells, 7.4 V nominal and 8.4 V fully charged, with two output wires. This preserves the selected battery arrangement.
- Motors: two NFP-GM1024-N20 12 V DC 35-type, 50:1 gearmotors. The listed figures are 430 RPM no-load, 290 RPM rated, 0.20 A rated current, 0.45 A stall current, 0.25 kg·cm rated torque, 3 mm shaft diameter and 10 mm shaft length. This is the selected electrical and mechanical variant; a 12 V 05-type motor is not equivalent.
- Motor rail: a regulated 12 V boost rail from the 2S pack. Do not connect a 12 V motor to the existing 5 V rail.
- Drivers: one TI DRV8876 H-bridge per motor, with an initial 0.50 A current-limit target and a common motor-enable safe state. The limit sits above the selected motor's listed 0.45 A stall current. These drivers support 4.5–37 V, so they cover a 12 V rail. The existing DRV8833 stage is not the replacement design.
- Logic: keep the existing ESP32-CAM and 5 V buck path. The motor stage is reserved as a separate 42 × 26 mm board so motor switching and return currents can be kept away from camera and audio wiring.

## Power budget to close

At the selected motors' listed stall current, two motors can demand 0.90 A at 12 V (10.8 W). At a 6.4 V pack endpoint and 85% assumed conversion efficiency, that corresponds to about 2.0 A from the pack. These are sizing estimates, not measured operating values. Specify a protected 2S pack/BMS rated for at least 5 A continuous discharge to leave practical transient margin, then confirm it against the exact cells and protection board. TI's TPS61088 reference design demonstrates 12 V at 1.5 A (18 W); that gives power headroom for this motor choice, but the custom layout still needs thermal and load validation.

The existing generic 2S pack description does not specify cell discharge rating, BMS current limit, low-voltage cutoff, or exact dimensions. Those details are required before choosing the boost inductor, current limit, fuse, copper width, thermal vias and connector. The 500 mA charger remains a separate charging path and is not the motor supply.

## CAD reservation

Both FreeCAD variants reserve a low-profile 42 × 26 mm motor-power board inside the chassis, above the speaker envelope and ahead of the ESP32-CAM board. Printed side ledges support a 4.8 mm board envelope; no electronics box is added outside the car body. The chassis belly is now open around the rear service area and uses a 40 × 75 mm battery floor with strap slots and pack guides. This requires low-profile parts and edge solder pads instead of tall wire connectors. The envelope is only a fit reservation, not a component model or completed board. The CAD audit must show clearance to the shell, speaker, charger and controller before this location is accepted.

## Order gate

Do not order the old main PCB or its Gerbers for the 12 V design. It contains a DRV8833 and does not contain a 12 V boost converter or the two DRV8876 drivers. Replace it with a routed KiCad schematic and PCB, regenerate fabrication outputs and BOM, and verify DRC/ERC, thermal/current design, exact motor/pack compatibility and the assembled CAD fit before releasing a fabrication package.

References:

- [TI DRV8876 datasheet](https://www.ti.com/lit/ds/symlink/drv8876.pdf)
- [NFP GM1024 N20 motor specifications](https://nfpshop.com/product/12mm-3v-6v-12v-precision-micro-gear-motor-model-nfp-gm1024-n20)
- [TI TPS61088 datasheet](https://www.ti.com/lit/ds/symlink/tps61088.pdf)
- [TI PMP9778 TPS61088 reference design](https://www.ti.com/tool/PMP9778)
