# Super-car prototype order checklist

**Decision: hold PCB fabrication and powered tests.** A bare, unpowered fit mock-up is the only reasonable next physical step. No boards or components are represented as ordered or built. Both audio-module envelopes have been retained and moved into a removable rear-wing pod; zero model intersections do not replace physical fit, electrical or charger review.

## Verified from the current repository

- The old 46 × 32 mm v2 PCB is on hold because its historical design report records battery and signal copper overlap. Do not order or power that design.
- The saved DRC/ERC reports for the current integrated main PCB and separate USB-C charger report zero violations, zero unconnected pads, and zero ERC errors or warnings. KiCad reports some checks as ignored; clean reports do not establish assembly fit or safe operation.
- The dual- and single-motor FreeCAD assemblies have been regenerated with zero reported solid intersections. MH-M18 and JQ6500-16P envelopes now sit in the removable rear-wing pod with a lead passage. They are external modules, not populated on the current PCB; verify exact variants, heights, pin layouts and retention. The firmware audio sketch targets DFPlayer and is not a verified driver for these modules.
- The ESP32-CAM fit placeholder has about 2.17 mm model clearance to the shell using the listed 8.5 mm Würth socket housing. Confirm the exact module, pins, shell and camera cable physically.
- The charger daughterboard is modeled inside the rear lower cavity with USB-C facing rearward. The IP2326 and boost inductor use CAD envelopes because their STEP models are unavailable locally. Verify real component height, port seating, cable access and board retention.

## Before spending on boards

- [ ] Choose the single- or dual-motor build and use the matching FreeCAD model.
- [ ] Confirm the purchased MH-M18/JQ6500-16P variants fit the rear-wing pod and that the screw cap, lead passage and speaker fit physically.
- [ ] Design and review the audio power, module wiring, output selection/mixing, amplifier, speaker and firmware interface. The current PCB has no module-specific audio connector; do not tie module outputs together, power from an assumed pinout, or treat the DFPlayer sketch as JQ6500 support.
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
