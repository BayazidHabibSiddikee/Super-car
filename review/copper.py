"""Read v4 PCB geometry independently. Only supports the generator's primitives."""
from pathlib import Path
from itertools import combinations
from shapely.geometry import Point, box, LineString
import re

def parse(text):
    stack = [[]]
    for token in re.findall(r'"[^"]*"|[()]|[^\s()"]+', text):
        if token == '(':
            stack.append([])
        elif token == ')':
            node = stack.pop()
            stack[-1].append(node)
        else:
            stack[-1].append(token.strip('"'))
    assert len(stack)==1 and len(stack[0])==1
    return stack[0][0]

def children(node,name):
    return [n for n in node if isinstance(n,list) and n[0]==name]

def attr(node,name):
    item, = children(node,name)
    return item[1:]

def xy(node,name):
    x,y = attr(node,name)
    return float(x),float(y)

board = parse(Path(__file__).with_name('carrier_v4.kicad_pcb').read_text())
names = {n[1]:n[2] for n in children(board,'net')}
items = []
pads = {}
for fp in children(board,'footprint'):
    x,y = xy(fp,'at')
    ref = children(fp,'property')[0][2]
    for pad in children(fp,'pad'):
        dx,dy = xy(pad,'at')
        u,v = x+dx,y+dy
        w,h = xy(pad,'size')
        if pad[3]=='rect':
            shape = box(u-w/2,v-h/2,u+w/2,v+h/2)
        else:
            assert pad[3]=='circle' and w==h
            shape = Point(u,v).buffer(w/2,resolution=128)
        if pad[2]=='np_thru_hole':
            net = ref
        else:
            number,sig = attr(pad,'net')
            assert names[number]==sig
            net = sig or ref+'.'+pad[1]
            pads[ref+'.'+pad[1]] = net
        layers = {'F.Cu','B.Cu'} if '*.Cu' in attr(pad,'layers') else {'F.Cu'}
        items.append((net,shape,layers))
for segment in children(board,'segment'):
    path = LineString([xy(segment,'start'),xy(segment,'end')])
    items.append((names[attr(segment,'net')[0]],path.buffer(float(attr(segment,'width')[0])/2,resolution=128),set(attr(segment,'layer'))))
assert len(items)==len(pads)+4+40 and len(pads)==57
assert not any(children(board,t) for t in ['via','zone','arc'])
edge = box(0,0,32,46)
groups = [{i} for i in range(len(items))]
minimum = float('inf')
for i,(name,shape,layers) in enumerate(items):
    assert edge.contains(shape) and edge.boundary.distance(shape)>=0.3
    for j in range(i):
        other,metal,sides = items[j]
        if layers.isdisjoint(sides):
            continue
        gap = shape.distance(metal)
        if name!=other:
            minimum = min(gap,minimum)
            assert gap>=0.2-1e-6,(name,other,gap)
        elif gap==0:
            merged = groups[i]|groups[j]
            for index in merged:
                groups[index] = merged
for net in set(n for n,_,_ in items):
    ids = {i for i,(n,_,_) in enumerate(items) if n==net}
    assert groups[min(ids)]==ids,('open',net)
for i,(source,dest) in enumerate(zip(['IO12','IO13','IO15','IO14','IO2','IO4'],
                                    ['DF_RX','SERVO','REV','FWD','TAIL','HEAD']),1):
    assert pads[f'J1.{i+2}']==pads[f'R{i}.1']==source
    assert pads[f'R{i}.2']==pads[f'J3.{i+2}']==pads[f'R{i+6}.1']==dest
    assert pads[f'R{i+6}.2']=='GND'
print(f'{len(pads)} pads, 4 holes, 40 segments. All assigned nets connected. Minimum unlike-net spacing {minimum:.3f} mm.')

# Match schematic terminal coordinates to labels independently of PCB paths.
sch = parse(Path(__file__).with_name('carrier_v4.kicad_sch').read_text())
library = {s[1]:s for s in children(attr(sch,'lib_symbols'),'symbol')}
terminals = {}
for label in children(sch,'global_label') + children(sch,'no_connect'):
    pos = tuple(map(float,attr(label,'at')[:2]))
    assert pos not in terminals
    terminals[pos] = label[1] if label[0]=='global_label' else None
pinmap = {}
for symbol in children(sch,'symbol'):
    ref = children(symbol,'property')[0][2]
    x,y,angle = map(float,attr(symbol,'at'))
    assert angle==0
    lib = library[attr(symbol,'lib_id')[0]]
    for unit in children(lib,'symbol'):
        for pin in children(unit,'pin'):
            dx,dy,_ = map(float,attr(pin,'at'))
            key = ref+'.'+attr(pin,'number')[0]
            pos = round(x+dx,4),round(y-dy,4)
            pinmap[key] = terminals.pop(pos) or key
for pin, net in pinmap.items():
    if net == pin:  # schematic no-connect marker
        ref, number = pin.split('.')
        expected = f'unconnected-({ref}-Pad{number})'
        assert pads[pin] == expected
        assert sum(name == expected for name, _, _ in items) == 1
    else:
        assert pads[pin] == net, (pin, net, pads[pin])
assert not terminals and pinmap.keys() == pads.keys()
print('All 57 schematic pin labels and no-connects match the PCB.')
