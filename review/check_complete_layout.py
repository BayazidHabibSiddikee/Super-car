"""Run with KiCad's Python to check that component copper is inside the outline."""
from pathlib import Path
import xml.etree.ElementTree as ET
import pcbnew as pcb

board = pcb.LoadBoard(str(Path(__file__).with_name('complete_study.kicad_pcb')))
outline = board.GetBoardEdgesBoundingBox()
width = pcb.ToMM(outline.GetRight()-outline.GetLeft())
height = pcb.ToMM(outline.GetBottom()-outline.GetTop())
assert abs(width-52) < 0.1 and abs(height-75) < 0.1, (width,height)
holes = {fp.GetReference(): (pcb.ToMM(fp.GetPosition().x),pcb.ToMM(fp.GetPosition().y))
         for fp in board.GetFootprints() if fp.GetReference() in {'H1','H2','H3','H4'}}
expected_holes = {'H1':(12.5,25.5),'H2':(39.5,25.5),
                  'H3':(12.5,66.5),'H4':(39.5,66.5)}
for ref,(x,y) in expected_holes.items():
    assert ref in holes and abs(holes[ref][0]-x)<0.01 and abs(holes[ref][1]-y)<0.01, (ref,holes.get(ref))
outside = set()
actual = {}
unconnected = []
electrical = set()
for fp in board.GetFootprints():
    for pad in fp.Pads():
        key = (fp.GetReference(), str(pad.GetNumber()))
        actual.setdefault(key, set()).add(str(pad.GetNetname()))
        if pad.GetAttribute() != pcb.PAD_ATTRIB_NPTH:
            electrical.add(key)
        if pad.GetAttribute() != pcb.PAD_ATTRIB_NPTH and pad.GetNetCode() == 0:
            unconnected.append(f'{key[0]}.{key[1]}')
        box = pad.GetBoundingBox()
        if (box.GetLeft() < outline.GetLeft() or box.GetRight() > outline.GetRight()
                or box.GetTop() < outline.GetTop() or box.GetBottom() > outline.GetBottom()):
            outside.add(fp.GetReference())
print(f'{len(outside)} footprints have pads outside the board outline: {sorted(outside)}')
print(f'Board outline is {width:.1f} x {height:.1f} mm; four deck mount holes match.')
print(f'{len(unconnected)} electrical PCB pads have no net: {sorted(unconnected)}')
root = ET.parse(Path(__file__).with_name('complete_study.xml')).getroot()
expected = {}
for net in root.findall('./nets/net'):
    for node in net.findall('node'):
        key = (node.attrib['ref'], node.attrib['pin'])
        expected.setdefault(key, set()).add(net.attrib['name'])
        assert key in actual and net.attrib['name'] in actual[key], (key, net.attrib['name'])
for key in electrical:
    assert key in expected or actual[key] == {''}, (key, actual[key])
for key, nets in expected.items():
    assert key in electrical and actual[key] == nets, (key, actual.get(key), nets)
print('All schematic pins have matching PCB pad nets.')
print('Expected and actual PCB pad-to-net maps match in both directions.')
raise SystemExit(1 if outside or unconnected else 0)
