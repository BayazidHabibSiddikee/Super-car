# Aqua V5 · Prototype B

[Current FreeCAD assembly, printable wheels, steering and fit checks](aqua/prototype-b/README.md)

The latest vehicle uses fixed rear paddles and conventional front steering for uninterrupted drive. Water performance still needs testing. The older roller design is archived below.

# Aqua V5 · Prototype A

[FreeCAD assemblies, independent motor PCB, test results and build notes](aqua/design/README.md)

Open [road mode](aqua/design/Aqua0.FCStd) or [water mode](aqua/design/Aqua90.FCStd). The previous SCAD wheel is an early sketch. The separate cloud planner is simulation only. Read the engineering limitations before ordering parts. The legacy road order package below is unsuitable for Aqua.

## Run the remote mission simulator

Use Python 3.10+ from the repository root in a POSIX shell.

    export AQUA_TOKEN="$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
    python3 aqua/pilot.py

Keep the generated token private. Retrieve it locally from the same shell environment and enter it in the dashboard at http://127.0.0.1:8787/. For a remote host, tunnel port 8787 over SSH or use an authenticated HTTPS reverse proxy. Keep the Python server on loopback. Use one operator per instance. Restart to clear the shared, in-memory mission.

Connect, select a destination, then edit obstacles during motion. A* searches the simulated grid on each step. A blocked route holds position. Stop clears the goal. Closing the dashboard stops new ticks but retains the goal, so reconnecting can resume a simulated mission. This is classical AI planning with manually entered obstacles, no trained vision, live GPS steering or motor output.

## Local GPS from V4

Install TinyGPSPlus and use a 9600 baud NMEA receiver with 3.3 V logic. Proposed wiring uses receiver TX to ESP32-CAM U0R (GPIO3) and common ground. Confirm the board routing and receiver supply first. Disconnect receiver TX for flashing and isolate the programmer TX during operation. Logs now use 9600 baud. The controller displays recent coordinates over local Wi-Fi. Tapping them shares that position with OpenStreetMap and needs internet. No tracking history is stored. A fix expires after three seconds of receiver age plus transport latency. This is a wiring proposal with no revised PCB or bench validation.

# Super-car FPV mechatronics prototype

A small RC car design study connecting a printed chassis, custom KiCad electronics, an ESP32-CAM, battery charging, steering and motor control. The project is a prototype design package; a physical car has not been built or validated.

## Current order files

- [Previous PCB package (HOLD; not for the 12 V design)](review/README.md)
- [Order checklist](docs/PROTOTYPE_ORDER_CHECKLIST.md)
- [Current review notes](review/README.md)
- [Dual-motor FreeCAD model](review/Enzo_dual_motor.FCStd)
- [Single-motor FreeCAD model](review/Enzo_single_motor.FCStd)

**Order hold:** the current KiCad order package is not valid for the selected 12 V motors. It contains a DRV8833 motor stage and no 12 V boost converter. Keep the 2S battery selection and design a 12 V boost rail with two higher-voltage H-bridges before ordering. The new architecture and CAD fit reservation are documented in [the 12 V power design](docs/POWER_ARCHITECTURE_12V.md); the exact motor and pack/BMS current rating still need confirmation. The FreeCAD design also keeps the MH-M18 and JQ6500 modules in a removable rear-wing pod.

## Current design

- Integrated main PCB plus a separate USB-C 2S charger daughterboard.
- ESP32-CAM plugs into the two 1 × 8 headers J1 and J2; its camera cable routes to the roof pod.
- Charger board is modeled in the rear lower cavity with USB-C facing the rear. It is set for 500 mA charging and expects a separate 100 kΩ B4100 pack thermistor.
- Battery selection is a protected and balanced two-cell 18650 2S pack. The main PCB is not a BMS. A 2S-to-12 V motor boost stage is required and not yet designed.
- Dual-motor and single-motor FreeCAD variants are both retained.
- MH-M18 and JQ6500 audio-module envelopes are in a removable rear-wing pod; the electrical interface remains a separate review item.

## Source layout

- `review/` contains the current editable KiCad projects, fabrication exports, BOM, FreeCAD files and check reports.
- `kicad/` contains board generators and custom libraries.
- `freecad/Enzo_FPV_v4.py` generates both vehicle variants.
- `firmware/` and `mobile_app/` contain software prototypes; they are not validated against the current assembled hardware.

See the checklist before ordering anything. DRC/ERC and CAD geometry checks do not prove physical fit, component compatibility, thermal behavior, battery safety or driving performance.
