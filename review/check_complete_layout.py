"""Run with KiCad's Python to check that component copper is inside the outline."""
from pathlib import Path
import xml.etree.ElementTree as ET
import pcbnew as pcb

board = pcb.LoadBoard(str(Path(__file__).with_name('complete_study.kicad_pcb')))
outline = board.GetBoardEdgesBoundingBox()
outside = set()
actual = {}
for fp in board.GetFootprints():
    for pad in fp.Pads():
        key = (fp.GetReference(), str(pad.GetNumber()))
        actual.setdefault(key, set()).add(str(pad.GetNetname()))
        box = pad.GetBoundingBox()
        if (box.GetLeft() < outline.GetLeft() or box.GetRight() > outline.GetRight()
                or box.GetTop() < outline.GetTop() or box.GetBottom() > outline.GetBottom()):
            outside.add(fp.GetReference())
print(f'{len(outside)} footprints have pads outside the board outline: {sorted(outside)}')
root = ET.parse(Path(__file__).with_name('complete_study.xml')).getroot()
for net in root.findall('./nets/net'):
    for node in net.findall('node'):
        key = (node.attrib['ref'], node.attrib['pin'])
        assert key in actual and net.attrib['name'] in actual[key], (key, net.attrib['name'])
print('All schematic pins have matching PCB pad nets.')
raise SystemExit(1 if outside else 0)
