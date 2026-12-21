"""Independent straight trace overlap check. Excludes pads, vias and zones."""
from itertools import combinations
from pathlib import Path
import re
from shapely.geometry import LineString

folder = Path(__file__).resolve().parent
for pcb in [folder.parent/'FPV_RC_Carrier_46x32_v2.kicad_pcb',folder/'fit_fixture.kicad_pcb',folder/'carrier_v4.kicad_pcb']:
    data = pcb.read_text()
    names = dict(re.findall(r'\(net (\d+) "([^"]+)"\)',data))
    traces = []
    for i,line in enumerate(data.splitlines(),1):
        if line.strip().startswith('(segment '):
            x,y,u,v,w,layer,n = re.match(
                r'\s*\(segment \(start (\S+) (\S+)\) \(end (\S+) (\S+)\) \(width (\S+)\) \(layer "(.*?)"\) \(net (\d+)\)',line).groups()
            traces.append((i,layer,n,float(w)/2,LineString([(float(x),float(y)),(float(u),float(v))])))
    assert len(traces) == data.count('(segment ') > 0
    hits=[]
    for (i,l,n,r,a),(j,m,k,s,b) in combinations(traces,2):
        if l==m and n!=k and a.distance(b)<r+s-1e-6:
            hits.append(f'{l} {names[n]} line {i} overlaps {names[k]} line {j}')
    print(pcb.name,len(traces),'segments,',len(hits),'overlapping unlike-net segment pairs')
    if hits: print(*hits,sep='\n')
