# Super-car prototype order checklist

**Decision: hold PCB fabrication and powered tests.** A bare, unpowered fit mock-up is the only reasonable next physical step. No boards or components are represented as ordered or built. Removing the stale audio placeholders clears their CAD overlaps; it does not replace physical fit, electrical or charger review.

## Verified from the current repository

- The old 46 × 32 mm v2 PCB is on hold because its historical design report records battery and signal copper overlap. Do not order or power that design.
- The saved DRC/ERC reports for the current integrated main PCB and separate USB-C charger report zero violations, zero unconnected pads, and zero ERC errors or warnings. KiCad reports some checks as ignored; clean reports do not establish assembly fit or safe operation.
- The dual- and single-motor FreeCAD assemblies have been regenerated with zero reported solid intersections. The old MH-M18/JQ6500 blocks were unintegrated audio placeholders: neither appears in the current KiCad schematic/BOM, so they were removed from the order assembly. The firmware audio sketch remains a software prototype only.
- The ESP32-CAM fit placeholder has about 2.17 mm model clearance to the shell using the listed 8.5 mm Würth socket housing. Confirm the exact module, pins, shell and camera cable physically.
- The charger daughterboard is modeled inside the rear lower cavity with USB-C facing rearward. The IP2326 and boost inductor use CAD envelopes because their STEP models are unavailable locally. Verify real component height, port seating, cable access and board retention.

## Before spending on boards

- [ ] Choose the single- or dual-motor build and use the matching FreeCAD model.
- [ ] If audio is wanted in the physical car, design its electrical interface and add the exact modules, connector wiring and retention to a future PCB/CAD revision; do not assume the current firmware sketch is supported by this board.
- [ ] Print or mock up the unpowered chassis, shell and electronics deck. Close the shell without force and check the PCB, modules, ESP32-CAM headers, glass, camera ribbon bend, fasteners, steering and USB-C plug access.
- [ ] Measure the exact N20 voltage, stall current, shaft and gearbox dimensions. Check them against the driver, battery rail and mechanical mounts. “N20” alone is not a specification.
- [ ] Confirm the pack is a protected and balanced 2S pack made from two 18650 cells, with two power output wires. Confirm pack dimensions and lead polarity. Attach the separate 100 kΩ B4100 thermistor to the pack.
- [ ] Have a qualified PCB designer review the charger, thermistor and pack as a system. Charge with the vehicle switched off. Do not connect loose cells directly or substitute a single-cell charger.

## Before approving fabrication

- [ ] Regenerate and inspect the final ERC/DRC reports, ignored checks, footprints, connector orientations, polarity and BOM substitutions.
- [ ] Compare each Gerber/drill/placement set with its KiCad board and the fabricator preview. Confirm hole sizes, outline, copper, solder mask, silkscreen and which components the assembler will supply.
- [ ] Confirm the exact assembled-board quote, motor variant and delivery costs with the fabricator. Order one prototype set only after the mechanical and electrical gates pass.

## Before driving

- [ ] Inspect the assembled boards and bring them up using a current-limited bench supply. Verify startup and control-loss motor stop behavior.
- [ ] Test the pack and charger separately, including thermistor response and charging temperature, before installing them in the closed shell.
- [ ] Keep the car classified as a prototype until fit, power, charging and driving are physically verified.
