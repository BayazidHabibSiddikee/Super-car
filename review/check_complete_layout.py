"""Run with KiCad's Python to check that component copper is inside the outline."""
from pathlib import Path
import xml.etree.ElementTree as ET
import pcbnew as pcb

board = pcb.LoadBoard(str(Path(__file__).with_name('complete_study.kicad_pcb')))
outline = board.GetBoardEdgesBoundingBox()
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
