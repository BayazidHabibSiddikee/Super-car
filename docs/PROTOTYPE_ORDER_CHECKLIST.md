# Super-car prototype order checklist

**Decision: hold PCB fabrication and powered tests.** The selected drivetrain is two 12 V N20 motors from a two-cell 2S 18650 pack, so it needs a 12 V boost rail and two suitable H-bridges. The existing order package still has a DRV8833 and no 12 V boost stage; its Gerbers and BOM are obsolete for this selection. See [12 V power architecture](POWER_ARCHITECTURE_12V.md). A bare, unpowered fit mock-up is the only reasonable next physical step. No boards or components are represented as ordered or built.

## Verified from the current repository

- The old 46 × 32 mm v2 PCB is on hold because its historical design report records battery and signal copper overlap. Do not order or power that design.
- The saved DRC/ERC reports for the current integrated main PCB and separate USB-C charger report zero violations, zero unconnected pads, and zero ERC errors or warnings. KiCad reports some checks as ignored; clean reports do not establish assembly fit or safe operation.
- The dual- and single-motor FreeCAD assemblies have been regenerated with zero reported solid intersections. MH-M18 and JQ6500-16P envelopes now sit in the removable rear-wing pod with a lead passage. They are external modules, not populated on the current PCB; verify exact variants, heights, pin layouts and retention. The firmware audio sketch targets DFPlayer and is not a verified driver for these modules.
- The ESP32-CAM fit placeholder has about 2.17 mm model clearance to the shell using the listed 8.5 mm Würth socket housing. Confirm the exact module, pins, shell and camera cable physically.
- The charger daughterboard is modeled inside the rear lower cavity with USB-C facing rearward. The IP2326 and boost inductor use CAD envelopes because their STEP models are unavailable locally. Verify real component height, port seating, cable access and board retention.
- Both chassis variants reserve a low-profile 42 × 26 mm power-board location, and use a narrower battery floor with two strap slots and an open rear service area. These are fit placeholders; the power board has no routed KiCad design or fabrication package yet, and battery fit depends on the actual protected pack dimensions.

## Before spending on boards

- [ ] Choose the single- or dual-motor build and use the matching FreeCAD model.
- [ ] Confirm the purchased MH-M18/JQ6500-16P variants fit the rear-wing pod and that the screw cap, lead passage and speaker fit physically.
- [ ] Design and review the audio power, module wiring, output selection/mixing, amplifier, speaker and firmware interface. The current PCB has no module-specific audio connector; do not tie module outputs together, power from an assumed pinout, or treat the DFPlayer sketch as JQ6500 support.
- [ ] Print or mock up the unpowered chassis, shell and electronics deck. Close the shell without force and check the PCB, modules, ESP32-CAM headers, glass, camera ribbon bend, fasteners, steering and USB-C plug access.
- [ ] Buy the selected 12 V NFP-GM1024-N20 35-type, 50:1 motor and verify its 0.45 A stall current, 3 mm shaft, gearbox body and shaft length against the actual shipment. “N20” alone is not a specification.
- [ ] Confirm the pack is a protected and balanced 2S pack made from two 18650 cells, with two power output wires. Confirm pack dimensions and lead polarity. Attach the separate 100 kΩ B4100 thermistor to the pack.
- [ ] Confirm the pack and BMS allow at least 5 A continuous discharge and the required motor-start pulse. Verify cell model, low-voltage cutoff, fuse and connector ratings.
- [ ] Have a qualified PCB designer review the charger, thermistor and pack as a system. Charge with the vehicle switched off. Do not connect loose cells directly or substitute a single-cell charger.

## Before approving fabrication

- [ ] Replace the old DRV8833 motor section with a routed 12 V boost and dual H-bridge design. Regenerate and inspect final ERC/DRC reports, ignored checks, footprints, connector orientations, polarity and BOM substitutions. The existing main PCB Gerbers must not be ordered for the 12 V selection.
- [ ] Compare each Gerber/drill/placement set with its KiCad board and the fabricator preview. Confirm hole sizes, outline, copper, solder mask, silkscreen and which components the assembler will supply.
- [ ] Confirm the exact assembled-board quote, motor variant and delivery costs with the fabricator. Order one prototype set only after the mechanical and electrical gates pass.

## Before driving

- [ ] Inspect the assembled boards and bring them up using a current-limited bench supply. Verify startup and control-loss motor stop behavior.
- [ ] Test the pack and charger separately, including thermistor response and charging temperature, before installing them in the closed shell.
- [ ] Keep the car classified as a prototype until fit, power, charging and driving are physically verified.
