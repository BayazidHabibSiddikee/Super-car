import pcbnew as p,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
b=p.LoadBoard("Aqua.kicad_pcb")
def pins(ref):
    return {int(k.GetNumber()):k.GetNetname().lstrip('/') for k in b.FindFootprintByReference(ref).Pads() if k.GetNumber()}
holes=set()
for i in range(1,5):
    h=b.FindFootprintByReference('H'+str(i))
    holes.add((p.ToMM(h.GetPosition().x)-100,p.ToMM(h.GetPosition().y)-60))
    assert all(p.ToMM(k.GetDrillSize().x)==3.2 for k in h.Pads())
    a,c,l,o,q=[n+str(i) for n in ('IN1_','IN2_','LIM','OUT1_','OUT2_')]
    assert pins('U'+str(i))==dict(enumerate(['GND',c,a,l,'VM',o,'GND',q,'GND'],1))
    assert pins('J'+str(i))=={1:'GND',2:c,3:a}
    assert pins('M'+str(i))=={1:q,2:o}
    assert pins('R'+str(i))=={1:'GND',2:l}
    for j in (i,i+4):assert pins('C'+str(j))=={1:'GND',2:'VM'}
assert holes=={(4,4),(42,4),(4,74),(42,74)}
assert pins('J5')=={1:'VM',2:'GND'}
print("PASS: all four channel maps, supply, passives and 3.2 mm mounting holes")

