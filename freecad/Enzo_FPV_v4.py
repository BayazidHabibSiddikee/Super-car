# -*- coding: utf-8 -*-
# Ferrari Enzo FPV RC car  --  v4 FIT STUDY (body, glass, camera, lamps, chassis, steering, wheels, electronics, audio)   FreeCAD 1.x macro
# Scale ~1:22.4 (210 x 91 x 64 mm incl. camera roof pod) so that 34 mm off-the-shelf N20 wheels are scale-correct.
# Axes: X = left/right, Y = rear(0) -> nose(210), Z = up (ground = 0).
import math, csv, os
import FreeCAD as App
import Part
from FreeCAD import Vector as V

doc = App.newDocument("Enzo_FPV_v4")
PARTS = {}
suffix = os.environ.get("SUPERCAR_VARIANT", "dual")
if suffix not in ("single", "dual"):
    raise ValueError("Unknown motor variant")

# ---------------------------------------------------------------- parameters
L = 210.0
WALL = 2.4
AX_R, AX_F = 49.0, 167.0          # axle Y positions (wheelbase 118)
WR, WW, WZ = 17.0, 15.0, 17.0     # wheel radius, width, axle height (wheel touches Z=0)
W_IN = 29.5                       # wheel inner face |X| (outer face 44.5)
PLATE_Z0, PLATE_Z1 = 3.5, 5.5     # chassis plate
BATT_TOP = 25.0                   # top of 2S 18650 holder
DECK_Z0, DECK_Z1 = 25.6, 27.6
KP_X, KP_Y = 24.5, AX_F           # kingpin position
ARM_END = (22.26, 156.2)          # Ackermann arm end (points at rear axle centre)

# ---------------------------------------------------------------- helpers
def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))

def cyl(r, h, x, y, z, d=(0, 0, 1)):
    return Part.makeCylinder(r, h, V(x, y, z), V(*d))

def prism_yz(pts, x0, x1):
    vs = [V(x0, y, z) for y, z in pts]; vs.append(vs[0])
    return Part.Face(Part.makePolygon(vs)).extrude(V(x1 - x0, 0, 0))

def prism_xz(pts, y0, y1):
    vs = [V(x, y0, z) for x, z in pts]; vs.append(vs[0])
    return Part.Face(Part.makePolygon(vs)).extrude(V(0, y1 - y0, 0))

def bar(p1, p2, w, z0, h):
    d = p2 - p1
    b = Part.makeBox(math.hypot(d.x, d.y), w, h, V(0, -w / 2.0, 0))
    b.rotate(V(0, 0, 0), V(0, 0, 1), math.degrees(math.atan2(d.y, d.x)))
    b.translate(V(p1.x, p1.y, z0))
    return b

def fuse_all(shapes):
    s = shapes[0]
    for o in shapes[1:]:
        s = s.fuse(o)
    return s

def add(group, name, shape, color=(0.7, 0.7, 0.7), transp=0):
    s = shape.removeSplitter()
    obj = doc.addObject("Part::Feature", name)
    obj.Shape = s
    group.addObject(obj)
    PARTS[name] = s
    if App.GuiUp:
        obj.ViewObject.ShapeColor = color
        obj.ViewObject.Transparency = transp
    return obj

g_body  = doc.addObject("App::Part", "01_Body")
g_glass = doc.addObject("App::Part", "02_Glass_And_Lights")
g_chas  = doc.addObject("App::Part", "03_Chassis")
g_steer = doc.addObject("App::Part", "04_Steering")
g_wheel = doc.addObject("App::Part", "05_Wheels_34mm")
g_drive = doc.addObject("App::Part", "06_Drivetrain_Ref")
g_elec  = doc.addObject("App::Part", "07_Electronics_Ref")
g_audio = doc.addObject("App::Part", "08_Audio_Enclosure_Concept")

# ---------------------------------------------------------------- body
def make_body(ins):
    """Body solid. ins=0 -> outer skin, ins=WALL -> inner cavity (open at the bottom)."""
    k = ins * 1.25
    zb = 3.0 if ins == 0 else -1.0
    # side silhouette (Y,Z) - straight runs are on exact lines so glass/lens planes match
    top = [(0, 26), (12, 34), (36, 41), (62, 45), (84, 50.5), (100, 51.5), (112, 49.5),
           (126, 43.75), (140, 38), (152, 40.5), (168, 41), (184, 35), (191, 30.5),
           (198, 26), (210, 14)]
    pts = [(y, z - ins) for y, z in top]
    if ins:
        pts[0] = (ins, pts[0][1]); pts[-1] = (L - ins, pts[-1][1])
    sv = [V(-60, y, z) for y, z in pts]
    bs = Part.BSplineCurve(); bs.interpolate(sv)
    y0, yN = pts[0][0], pts[-1][0]
    e = [Part.makeLine(V(-60, y0, zb), sv[0]), bs.toShape(),
         Part.makeLine(sv[-1], V(-60, yN, zb)), Part.makeLine(V(-60, yN, zb), V(-60, y0, zb))]
    side = Part.Face(Part.Wire(e)).extrude(V(120, 0, 0))
    # plan view (half widths)
    R = [(38, 0), (44, 18), (45.5, 45), (42, 95), (43, 135), (45, 167), (41, 190), (26, 205), (14, 210)]
    R = [(x - ins, y) for x, y in R]
    R[0] = (R[0][0], ins); R[-1] = (R[-1][0], L - ins)
    rv = [V(x, y, -5) for x, y in R]
    lv = [V(-x, y, -5) for x, y in reversed(R)]
    b1 = Part.BSplineCurve(); b1.interpolate(rv)
    b2 = Part.BSplineCurve(); b2.interpolate(lv)
    e = [b1.toShape(), Part.makeLine(rv[-1], lv[0]), b2.toShape(), Part.makeLine(lv[-1], rv[0])]
    plan = Part.Face(Part.Wire(e)).extrude(V(0, 0, 80))
    body = side.common(plan)
    # cabin tumblehome (only between the rear haunch and the front fenders)
    for sg in (-1, 1):
        wedge = [(sg * (36 - k), 33), (sg * 60, 33), (sg * 60, 60), (sg * (17 - k), 60)]
        body = body.cut(prism_xz(wedge, 56 - ins, 140 + ins))
    # lowered centre hood between the higher front fenders
    hood = [(140, 38), (148, 36), (172, 32), (190, 27), (212, 19.5)]
    hp = [(y, z - ins) for y, z in hood] + [(212, 60), (140, 60)]
    body = body.cut(prism_yz(hp, -(20 + ins), (20 + ins)))
    return body

def expand(q, m):
    c = sum(q, V(0, 0, 0)) * (1.0 / len(q))
    out = []
    for p in q:
        d = p - c; d.normalize()
        out.append(p + d * m)
    return out

def slab(q, n, a, b):
    f = Part.Face(Part.makePolygon(q + [q[0]]))
    f.translate(n * a)
    return f.extrude(n * (b - a))

def pane(q, n):
    """opening (through the skin), recess (1 mm rebate), 0.5 mm PETG glass lying flat in the rebate"""
    opening = slab(q, n, -3.5, 3.5)
    recess = slab(expand(q, 2.0), n, -1.0, 3.5)
    glass = slab(expand(q, 1.7), n, -1.0, -0.5)
    return opening, recess, glass

def build_body():
    outer = make_body(0.0)
    cav = make_body(WALL)
    shell = outer.cut(cav)
    # Cut the complete shell so the ribbon can pass through both surfaces.
    shell = shell.cut(box(-2.5, 2.5, 91, 96, 44, 56))
    # Rear-facing USB-C charging access for the separate 2S charger board.
    shell = shell.cut(box(-6.0, 6.0, -2.0, 8.0, 10.0, 15.0))
    # Audio-module leads pass through the hidden roof under the serviceable wing pod.
    shell = shell.cut(box(-2.5, 2.5, 6.0, 22.0, 25.0, 43.0))

    # wheel arches: round holes in the side walls sized for the 34 mm wheels
    for sg in (-1, 1):
        shell = shell.cut(cyl(19.5, 30, sg * 26, AX_R, WZ, (sg, 0, 0)))
        shell = shell.cut(cyl(21.0, 30, sg * 26, AX_F, WZ, (sg, 0, 0)))

    # windshield (planar, flush, in a rebate)
    n_ws = V(0, 0.4107, 1.0); n_ws.normalize()
    q = [V(-19, 112, 49.5), V(19, 112, 49.5), V(27.5, 140, 38.0), V(-27.5, 140, 38.0)]
    op, rc, gl = pane(q, n_ws)
    shell = shell.cut(op).cut(rc)
    add(g_glass, "Windshield_Glass", gl, (0.65, 0.88, 0.98), 60)

    # Framed cabin glazing with a broad front quarter and rear quarter.
    def xw(z): return 36.0 - (19.0 / 27.0) * (z - 33.0)
    for sg, nm in ((1, "Side_Glass_R"), (-1, "Side_Glass_L")):
        q = [V(sg*xw(38),80,38), V(sg*xw(46),88,46), V(sg*xw(46),105,46), V(sg*xw(38),114,38)]
        n = V(sg * 1.0, 0, 19.0 / 27.0); n.normalize()
        op, rc, gl = pane(q, n)
        shell = shell.cut(op).cut(rc)
        add(g_glass, nm, gl, (0.65, 0.88, 0.98), 60)
        skirt = box(34,40,76,143,8.2,12.0) if sg>0 else box(-40,-34,76,143,8.2,12.0)
        skirt = skirt.cut(cyl(20,20,sg*34,AX_R,WZ,(sg,0,0))).cut(cyl(21,20,sg*34,AX_F,WZ,(sg,0,0)))
        add(g_body,"Rocker_Side_"+nm[-1],skirt,(0.13,0.15,0.18))

    # Front and rear wraparound bumpers with rounded outer corners.
    # Raised touring-car rear wing with two pedestals and aerodynamic end plates.
    # Compact rear racing wing carries the two audio boards in a removable pod.
    wing = box(-36.5,36.5,3,25,39,44.5)
    wing = wing.cut(box(-26,26,4,24,40,44.6))
    for sx in (-28,28):
        for sy in (6,22):
            wing = wing.fuse(cyl(2.3,4.5,sx,sy,40))
            wing = wing.cut(cyl(0.8,5,sx,sy,40))
    for sg in (-1,1):
        wing = wing.fuse(box(sg*34-2,sg*34+2,10,15,31,42))
        wing = wing.fuse(box(sg*39-1.5,sg*39+1.5,4,23,38,46))
    wing = wing.cut(box(-1.5,1.5,6,22,38.9,40.1))
    add(g_body,"Rear_Racing_Wing",wing,(0.10,0.12,0.15))
    cap = box(-31,31,2.5,25.5,44.5,52)
    top_edges = [e for e in cap.Edges if e.Vertexes and
                 all(abs(v.Point.z - 52.0) < 1e-6 for v in e.Vertexes)]
    cap = cap.makeChamfer(1.5, top_edges)
    cap = cap.cut(box(-26,26,3.5,24.5,44.5,50.5))
    for sx in (-28,28):
        for sy in (6,22):
            cap = cap.cut(cyl(1.1,8,sx,sy,44.5,(0,0,1)))
    add(g_body,"Rear_Audio_Wing_Service_Cap",cap,(0.12,0.15,0.19))

    # headlights: pocket + rebate + 0.5 mm lens flush with the 32.7 deg fender slope, 5 mm LED bore pointing +Y
    phi = math.degrees(math.atan2(9.0, 14.0))
    rot = App.Rotation(V(1, 0, 0), -phi)
    for sg, tag in ((1, "R"), (-1, "L")):
        # Keep the lamp housings clear of the front tyres during steering.
        cx = sg * 22.0
        def place(sh, cx=cx):
            sh.rotate(V(0, 0, 0), V(1, 0, 0), -phi)
            sh.translate(V(cx, 184.0, 35.0))
            return sh
        hw = 5.5
        shell = shell.cut(place(box(-(hw - 1.5), hw - 1.5, 0, 14, -4, 3)))
        shell = shell.cut(place(box(-hw, hw, 0, 14, -1.0, 3)))
        lens = place(box(-(hw - 0.3), hw - 0.3, 0.3, 13.7, -1.0, -0.5))
        add(g_glass, "Headlight_Lens_" + tag, lens, (0.95, 0.98, 1.0), 40)
        bucket = box(-(hw - 0.6), hw - 0.6, 0.5, 13.5, -7.0, -1.0)
        bucket = bucket.cut(box(-(hw - 1.8), hw - 1.8, 1.5, 12.5, -5.2, -1.0))
        bucket = place(bucket)
        gp = rot.multVec(V(0, 6, -4.2)) + V(cx, 184.0, 35.0)
        bucket = bucket.cut(cyl(2.6, 18, cx, gp.y - 8, gp.z, (0, 1, 0)))
        # Open the shell for the nominal housing envelope.
        shell = shell.cut(bucket)
        add(g_glass, "Headlight_Bucket_" + tag, bucket, (0.1, 0.1, 0.12))

    # tail: LED bores + exhaust bores
    for sg in (-1, 1):
        shell = shell.cut(cyl(1.6, 6, sg * 28, -1, 19, (0, 1, 0)))
        for xo in (21.0, 27.0):
            shell = shell.cut(cyl(2.6, 5, sg * xo, -1, 12, (0, 1, 0)))
    # engine-cover louvers over the speaker
    for sy in (24.0, 29.0, 34.0, 39.0, 44.0):
        shell = shell.cut(box(-14, 14, sy, sy + 2.6, 30, 60))
    # Body screw bosses (M2 from below through the chassis crossmembers).
    # Keep these inboard so the screw axes sit over the chassis footprint
    # instead of hanging near the outer edge of the side shell.
    for sg in (-1, 1):
        for yc in (84.0, 128.0):
            xa, xb = sorted((sg * 29.0, sg * 38.5))
            boss = box(xa, xb, yc - 5, yc + 5, 5.5, 12.0)
            shell = shell.fuse(boss)
            shell = shell.cut(cyl(0.9, 6, sg * 31.5, yc, 5.5))
    # The rockers and wing are structural parts of the printed shell. Fuse
    # them so the model represents one body instead of overlapping objects.
    for name in ("Rocker_Side_R", "Rocker_Side_L", "Rear_Racing_Wing"):
        shell = shell.fuse(PARTS.pop(name))
        doc.removeObject(name)
    shell = shell.removeSplitter()
    if not shell.isValid() or len(shell.Solids) != 1:
        raise ValueError("Body shell and integrated trim must be one valid solid; solids=%d" % len(shell.Solids))
    add(g_body, "Body_Shell", shell, (0.85, 0.08, 0.08))

    ex = None
    for sg in (-1, 1):
        for xo in (21.0, 27.0):
            t = cyl(2.4, 6, sg * xo, 3.0, 12, (0, -1, 0)).cut(cyl(1.6, 8, sg * xo, 4.0, 12, (0, -1, 0)))
            ex = t if ex is None else ex.fuse(t)
    add(g_body, "Exhaust_Tips", ex, (0.35, 0.35, 0.38))

# ---------------------------------------------------------------- chassis
def build_chassis():
    # Longitudinal side rails, a battery-only floor, and crossmembers replace
    # the former full-width belly plate. The open rear bay stays serviceable.
    parts = [box(-26, -20, 40, 150, PLATE_Z0, PLATE_Z1),
             box(20, 26, 40, 150, PLATE_Z0, PLATE_Z1),
             box(-22, 22, 14, 40, PLATE_Z0, PLATE_Z1),
             box(-21, 21, 150, 205, PLATE_Z0, PLATE_Z1),
             box(-20, 20, 62, 137, PLATE_Z0, PLATE_Z1)]
    for y0, y1 in ((84, 89), (127, 132)):
        parts.append(box(-36, 36, y0, y1, PLATE_Z0, PLATE_Z1))
    ch = fuse_all(parts)
    # Pack guides leave 2 mm around the nominal 36 x 68 mm 2S pack envelope.
    for sg in (-1, 1):
        xa, xb = sorted((sg * 19.0, sg * 21.0))
        ch = ch.fuse(box(xa, xb, 62.0, 137.0, PLATE_Z1, 23.8))
    ch = ch.fuse(box(-20,20,62,64,PLATE_Z1,23.8))
    ch = ch.fuse(box(-20,20,132,134,PLATE_Z1,23.8))
    # Two pass-through slots for reusable battery straps.
    for y0,y1 in ((72,80),(116,124)):
        ch = ch.cut(box(-18.5,18.5,y0,y1,PLATE_Z0-0.1,PLATE_Z1+0.1))
    # Low-profile motor power board mounts inside the rear cabin above the
    # speaker and ahead of the ESP32-CAM. Slim side brackets clear the motor
    # cans and rear tyres; their ledges support the board at its long edges.
    for sg in (-1, 1):
        xa, xb = sorted((sg * 26.0, sg * 29.0))
        ch = ch.fuse(box(xa, xb, 39.0, 43.0, 22.2, 33.2))
        ch = ch.fuse(box(xa, xb, 55.2, 65.0, PLATE_Z1 - 0.1, 33.2))
        xa, xb = sorted((sg * 20.5, sg * 29.0))
        ch = ch.fuse(box(xa, xb, 39.0, 65.0, 32.8, 33.2))
    for sg in (-1, 1):
        for y in (66.0, 133.0):
            ch = ch.fuse(cyl(2.8, DECK_Z0 - PLATE_Z1, sg * 23.0, y, PLATE_Z1))
            ch = ch.cut(cyl(0.85, 7, sg * 23, y, DECK_Z0 - 6))
        # Keep the rear electronics bay clear for the flat charger daughterboard.
        ch = ch.fuse(cyl(2.5, 23.6 - PLATE_Z1, sg * 24.0, 24.0, PLATE_Z1))
        # rear N20 motor tunnels (one motor per rear wheel, transverse, shaft straight into the wheel)
        xa, xb = sorted((sg * 1.5, sg * 26.5))
        blk = box(xa, xb, 41, 57, PLATE_Z1, 23.6)
        xa2, xb2 = sorted((sg * 1.0, sg * 27.0))
        blk = blk.cut(box(xa2, xb2, AX_R - 6.2, AX_R + 6.2, WZ - 5.2, WZ + 5.2))
        ch = ch.fuse(blk)
        # front fork: two pillars + upper bridge, kingpin hangs from the bridge
        xa, xb = sorted((sg * 16.0, sg * 19.0))
        ch = ch.fuse(box(xa, xb, 162, 172, PLATE_Z1, 27.8))
    if suffix == "single":
        # Web and blind bore hold the non-driven rear wheel's 2 mm axle.
        support = box(-29.0, -23.0, 45.0, 53.0, PLATE_Z1, 20.0)
        support = support.cut(cyl(1.1, 5.0, -29.1, AX_R, WZ, (1, 0, 0)))
        ch = ch.fuse(support)
        # Pilot for a small screw pressing on the axle from above.
        ch = ch.cut(cyl(0.8, 3.0, -27.0, AX_R, 18.0))
    br = box(-26.5, 26.5, 162, 172, 27.8, 30.3)
    # Lower the center of the bridge to clear the underside of the hood.
    br = br.cut(box(-23, 23, 167, 173, 29.4, 31))
    for sg in (-1, 1):
        br = br.cut(cyl(1.1, 5, sg * KP_X, KP_Y, 27.0))
    ch = ch.fuse(br)
    # servo cradle
    cr = box(-12.9, 12.9, 137.6, 152.9, PLATE_Z1, 18.0).cut(box(-11.4, 11.4, 139.0, 151.5, PLATE_Z1, 30))
    ch = ch.fuse(cr)
    # body-screw holes
    for sg in (-1, 1):
        for yc in (84.0, 128.0):
            ch = ch.cut(cyl(1.1, 4, sg * 31.5, yc, 3.0))
    add(g_chas, "Chassis", ch, (0.25, 0.25, 0.3))

# ---------------------------------------------------------------- steering
def build_steering():
    for sg, tag in ((1, "R"), (-1, "L")):
        xa, xb = sorted((sg * (KP_X - 2.5), sg * (KP_X + 2.5)))
        kn = box(xa, xb, 162, 172, 11, 25)
        kn = kn.fuse(cyl(1.5, 12.5, sg * (KP_X + 2.5), KP_Y, WZ, (sg, 0, 0)))
        kn = kn.fuse(bar(V(sg * KP_X, KP_Y, 0), V(sg * ARM_END[0], ARM_END[1], 0), 4.0, 25.0, 2.5))
        kn = kn.fuse(cyl(2.25, 2.5, sg*KP_X, KP_Y, 25))
        kn = kn.fuse(cyl(2.25, 2.5, sg*ARM_END[0], ARM_END[1], 25))
        kn = kn.cut(cyl(1.1, 20, sg * KP_X, KP_Y, 9.0))
        kn = kn.cut(cyl(1.1, 6, sg * ARM_END[0], ARM_END[1], 23.0))
        add(g_steer, "Knuckle_" + tag, kn, (0.2, 0.5, 0.8))
    rod = bar(V(-ARM_END[0], ARM_END[1], 0), V(ARM_END[0], ARM_END[1], 0), 3.0, 22.2, 2.6)
    for sg in (-1, 1):
        rod = rod.fuse(cyl(2, 2.6, sg*ARM_END[0], ARM_END[1], 22.2))
        rod = rod.fuse(cyl(0.95, 5.3, sg * ARM_END[0], ARM_END[1], 22.2))
    # Servo follower travels longitudinally as the horn swings through its arc.
    rod = rod.fuse(box(2.75, 7.75, 152.5, 159.0, 22.2, 24.8))
    slot = box(4.05, 6.45, 154.7, 156.7, 22, 25)
    for y in (154.7, 156.7):
        slot = slot.fuse(cyl(1.2, 3, 5.25, y, 22))
    rod = rod.cut(slot)
    add(g_steer, "Tie_Rod", rod, (0.2, 0.5, 0.8))

# ---------------------------------------------------------------- wheels, drivetrain
def build_wheels():
    for nm, y in (("Rear", AX_R), ("Front", AX_F)):
        for sg, s in ((-1, "L"), (1, "R")):
            base = V(sg * W_IN, y, WZ); d = V(sg, 0, 0)
            tyre = Part.makeCylinder(WR, WW, base, d).cut(Part.makeCylinder(11.0, WW, base, d))
            bore = 1.2 if suffix == "single" and nm == "Rear" and s == "L" else 1.5
            hub = Part.makeCylinder(11.0, WW, base, d).cut(Part.makeCylinder(bore, WW, base, d))
            add(g_wheel, "Tyre_%s_%s" % (nm, s), tyre, (0.1, 0.1, 0.11))
            add(g_wheel, "Hub_%s_%s" % (nm, s), hub, (0.85, 0.72, 0.1))

def build_drivetrain_ref():
    for sg, s in ((-1, "L"), (1, "R")):
        if suffix == "single" and s == "L":
            # 2 mm rod with a 1.5 mm diameter E-clip groove.
            axle = cyl(1.0, 20.0, -26.0, AX_R, WZ, (-1, 0, 0))
            groove = cyl(1.1, 0.44, -45.01, AX_R, WZ, (-1, 0, 0)).cut(
                cyl(0.75, 0.44, -45.01, AX_R, WZ, (-1, 0, 0)))
            axle = axle.cut(groove)
            add(g_drive, "Rear_Left_Axle_Ref", axle, (0.6, 0.6, 0.65))
            washer = cyl(2.5, 0.35, -44.6, AX_R, WZ, (-1, 0, 0)).cut(
                cyl(1.1, 0.35, -44.6, AX_R, WZ, (-1, 0, 0)))
            add(g_drive, "Rear_Left_Washer_Ref", washer, (0.7, 0.7, 0.7))
            # Ring envelope represents a fitted clip, not its exact E profile.
            clip = cyl(1.95, 0.4, -45.03, AX_R, WZ, (-1, 0, 0)).cut(
                cyl(0.75, 0.4, -45.03, AX_R, WZ, (-1, 0, 0)))
            add(g_drive, "Rear_Left_EClip_Envelope", clip, (0.4, 0.4, 0.4))
            continue
        xa, xb = sorted((sg * 1.5, sg * 26.5))
        m = box(xa, xb, AX_R - 6.075, AX_R + 6.075, WZ - 5.075, WZ + 5.075)
        m = m.fuse(cyl(1.5, 13.0, sg * 26.5, AX_R, WZ, (sg, 0, 0)))
        add(g_drive, "N20_Motor_" + s, m, (0.6, 0.6, 0.65))
    sv = box(-11.25, 11.25, 139.0, 151.2, PLATE_Z1, 28.2)
    horn = bar(V(5.25, 145.0, 0), V(5.25, ARM_END[1], 0), 4.0, 28.6, 1.6)
    horn = horn.fuse(cyl(2.0, 1.6, 5.25, ARM_END[1], 28.6))
    horn = horn.fuse(cyl(1.0, 7.0, 5.25, ARM_END[1], 21.6))
    add(g_drive, "Servo_SG92R_Ref", sv, (0.15, 0.15, 0.7), 20)
    add(g_drive, "Servo_Horn_Ref", horn, (0.9, 0.9, 0.9))

# ---------------------------------------------------------------- electronics + audio
def build_electronics_ref():
    add(g_elec, "Battery_2S18650_Ref", box(-18, 18, 64, 132, PLATE_Z1, BATT_TOP), (0.2, 0.4, 0.8), 40)
    deck = box(-26, 26, 62, 137, DECK_Z0, DECK_Z1)
    # Deck screws into chassis. Blind PCB pilots stop above the battery.
    for sx in (-23, 23):
        for sy in (66, 133):
            deck = deck.cut(cyl(1.2, 4, sx, sy, DECK_Z0-1))
    pcb_z = DECK_Z1 + 1.5
    # KiCad STEP export uses X=0..52, Y=-75..0 and Z=0..thickness.
    # Place that exact drilled board in the vehicle coordinate system.
    board = Part.read(os.path.join(root, "review", "complete_study_assembly.step"))
    if not board.isValid() or len(board.Solids) < 1:
        raise ValueError("Invalid integrated board assembly STEP export")
    bounds = board.BoundBox
    if abs(bounds.XLength-52) > 0.01 or abs(bounds.YLength-75) > 0.01:
        raise ValueError("Unexpected integrated board STEP dimensions")
    # KiCad component models include the THT pin tails below the board.
    board.translate(V(-26, 137, pcb_z + 0.05))
    board_top = pcb_z + 1.61
    for sx in (-13.5, 13.5):
        for sy in (70.5, 111.5):
            deck = deck.fuse(cyl(2.3, 1.5, sx, sy, DECK_Z1))
            deck = deck.cut(cyl(0.85, 5, sx, sy, pcb_z-4))
    # Three JST-XH connectors have leads below the PCB. Provide print-clearance
    # holes in the deck at their six measured KiCad through-hole pad centers.
    connector_pins = [(-21.0,77.0),(-18.5,77.0),
                      (20.0,77.0),(22.5,77.0),
                      (0.0,130.5),(2.5,130.5)]
    for x,y in connector_pins:
        deck = deck.cut(cyl(0.85, DECK_Z1-DECK_Z0+0.2, x, y, DECK_Z0-0.1))
    # The carrier CSV was retired; use the connector positions on the delivered PCB.
    for ref, x in (("J1", -11.43), ("J2", 11.43)):
        # KiCad footprints are at y=30.33 mm; their eight pads span +17.78 mm.
        # STEP-to-car transform is y_car=137-y_KiCad.
        add(g_elec, "Socket_"+ref, box(x-1.27,x+1.27,88.89,106.67,
            board_top,pcb_z+8.5))
    add(g_elec, "Electronics_Deck", deck, (0.1, 0.45, 0.25))
    add(g_elec, "Integrated_PCB_52x75", board, (0.05, 0.35, 0.15), 20)
    # Flat charger daughterboard inside the rear lower cavity. The board is turned
    # 180 degrees in-plane: its USB-C connector faces the rear opening at y=0.
    charger = Part.read(os.path.join(root, "review", "usb_c_charger_board.step"))
    if not charger.isValid() or not charger.Solids:
        raise ValueError("Invalid charger board STEP export")
    # KiCad STEP uses X=0..42, Y=-30.575..0; rotate in-plane so USB-C faces rear.
    charger.translate(V(-21, 33, 9))
    add(g_elec, "USB_C_2S_Charger_Assembly_Ref", charger, (0.08,0.28,0.12), 20)
    # KiCad's local model library lacks these two packages; add body envelopes.
    add(g_elec, "IP2326_QFN24_Envelope", box(-2,2,16,20,10.6,11.8), (0.15,0.15,0.18), 0)
    add(g_elec, "Boost_Inductor_7345_Envelope", box(5.35,12.65,14.35,21.65,10.6,16.6), (0.18,0.18,0.2), 0)
    # Low-profile 42 x 26 mm boost/dual-driver PCB sits inside the chassis.
    motor_stage = box(-21,21,39,65,33.2,38.0)
    add(g_elec, "Motor_12V_Boost_Driver_Stage_42x26_Envelope", motor_stage,
        (0.75,0.35,0.08), 20)
    add(g_elec, "ESP32CAM_Board_Ref", box(-13.5, 13.5, 70.75, 111.25, pcb_z+8.5, pcb_z+13.5), (0.1, 0.1, 0.1), 0)
    # Common board envelopes sit in the removable rear-wing pod, not over the main PCB.
    add(g_elec, "MH_M18_Ref", box(-25,-2,5,21,40,45), (0.5,0.2,0.2), 0)
    add(g_elec, "JQ6500_16P_Ref", box(2,24,5,23,40,48), (0.5,0.2,0.2), 0)
    # Forward-facing camera board sits inside a protective pod on top of the roof.
    cam = box(-4.25,4.25,91,99,52.0,60.0).fuse(cyl(3.2,2.0,0,99,56.0,(0,1,0)))
    add(g_elec, "OV2640_Camera_Ref", cam, (0.1, 0.1, 0.1))
    pod = box(-7,7,89,104,52,64).cut(box(-5,5,90,101,51.9,62))
    pod = pod.cut(cyl(3.5,5,0,100,56,(0,1,0)))
    add(g_elec,"Camera_Roof_Pod",pod,(0.14,0.16,0.19))
    # Simplified straight section through the roof, remaining cable bend is unmodelled.
    ribbon = box(-1.8,1.8,92,95,46.5,52)
    add(g_elec,"Camera_FFC_Ribbon_Ref",ribbon,(0.85,0.72,0.35))

# The audio modules are modeled in the rear-wing service pod; this group holds
# the separate speaker/enclosure concept pending electrical integration.
def build_audio():
    enc = box(-22, 22, 19, 61, 23.6, 32.6)
    enc = enc.cut(box(-20, 20, 21, 59, 25.6, 30.6))
    enc = enc.cut(cyl(16.0, 4, 0, 40, 30.0))
    add(g_audio, "Speaker_Box_36mm_Concept", enc, (0.2, 0.22, 0.25))
    spk = cyl(18.1, 4.6, 0, 40, 25.7)
    add(g_audio, "Speaker_36mm_Concept", spk, (0.6, 0.6, 0.6), 30)

# ---------------------------------------------------------------- camera window, tail lamps
def build_camera_and_lamps():
    # Camera now sits above the roof and uses the ESP32-CAM flex connector.
    # red tail-lamp lenses (3 mm LEDs sit behind them), and the lens plugs for the exhaust bores are left open
    for sg, tg in ((1, "R"), (-1, "L")):
        add(g_glass, "Tail_Lens_" + tg, cyl(1.6, 1.2, sg * 28, 0.0, 19, (0, 1, 0)), (0.9, 0.05, 0.05), 20)

def sweep(results):
    import runpy
    steering_path = os.path.join(root,"review","steering.py")
    if not os.path.isfile(steering_path):
        results["steering"] = {"status": "not evaluated: steering.py is not included in the order package"}
        return
    solve = runpy.run_path(steering_path)["solve"]
    results["steering"] = {}
    for angle in (-18,-12,-6,6,12,18):
        left,servo,travel = solve(angle)
        moved = {}
        def rotate(name,x,y,degrees):
            shape = PARTS[name].copy()
            shape.rotate(V(x,y,0),V(0,0,1),degrees)
            moved[name] = shape

        for tag,sg,d in (("L",-1,left),("R",1,angle)):
            for stem in ("Knuckle_","Tyre_Front_","Hub_Front_"):
                rotate(stem+tag,sg*KP_X,KP_Y,d)
        rotate("Servo_Horn_Ref",5.25,145,servo)
        def endpoint(sg,d):
            pivot = complex(sg*KP_X,KP_Y)
            arm = complex(sg*ARM_END[0],ARM_END[1])-pivot
            r = math.radians(d)
            return pivot+arm*complex(math.cos(r),math.sin(r))

        start = endpoint(-1,left)
        axis = endpoint(1,angle)-start
        rotate("Tie_Rod",-ARM_END[0],ARM_END[1],math.degrees(math.atan2(axis.imag,axis.real)))
        moved["Tie_Rod"].translate(V(start.real+ARM_END[0],start.imag-ARM_END[1],0))
        hits = []
        for a,x in moved.items():
            for b,orig in PARTS.items():
                if b in moved and b <= a:
                    continue
                y = moved.get(b,orig)
                if x.BoundBox.intersect(y.BoundBox):
                    try:
                        common = x.common(y)
                        if not common.isValid():
                            raise ValueError("invalid common")
                        volume = sum(abs(v.Volume) for v in common.Solids)
                        if volume > 1e-5:
                            hits.append([a,b,round(volume,5)])
                    except Exception as err:
                        results["failed"].append([angle,a,b,str(err)])
        results["steering"][angle] = hits

def audit():
    import itertools, json
    results = dict(invalid=[], intersections=[], failed=[], solids={}, clearances_mm={})
    for name, shape in PARTS.items():
        results["solids"][name] = len(shape.Solids)
        if not shape.isValid() or not shape.Solids:
            results["invalid"].append(name)
    for (a,x),(b,y) in itertools.combinations(PARTS.items(),2):
        if not x.BoundBox.intersect(y.BoundBox):
            continue
        try:
            common = x.common(y)
            if not common.isValid():
                raise ValueError("invalid intersection")
            volume = sum(abs(s.Volume) for s in common.Solids)
            if volume > 1e-5:
                results["intersections"].append([a,b,round(volume,5)])
        except Exception as e:
            results["failed"].append([a,b,str(e)])
    shell_targets = [n for n in PARTS if n == "Body_Shell" or "Glass" in n or n == "Rear_Audio_Wing_Service_Cap"]
    for module in ("ESP32CAM_Board_Ref", "Socket_J1", "Socket_J2",
                   "Motor_12V_Boost_Driver_Stage_42x26_Envelope"):
        results["clearances_mm"][module] = {}
        for target in shell_targets:
            try:
                results["clearances_mm"][module][target] = round(PARTS[module].distToShape(PARTS[target])[0], 3)
            except Exception as e:
                results["failed"].append([module,target,"clearance",str(e)])
    esp_shift_check = {}
    for dy in (-2,-4,-6,-8,-10,-12):
        test_shape = PARTS["ESP32CAM_Board_Ref"].copy()
        test_shape.translate(V(0,dy,0))
        body = PARTS["Body_Shell"]
        esp_shift_check[str(dy)] = {
            "body_clearance_mm": round(test_shape.distToShape(body)[0],3),
            "body_intersection_mm3": round(sum(s.Volume for s in test_shape.common(body).Solids),3)
        }
    results["esp32_rear_shift_check_mm"] = esp_shift_check
    esp_height_check = {}
    for dz in (-0.5,-1.0,-1.5,-2.0):
        test_shape = PARTS["ESP32CAM_Board_Ref"].copy()
        test_shape.translate(V(0,0,dz))
        esp_height_check[str(dz)] = {
            "body_clearance_mm": round(test_shape.distToShape(PARTS["Body_Shell"])[0],3),
            "pcb_clearance_mm": round(test_shape.distToShape(PARTS["Integrated_PCB_52x75"])[0],3),
            "pcb_intersection_mm3": round(sum(s.Volume for s in test_shape.common(PARTS["Integrated_PCB_52x75"]).Solids),3)
        }
    results["esp32_lower_shift_check_mm"] = esp_height_check
    sweep(results)
    # Sample rays from the nominal lens face. This checks a selected field of
    # view and cannot establish the real camera's optics or aiming accuracy.
    rays = []
    origin = V(0, 101.01, 56)
    for h in (-30, -20, -10, 0, 10, 20, 30):
        for v in (-20, -10, 0, 10, 20):
            direction = V(math.tan(math.radians(h)), 1, math.tan(math.radians(v)))
            ray = Part.makeLine(origin, origin + direction * 150)
            blockers = []
            for name, shape in PARTS.items():
                if name == "OV2640_Camera_Ref":
                    continue
                if not ray.BoundBox.intersect(shape.BoundBox):
                    continue
                try:
                    hit = ray.common(shape)
                    if sum(edge.Length for edge in hit.Edges) > 0.001:
                        blockers.append(name)
                except Exception as err:
                    results["failed"].append(["camera_ray", h, v, name, str(err)])
            if blockers:
                rays.append([h, v, blockers])
    results["camera_rays"] = {"horizontal_degrees": [-30, -20, -10, 0, 10, 20, 30],
                              "vertical_degrees": [-20, -10, 0, 10, 20],
                              "blocked": rays}
    with open(os.path.join(root,"review","fit_"+suffix+".json"),"w") as f:
        json.dump(results,f,indent=2)

root = os.getcwd()
for fn in (build_body,build_chassis,build_steering,build_wheels,build_drivetrain_ref,
           build_electronics_ref,build_audio,build_camera_and_lamps):
    fn()
doc.recompute()
doc.saveAs(os.path.join(root,"review","Enzo_"+suffix+"_motor.FCStd"))
audit()
