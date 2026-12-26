"""FreeCAD 1.0, mm. Run with PYTHONPATH=/usr/lib/freecad/lib /usr/bin/python3 build.py"""
import FreeCAD as A, Part as P, math, json, os
from FreeCAD import Vector as V
os.chdir(os.path.dirname(os.path.abspath(__file__)))
X,Y,Z=V(1,0,0),V(0,1,0),V(0,0,1)
def box(x,y,z,a,b,c): return P.makeBox(a,b,c,V(x,y,z))
def cyl(r,h,x=0,y=0,z=0,d=Z): return P.makeCylinder(r,h,V(x,y,z),d)
def spin(s,degrees,axis=Z,base=V()):
    t=s.copy()
    t.rotate(base,axis,degrees)
    return t
def octagon(inset,z,h):
    a,b=76-inset,130-inset
    c=50-(2-math.sqrt(2))*inset
    points=[V(x,y,z) for x,y in [(a,b-c),(a-c,b),(c-a,b),(-a,b-c),(-a,c-b),(c-a,-b),(a-c,-b),(a,c-b),(a,b-c)]]
    return P.Face(P.makePolygon(points)).extrude(Z*h)
def overlap(a,b):
    if not a.BoundBox.intersect(b.BoundBox):return 0
    return sum(s.Volume for s in a.common(b).Solids)
def compound(items):return P.makeCompound(items)
def collide(parts):
    errors=[]
    for i,(n,s) in enumerate(parts):
        if not s.isValid() or not s.Solids:errors.append([n,'invalid'])
        for m,t in parts[:i]:
            v=overlap(s,t)
            if v>1e-5: errors.append([n,m,round(v,5)])
    return errors
# Wheel local coordinates. Outer face +Z. Barrel axles run along local Y.
# Use two staggered rows for better contact. Each fork is drilled for its pin.
core=cyl(19,22,0,0,-11).cut(cyl(1.6,24,0,0,-12))
fixed=[]
for row in [-1,1]:
    z=row*5.6
    axle=cyl(.8,12.6,25,-6.3,z,Y)
    tyre=cyl(5,9.6,25,-4.8,z,Y).cut(cyl(.95,11,25,-5.5,z,Y))
    for i in range(12):
        a=30*i+(15 if row==1 else 0)
        fixed.extend([(f'Roller_{row}_{i}',spin(tyre,a)),(f'Axle_{row}_{i}',spin(axle,a))])
        for y in (-6.25,5.05):
            ear=box(18,y,z-1.65,8.2,1.2,3.3).cut(cyl(.87,14,25,-7,z,Y))
            # Taper adjacent fork cheeks to avoid interference near the hub.
            wedge=P.Face(P.makePolygon([V(0,0,-15),V(32,-8.56,-15),V(32,8.56,-15),V(0,0,-15)])).extrude(Z*30)
            ear=ear.fuse(box(17,4 if y>0 else -5.6,z-1.65,2.6,1.6,3.3)).common(wedge)
            fixed.append((f'Fork_{row}_{i}_{y}',spin(ear.cut(cyl(19,22,0,0,-11)),a)))
# Hinges use a removable clamp pin. Manual change only.
pin=cyl(.95,12,7,0,14,X)
leaf=cyl(1.8,8,9,0,14,X).fuse(box(9,0,13.35,8,9,1.3)).cut(cyl(1.1,16,6,0,14,X))
for i in range(6):
    fixed.append((f'Pivot_{i}',spin(pin,60*i)))
    for x in (7,17.2):
        lug=box(x,-1.7,10,1.8,3.4,4).fuse(cyl(1.7,1.8,x,0,14,X)).cut(cyl(1.03,15,6,0,14,X))
        core=core.fuse(spin(lug,60*i))
# 1.2 mm transverse drive pin through the extended shaft and hub.
core=core.cut(cyl(.67,40,-20,0,0,X))
fixed.append(('DrivePin',cyl(.6,37,-18.5,0,0,X)))
fixed.append(('Hub',core))
def blades(a):return [(f'Blade_{i}',spin(spin(leaf,a,X,V(0,0,14)),60*i)) for i in range(6)]
def mount(s,angle,offset=0):
    t=spin(spin(s,90,Y),angle)
    t.translate(spinpoint(angle,offset))
    return t
def spinpoint(angle,offset):
    a=math.radians(angle)
    return V(math.copysign(51,math.cos(a)),math.copysign(105,math.sin(a)),20)+V(math.cos(a),math.sin(a),0)*offset
angles=[45,135,225,315]
body=octagon(0,0,56).cut(octagon(3,3,58)).fuse(octagon(0,49,7).cut(octagon(12,48,9)))
lid=octagon(0,57.5,3)
seal=octagon(7,56,1.5).cut(octagon(11,55,4))
parts=[]
for i,angle in enumerate(angles):
    def at(s):return mount(s,angle)
    body=body.cut(at(cyl(6.1,8,0,0,-5)))
    # 3 x 8 x 3 seal envelope, plus continuous bonded joint around the cartridge.
    parts.append((f'LipSeal_{i}',at(cyl(4,3,0,0,1).cut(cyl(1.5,4,0,0,.5)))))
    parts.append((f'Bond_{i}',at(cyl(6.1,3,0,0,-3).cut(cyl(6,5,0,0,-4)))))
    parts.extend([(f'SealCarrier_{i}',at(cyl(6,7,0,0,-5).fuse(cyl(9,2,0,0,2)).cut(cyl(2,11,0,0,-6)).cut(cyl(4,3.1,0,0,1)))),
                  (f'Motor_{i}',at(box(-6,-5,-33,12,10,27))),
                  (f'Shaft_{i}',at(cyl(1.5,35,0,0,-6).cut(cyl(.67,5,-2.5,0,18,X))))])
    cradle=box(-8,-7,-34,28,14,30).cut(box(-6.2,-5.2,-34.5,12.4,11,30))
    body=body.fuse(at(cradle)).cut(at(cyl(6.1,10,0,0,-7)))
for x,y in [(s*72,y) for s in (-1,1) for y in (-73,-36,0,36,73)]+[(x,s*126) for s in (-1,1) for x in (-20,20)]+[(s*48,t*102) for s in (-1,1) for t in (-1,1)]:
    body=body.cut(cyl(1.25,6,x,y,50.5))
    lid=lid.cut(cyl(1.8,5,x,y,57))
    parts.append((f'Bolt_{x}_{y}',cyl(1.2,10,x,y,50.5).fuse(cyl(3,2,x,y,60.5))))
# Motor board 46 x 78, local origin (-2,-39), 3.2 mm clearance holes
board=box(-2,-39,11,46,78,1.6)
for x in (2,40):
    for y in (-35,35):
        body=body.fuse(cyl(3,8,x,y,3).cut(cyl(1.25,7,x,y,5)))
        board=board.cut(cyl(1.6,3,x,y,10.5))
parts += [('Tub',body),('Lid',lid),('Gasket',seal),('BridgePCB',board),
          ('ComponentKeepout',box(5,-38,12.6,32,76,15)),('Protected2S',box(-50,-37,3,43,74,22)),
          ('Controller',box(-32,47,32,64,34,19)),('GNSS',box(-17,-85,8,34,34,12))]

def verify():
    print('assembled',flush=True)
    report={'fixed':collide(fixed),'hull':collide(parts),'sweep':{}}
    print(report,flush=True)
    for a in range(0,91,5):
        print(a,flush=True)
        b=blades(a)
        report['sweep'][a]=collide(b)+[(n,m) for n,s in b[:1] for m,t in fixed if overlap(s,t)>1e-5]
        if a in [0,90]:
            # Complete rotation stays within radius 31 mm, centres >120 mm apart.
            assert min((spinpoint(i,18)-spinpoint(j,18)).Length for i in angles for j in angles if i!=j)>62
            report['mounted_'+str(a)]=[]
            assert min(t.BoundBox.ZMin for _,t in fixed+b)+18>=6.99
            assert not overlap(core,cyl(1.5,35,0,0,-24))
    report['waterplane_mm2']=octagon(0,0,1).Volume
    report['tub_lid_cm3']=(body.Volume+lid.Volume)/1000
    open('fit.json','w').write(json.dumps(report,indent=2))
    print(str(report)[:600],flush=True)
    return report
report=verify()
for a in [0,90]:
    print('saving',a,flush=True)
    d=A.newDocument('Aqua'+str(a))
    def add(n,s):

        o=d.addObject('Part::Feature',n)
        o.Shape=s
    for n,s in parts:add(n,s)
    for prefix in ('Roller','Axle','Hub','Pivot','Blade','Fork','DrivePin'):
        print(prefix,flush=True)
        members=[shape for name,shape in fixed+blades(a) if name.startswith(prefix)]
        for i in angles:
            for idx,member in enumerate(members):
                t=member.copy()
                t.rotate(V(),Y,90.0)
                t.rotate(V(),Z,float(i))
                t.translate(spinpoint(i,18))
                add(prefix+str(i)+'_'+str(idx),t)
    print('built',flush=True)
    d.recompute()
    file='Aqua'+str(a)+'.FCStd'
    d.saveAs(os.path.abspath(file))
    A.closeDocument(d.Name)
    d=A.openDocument(os.path.abspath(file))
    assert all(o.Shape.isValid() and o.Shape.Solids for o in d.Objects)
    A.closeDocument(d.Name)
assert not any(report[k] for k in ('fixed','hull','mounted_0','mounted_90')) and not any(report['sweep'].values())
