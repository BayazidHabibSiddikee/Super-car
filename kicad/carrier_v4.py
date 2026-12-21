"""Generate the two-layer 5 V controller and its harness schedule."""
from pathlib import Path
import csv
from uuid import uuid5, NAMESPACE_URL

root = Path(__file__).resolve().parents[1]
out = root/'review'
base = (root/'FPV_RC_Carrier_46x32_v2.kicad_pcb').read_text()
lines = [base.split('(net 0')[0].rstrip(), '(net 0 "")']
nets = {}
schedule = []


def net(name):
    if not name:
        return 0
    return nets.setdefault(name, len(nets)+1)


def fp(ref, value, x, y, pads):
    link = uuid5(NAMESPACE_URL, 'supercar-v4/'+ref)
    lines.append(f'''(footprint "Supercar:{value}" (layer "F.Cu") (at {x} {y})
    (property "Reference" "{ref}" (at 0 -1.5) (layer "F.Fab") (effects (font (size 0.7 0.7)(thickness 0.12))))
    (property "Value" "{value}" (at 0 0) (layer "F.Fab") hide (effects (font (size 1 1)(thickness 0.15))))
    (path "/{link}")
    {" ".join(pads)})''')


def label(x,y,text):
    lines.append(f'(gr_text "{text}" (at {x} {y}) (layer "F.SilkS") '
                 '(effects (font (size 0.8 0.8)(thickness 0.14))))')


def point(i):
    return round(7.33+2.54*i,2)


def row(ref, x, signals, socket=False):
    pads = []
    for i,sig in enumerate(signals):
        if sig is None:
            continue
        # KiCad's schematic netlist assigns each no-connect pin its own net.
        # These nets contain a single pad and must never receive a track.
        board_net = sig if sig else f'unconnected-({ref}-Pad{i+1})'
        shape = 'rect' if i == 0 else 'circle'
        pads.append(f'(pad "{i+1}" thru_hole {shape} (at 0 {round(i*2.54,2)}) '
                    f'(size 1.85 1.85) (drill 1.05) (layers "*.Cu" "*.Mask") (net {net(board_net)} "{board_net}"))')
        schedule.append((ref,i+1,sig or 'NC',x,point(i)))
    fp(ref,'Socket_1x08' if socket else ('WirePads_8' if ref == 'J3' else 'WirePads_5'),x,point(0),pads)


def passive(ref, value, a, b, x1,y1,x2,y2):
    pads = []
    for pin,(x,y,sig) in enumerate([(0,0,a),(round(x2-x1,3),round(y2-y1,3),b)],1):
        pads.append(f'(pad "{pin}" smd rect (at {x} {y}) (size 1.3 1.3) '
                    f'(layers "F.Cu" "F.Paste" "F.Mask") (net {net(sig)} "{sig}"))')
    fp(ref,value+'_0805',x1,y1,pads)


def trace(name,x,y,u,v,width=0.4,layer='F.Cu'):
    lines.append(f'(segment (start {x} {y}) (end {u} {v}) (width {width}) '
                 f'(layer "{layer}") (net {net(name)}))')


lines.extend(l for l in base.splitlines() if '(gr_line ' in l and '"Edge.Cuts"' in l)
for i,(x,y) in enumerate([(2.5,2.5),(29.5,2.5),(2.5,43.5),(29.5,43.5)],1):
    fp(f'H{i}', 'M2', x, y, [
        '(pad "" np_thru_hole circle (at 0 0) (size 2.2 2.2) (drill 2.2) (layers "*.Cu" "*.Mask"))'])

G = 'GND'
left = ['+5V',G,'IO12','IO13','IO15','IO14','IO2','IO4']
right = ['','','BOOT',G,'','RX0','TX0',G]
control = ['+5V',G,'DF_RX','SERVO','REV','FWD','TAIL','HEAD']
row('J1',4.57,left,True)
row('J2',27.43,right,True)
row('J3',14,control)
row('J4',23,[s or None for s in right])
for i,sig in enumerate(control):
    y = point(i)
    if i < 2:
        trace(sig,4.57,y,14,y,1)
    else:
        trace(left[i],4.57,y,8,y)
        passive(f'R{i-1}', ['1k','330','100','100','100','100'][i-2],left[i],sig,8,y,10,y)
        trace(sig,10,y,14,y)
        trace(sig,14,y,17,y)
        passive(f'R{i+5}','4k7',sig,G,17,y,19,y)
        trace(G,19,point(i-1),19,y)
    if right[i]:
        trace(right[i],23,y,27.43,y)
trace(G,14,point(1),19,point(1),0.8)
for i in (3,7):
    trace(G,19,point(i),23,point(i),0.8)
trace(G,14,point(1),20.8,point(1),1,'B.Cu')
trace(G,20.8,point(1),20.8,point(3),1,'B.Cu')
trace(G,20.8,point(3),27.43,point(3),1,'B.Cu')
trace(G,27.43,point(3),29.8,point(3),1,'B.Cu')
trace(G,29.8,point(3),29.8,point(7),1,'B.Cu')
trace(G,29.8,point(7),27.43,point(7),1,'B.Cu')
passive('C1','100n','+5V',G,8,7.6,8,9.6)
passive('C2','10u','+5V',G,11,7.6,11,9.6)
label(16,2,'V4   REGULATED 5V ONLY')
label(4.57,5,'5V')
label(14,5,'+5V')
label(27.43,5,'3V3')
label(16,29,'J3   5V GND DF SV REV FWD TL HL')
label(16,31,'J4   3 BOOT   4 GND   6 RX   7 TX   8 GND')
label(16,37,'ANTENNA END')
lines[2:2] = [f'(net {n} "{name}")' for name,n in nets.items()]
(out/'carrier_v4.kicad_pcb').write_text('\n'.join(lines+[')'])+'\n')
with (out/'carrier_v4.csv').open('w') as f:
    csv.writer(f,lineterminator='\n').writerows([('ref','pad','signal','x_mm','y_mm'),*schedule])
