# Aqua V5 · Amphibious rover development

Built from Supercar V4. Only the local GPS road controller talks to the ESP32-CAM. The wheel and mission simulator are separate prototypes. The inherited FreeCAD car and order package still describe the road version. Do not manufacture Aqua from them.

## Explore the wheel

Open aqua/wheel.scad in OpenSCAD. Set deployment to 0 for road, 0.5 for mid-travel or 1 for water. The proposed 60 mm wheel uses twelve tangent-axis rollers for lateral motion and six folding side paddles inspired by the supplied folding toy. The continuous hub carries the roller ring. The hinged vanes turn through 90 degrees and push water with their lower arc. Keep the upper arc out of water to limit opposing thrust. Use mirrored outward faces, with room for the swept blades on both sides.

This is a motion study. The pivots, roller bearings, shaft adapter, locks and deployment linkage need mechanical detailing. First prototype a manually locked pair. The original 39 mm rear arch cannot accept this wheel. Passive rollers allow side slip. Powered sideways travel needs a different chassis, for example four independently driven omni wheels in an X arrangement. Compare that layout with two conventional front tyres and two rear paddle wheels for bank traction. Neither layout has demonstrated water thrust.

## Run the remote mission simulator

Use Python 3.10+ from the repository root in a POSIX shell.

    export AQUA_TOKEN="$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
    python3 aqua/pilot.py

Keep the generated token private. Retrieve it locally from the same shell environment and enter it in the dashboard at http://127.0.0.1:8787/. For a remote host, tunnel port 8787 over SSH or use an authenticated HTTPS reverse proxy. Keep the Python server on loopback. Use one operator per instance. Restart to clear the shared, in-memory mission.

Connect, select a destination, then edit obstacles during motion. A* searches the simulated grid on each step. A blocked route holds position. Stop clears the goal. Closing the dashboard stops new ticks but retains the goal, so reconnecting can resume a simulated mission. This is classical AI planning with manually entered obstacles, no trained vision, live GPS steering or motor output.

## Path to physical operation

1. Measure loaded mass and centre of gravity. Design a sealed hull and side chambers with reserve displacement, a dry charging port, isolated battery bay and sealed shafts. Check trim, leaks and paddle immersion with inert ballast first.
2. Split the shared FWD/REV inputs in the DRV8833 design for independent left and right commands. Select and measure motors under load. Add local control for deployment feedback, leak detection, motor current, heading and physical override.
3. Use a vehicle gateway with internet access. Keep the existing local controller private. Exchange authenticated, expiring waypoint missions and timestamped positions. Reject stale or replayed missions. Require local arming and explicit restart after lost communications. Keep emergency stop, obstacle response and navigation limits onboard.
4. Measure tethered thrust, steering, drift, recovery and loss of link in controlled still water. Flood operations and commercial release remain unqualified.

## Local GPS from V4

Install TinyGPSPlus and use a 9600 baud NMEA receiver with 3.3 V logic. Proposed wiring uses receiver TX to ESP32-CAM U0R (GPIO3) and common ground. Confirm the board routing and receiver supply first. Disconnect receiver TX for flashing and isolate the programmer TX during operation. Logs now use 9600 baud. The controller displays recent coordinates over local Wi-Fi. Tapping them shares that position with OpenStreetMap and needs internet. No tracking history is stored. A fix expires after three seconds of receiver age plus transport latency. This is a wiring proposal with no revised PCB or bench validation.

# Super-car FPV mechatronics prototype

A small RC car design study connecting a printed chassis, custom KiCad electronics, an ESP32-CAM, battery charging, steering and motor control. The project is a prototype design package; a physical car has not been built or validated.

## Current order files

- [Generic order package](review/supercar_generic_order_package.zip)
- [Order checklist](docs/PROTOTYPE_ORDER_CHECKLIST.md)
- [Current review notes](review/README.md)
- [Dual-motor FreeCAD model](review/Enzo_dual_motor.FCStd)
- [Single-motor FreeCAD model](review/Enzo_single_motor.FCStd)

**Order hold:** do not fabricate or power the old 46 × 32 mm v2 PCB. For the current main board and 2S charger, do not place a powered or production order until the fit and electrical review gates in the checklist are closed. The FreeCAD design now puts the MH-M18 and JQ6500 modules in a removable rear-wing pod, clear of the main PCB. They remain external modules, not parts on the current KiCad board; verify the exact variants and design their wiring before any powered build. Physical dry-fit and electrical review are still required.

## Current design

- Integrated main PCB plus a separate USB-C 2S charger daughterboard.
- ESP32-CAM plugs into the two 1 × 8 headers J1 and J2; its camera cable routes to the roof pod.
- Charger board is modeled in the rear lower cavity with USB-C facing the rear. It is set for 500 mA charging and expects a separate 100 kΩ B4100 pack thermistor.
- Battery is a protected and balanced two-cell 18650 2S pack. The main PCB is not a BMS.
- Dual-motor and single-motor FreeCAD variants are both retained.
- MH-M18 and JQ6500 audio-module envelopes are in a removable rear-wing pod; the electrical interface remains a separate review item.

## Source layout

- `review/` contains the current editable KiCad projects, fabrication exports, BOM, FreeCAD files and check reports.
- `kicad/` contains board generators and custom libraries.
- `freecad/Enzo_FPV_v4.py` generates both vehicle variants.
- `firmware/` and `mobile_app/` contain software prototypes; they are not validated against the current assembled hardware.

See the checklist before ordering anything. DRC/ERC and CAD geometry checks do not prove physical fit, component compatibility, thermal behavior, battery safety or driving performance.
