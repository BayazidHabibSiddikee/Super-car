import pcbnew as p,os,json
os.chdir(os.path.dirname(os.path.abspath(__file__)))
b=p.BOARD()
mm=p.FromMM
def xy(x,y):return p.VECTOR2I(mm(100+x),mm(60+y))
nets={}
def net(n):
    if n not in nets:
        nets[n]=p.NETINFO_ITEM(b,'/'+n)
        b.Add(nets[n])
    return nets[n]
def part(ref,value,lib,name,x,y,pins):
    f=p.FootprintLoad('/usr/share/kicad/footprints/'+lib+'.pretty',name)
    f.SetFPID(p.LIB_ID(lib,name))
    f.SetPosition(xy(x,y))
    f.SetReference(ref)
    f.SetValue(value)
    f.Reference().SetVisible(False)
    f.Value().SetVisible(False)
    b.Add(f)
    for pad in f.Pads():
        if pad.GetNumber():pad.SetNet(net(pins[int(pad.GetNumber())-1]))
def track(n,w,*pts):
    for a,c in zip(pts,pts[1:]):
        t=p.PCB_TRACK(b)
        t.SetStart(xy(*a));t.SetEnd(xy(*c));t.SetWidth(mm(w));t.SetLayer(p.F_Cu);t.SetNet(net(n));b.Add(t)
def label(s,x,y):
    t=p.PCB_TEXT(b);t.SetText(s);t.SetPosition(xy(x,y));t.SetLayer(p.F_SilkS)
    t.SetTextSize(p.VECTOR2I(mm(.9),mm(.9)));t.SetTextThickness(mm(.15));b.Add(t)
def header(ref,x,y,pins):
    part(ref,ref,'Connector_PinHeader_2.54mm','PinHeader_1x0%d_P2.54mm_Vertical'%len(pins),x,y,pins)
outline=[(0,0),(46,0),(46,78),(0,78)]
for a,c in zip(outline,outline[1:]+outline[:1]):
    e=p.PCB_SHAPE(b);e.SetShape(p.SHAPE_T_SEGMENT);e.SetLayer(p.Edge_Cuts);e.SetWidth(mm(.05));e.SetStart(xy(*a));e.SetEnd(xy(*c));b.Add(e)
for i,(x,y) in enumerate([(4,4),(42,4),(4,74),(42,74)]):
    part('H'+str(i+1),'M3','MountingHole','MountingHole_3.2mm_M3',x,y,[])
g='GND'
v='VM'
label('AQUA  V5   /   4CH',19,3)
for i,y in enumerate([12,29,46,63],1):
    s=str(i)
    a,c,l,o,q=[n+s for n in ['IN1_','IN2_','LIM','OUT1_','OUT2_']]
    part('U'+s,'DRV8871DDA','Package_SO','Texas_HTSOP-8-1EP_3.9x4.9mm_P1.27mm_EP2.95x4.9mm_Mask2.4x3.1mm_ThermalVias',21,y,[g,c,a,l,v,o,g,q,g])
    part('R'+s,'64.9k','Resistor_SMD','R_0805_2012Metric',15,y+4,[g,l])
    header('J'+s,9,y-2.54,[g,c,a])
    header('M'+s,30,y-1.905,[q,o])
    label('U'+s,21,y-4)
    label('M'+s,30,y-4.6)
    for n,t in enumerate(['G','B','A']): label(t,6,y+(n-1)*2.54)
    label('J'+s,9,y-5.4)
    track(c,.28,(9,y),(12,y),(12.635,y-.635),(18.125,y-.635))
    track(a,.28,(9,y+2.54),(11,y+2.54),(12.905,y+.635),(18.125,y+.635))
    track(l,.28,(18.125,y+1.905),(15.9125,y+1.905),(15.9125,y+4))
    track(q,.55,(23.875,y-1.905),(30,y-1.905))
    track(o,.55,(23.875,y+.635),(30,y+.635))
    part('C'+s,'100n 25V','Capacitor_SMD','C_0805_2012Metric',23,y+4.1,[g,v])
    part('C'+str(i+4),'47u 16V','Capacitor_SMD','C_1210_3225Metric',30,y+5,[g,v])
    track(v,.55,(23.875,y+1.905),(23.875,y+4.1))
    track(v,1,(23.875,y+4.1),(25,y+4.1),(26.9,y+2.2),(32,y+2.2),(32,y+5),(35,y+5))
header('J5',35,72,[v,g])
label('+ VM',31,72);label('GND',31,74.54)
track(v,2,(35,17),(35,72))
for layer in (p.F_Cu,p.B_Cu):
    z=p.ZONE(b);z.SetLayer(layer);z.SetNet(net(g));z.SetLocalClearance(mm(.23));z.SetMinThickness(mm(.2));z.SetPadConnection(p.ZONE_CONNECTION_FULL)
    z.Outline().NewOutline()
    for x,y in outline:z.Outline().Append(mm(x+100),mm(y+60))
    b.Add(z)
p.ZONE_FILLER(b).Fill(b.Zones())
p.SaveBoard(os.path.abspath('Aqua.kicad_pcb'),b)

