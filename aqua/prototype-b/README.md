# Aqua V5 B • continuous drive experiment

[FreeCAD assembly](AquaB.FCStd) · [rear rigid rim](RearRim.stl) · [rear flexible tyre](Chevron.stl) · [front rigid rim](FrontRim.stl) · [front tyre](FrontTyre.stl)

This revision uses the same geometry from pavement to water. Two ordinary freewheeling front wheels turn on a common servo yoke. Two independent rear wheels each carry twelve chevrons, a continuous inboard rolling shoulder and six fixed radial vanes. The tyre OD is 56 mm and width 26 mm. The vanes finish at radius 19 mm, 9 mm inside the road radius, and extend 8 mm beyond the outer tyre face. That extra width can catch obstacles. The lower arc should push water backwards under forward drive. There is no mechanical mode change or reverse pulse. The submerged return arc can cancel thrust if loaded too deeply.

## Differences from the supplied script

The final supplied face web fills the hinge bores. The 7.5 mm blade is wider than the 5.4 mm ear gap at the root. Its pivot is buried 1.6 mm below the face. The supplied round bore has no flat. A reversing pulse cannot guarantee release or return of magnetic paddles. This design deletes the hinges and uses a 3 mm round shaft with a transverse pin as in A, relocated to 8 mm from the hull. The open rim drains, so no trapped-air buoyancy is assumed. Do not use the A shaft drilling jig or the old four-wheel mixer.

## Prototype build and limits

Print two of each STL in mm. Start with one rear pair for fit. Use rigid material for the rims and flexible material for the tyres. Check the sidewall and pin access in the slicer. Check the 40 mm rear seat and 46 mm front seat with a coupon. Nominal mating faces coincide. Determine the required interference or adhesive experimentally. The inner shoulder may need supports. Use a supported 3 mm shaft, 1.2 mm retained cross-pin, and verify gearbox torque. The front axle head represents a removable retainer. The front beam needs its own bearing support and horn attachment. The servo box, controller, GNSS, battery and shaft seals are allowances. Resolve wiring glands, bearing supports, tyre retention, pin retention, and servo mounting before building. The 260 × 152 mm tub uses the A lid and board pattern with revised side penetrations. The front yoke replaces the previous front drive modules.

Use the existing [bridge board](../design/Aqua.kicad_pcb) channels M3 left and M4 right with J3/J4 logic. Leave M1/M2 idle. Supply servo power and signal from a separate regulated controller. drive.hpp assumes calibrated positive forward on both sides. It steers the front beam and slows the inside wheel as the turn increases, on both surfaces. No water sensor is required. The 0.48 coefficient is provisional. The host function still needs integration with actual PWM, servo limits, command timeout and local leak shutdown. The inherited road sketch does not implement this.

## Verification

FreeCAD 1.0 reopened 51 objects. The generator checks nominal static solids, then checks each moving front component against the fixed assembly at 31 steering positions. The four meshes passed isSolid. See [fit.json](fit.json). No load, continuous tolerance, leak or flow simulation. Rebuild from this directory with:

    PYTHONPATH=/usr/lib/freecad/lib /usr/bin/python3 build.py
    g++ -std=c++17 -Wall -Wextra check.cpp -o check_b
    ./check_b

The ideal hull-only estimate at 1 kg is 29 mm draft, 9 mm above the axle. Weigh the prototype. Test the empty hull and rotating seals with inert ballast. In a tethered still-water tank compare measured pull and motor current with and without the vanes, then check turning both ways and ramp entry/exit without touching the vehicle. Verify positive pull and reserve freeboard with the intended payload before considering field use.