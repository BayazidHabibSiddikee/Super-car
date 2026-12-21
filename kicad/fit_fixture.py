"""Generate an isolated continuity and fit coupon before committing to a module pinout."""
from pathlib import Path

root = Path(__file__).resolve().parents[1]
source = (root / 'FPV_RC_Carrier_46x32_v2.kicad_pcb').read_text()
lines = [source.split('(net 0')[0].rstrip(), '(net 0 "")']
for i in range(1, 17):
    lines.append(f'(net {i} "P{i}")')
lines.extend(l for l in source.splitlines() if '(gr_line ' in l and '"Edge.Cuts"' in l)


def footprint(ref, value, x, y, pads):
    lines.append(f'''(footprint "Fixture:{value}" (layer "F.Cu") (at {x} {y})
    (property "Reference" "{ref}" (at 0 -2.6) (layer "F.Fab") (effects (font (size 1 1)(thickness 0.15))))
    (property "Value" "{value}" (at 0 0) (layer "F.Fab") hide (effects (font (size 1 1)(thickness 0.15))))
    {" ".join(pads)})''')


for i,(x,y) in enumerate([(2.5,2.5),(29.5,2.5),(2.5,43.5),(29.5,43.5)],1):
    footprint(f'H{i}', 'M2', x, y, [
        '(pad "" np_thru_hole circle (at 0 0) (size 2.2 2.2) (drill 2.2) (layers "*.Cu" "*.Mask"))'])

for side,(socket,test) in enumerate([(4.57,10),(27.43,22)]):
    for j,x in enumerate((socket,test)):
        pads = []
        for k in range(8):
            n = 8*side+k+1
            dy = round(2.54*k,2)
            shape = 'rect' if k == 0 else 'circle'
            pads.append(f'(pad "{k+1}" thru_hole {shape} (at 0 {dy}) (size 1.85 1.85) '
                        f'(drill 1.05) (layers "*.Cu" "*.Mask") (net {n} "P{n}"))')
            if j:
                y = round(7.33+dy,2)
                lines.append(f'(segment (start {socket} {y}) (end {test} {y}) '
                             f'(width 0.6) (layer "F.Cu") (net {n}))')
                lines.append(f'(gr_text "P{n}" (at {12.8+6.4*side} {y}) (layer "F.SilkS") '
                             '(effects (font (size 0.9 0.9)(thickness 0.15))))')
        footprint(f'J{side*2+j+1}', ['Socket','Probe'][j],x,7.33,pads)
lines.append('(gr_text "FIT ONLY / NO POWER" (at 16 32) (layer "F.SilkS") (effects (font (size 1 1)(thickness 0.16))))')
(root/'review'/'fit_fixture.kicad_pcb').write_text('\n'.join(lines+[')'])+'\n')
