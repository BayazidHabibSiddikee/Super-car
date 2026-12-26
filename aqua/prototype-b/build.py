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

def mount(s,side):
    t=spin(s,90*side,Y)
    t.translate(V(side*76,-62,20))
    return t
angles=[1,-1]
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
                  (f'Shaft_{i}',at(cyl(1.5,35,0,0,-6).cut(cyl(.67,5,-2.5,0,8,X))))])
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

# Rear local Z points outboard. One continuous shoulder supports road contact.
import MeshPart
hub=cyl(20,26,0,0,12).cut(cyl(17.8,26,0,0,14.5)).fuse(cyl(5,26,0,0,5.5))
hub=hub.cut(cyl(1.6,33)).cut(cyl(.7,12,-6,0,8,X))
for i in range(6):
    hub=hub.fuse(spin(box(4,-1,14,15,2,32),60*i))
hub=hub.removeSplitter()
pin=cyl(.6,10,-5,0,8,X)
def ring(ro,ri,z,h):return cyl(ro,h,0,0,z).cut(cyl(ri,h+2,0,0,z-1))
tire=ring(24.2,20,12,26)
for z in (12,):
    tire=tire.fuse(ring(28,23,z,2))
for i in range(12):
    for sign in (-1,1):
        path=[V(x,y,25) for x,y in [(23,-1.5),(29,-1.5),(29,1.5),(23,1.5),(23,-1.5)]]
        lug=P.Face(P.makePolygon(path)).extrude(V(0,5,sign*12))
        tire=tire.fuse(spin(lug,30*i))
tire=tire.common(cyl(28,26,0,0,12)).removeSplitter()
for side in angles:
    for name,item in [('DriveRim',hub),('Chevron',tire),('CrossPin',pin)]:
        parts.append((name+str(side),mount(item,side)))
# Centre pivot steering study. Servo and output shaft represent space reservations.
parts.extend([('ServoEnvelope',box(-12,85,60.5,24,14,23)),('Output',cyl(3,4,0,92,83.5))])
beam=box(-94,88,87.5,188,8,5)
front=[]
front_rim=ring(23,1.65,0,14).cut(ring(20,5,3,12))
front_tire=ring(28,23,0,14)
for side in angles:
    beam=beam.fuse(box(89 if side==1 else -94,88,16,5,8,72))
    axle=cyl(1.5,17,side*94,92,20,V(side,0,0)).fuse(cyl(3,1.5,side*111,92,20,V(side,0,0)))
    front.append(('Stub'+str(side),axle))
    for name,item in [('FrontRim',front_rim),('FrontTyre',front_tire)]:
        t=spin(item,90*side,Y)
        t.translate(V(side*96,92,20))
        front.append((name+str(side),t))
front.append(('SteeringYoke',beam))
report={'static':collide(parts+front),'steering':{}}
print('static',report['static'],flush=True)
for deg in range(-15,16):
    errors=[]
    for n,s in front:
        t=spin(s,deg,Z,V(0,92,0))
        for m,u in parts:
            v=overlap(t,u)
            if v>1e-5:errors.append([n,m,v])
    report['steering'][deg]=errors
report['area_mm2']=octagon(0,0,1).Volume
report['draft_mm_without_wheels']={m:m*1000/report['area_mm2'] for m in (600,800,1000)}
print(report,flush=True)
open('fit.json','w').write(json.dumps(report,indent=2))
assert not report['static'] and not any(report['steering'].values())
d=A.newDocument('AquaB')
for n,s in parts+front:
    o=d.addObject('Part::Feature',n.replace('-','L'))
    o.Shape=s
d.recompute()
file=os.path.abspath('AquaB.FCStd')
d.saveAs(file)
A.closeDocument(d.Name)
d=A.openDocument(file)
assert len(d.Objects)==len(parts+front) and all(o.Shape.isValid() for o in d.Objects)
print('reopened',len(d.Objects))
for n,s in [('RearRim',hub),('Chevron',tire),('FrontRim',front_rim),('FrontTyre',front_tire)]:
    assert len(s.Solids)==1
    t=s.copy()
    t.translate(V(0,0,-t.BoundBox.ZMin))
    mesh=MeshPart.meshFromShape(Shape=t,LinearDeflection=.09,AngularDeflection=.22,Relative=False)
    print(n,mesh.CountFacets,mesh.isSolid(),flush=True)
    assert mesh.isSolid()
    mesh.write(n+'.stl')
