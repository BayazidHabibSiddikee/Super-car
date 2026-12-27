import FreeCAD as A, Part, os, json, math, itertools
os.chdir(os.path.dirname(os.path.abspath(__file__)))
results={}
for mode in [0,90]:
    d=A.openDocument(os.path.abspath('Aqua%d.FCStd'%mode))
    components=[(o.Name,o.Shape) for o in d.Objects]
    counts={}
    for kind in ['Roller','Blade','Fork','Hub','Pivot','Axle','Motor','Shaft']:
        counts[kind]=sum(n.startswith(kind) for n,s in components)
    print(counts,flush=True)
    assert list(counts.values())==[96,24,192,4,24,96,4,4]
    assert all(s.Solids and s.isValid() for n,s in components)
    wheel=lambda n:n.startswith(('Hub','Roller','Axle','Blade','Pivot','Fork','DrivePin'))
    collisions=[]
    narrow=0
    for (n,s),(m,t) in itertools.combinations(components,2):
        if not wheel(n) and not wheel(m):continue
        if not s.BoundBox.intersect(t.BoundBox):continue
        if wheel(n) and wheel(m):
            # All four wheel units are rigid copies. Check the 45 degree unit internally.
            if '45_' not in n and '45_' not in m:continue
        narrow+=1
        v=sum(k.Volume for k in s.common(t).Solids)
        if v>0.00001:collisions.append([n,m,v])
    print(narrow,collisions[:4],flush=True)
    results[mode]=dict(counts=counts,objects=len(components),narrow=narrow,collisions=collisions,
                       wheelMaterial_cm3=sum(s.Volume for n,s in components if wheel(n))/1000)
    A.closeDocument(d.Name)
json.dump(results,open('audit.json','w'),indent=2)
assert not any(r['collisions'] for r in results.values())

