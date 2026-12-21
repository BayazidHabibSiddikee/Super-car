"""Create an explicitly unrouted placement draft from the combined schematic.

Run using KiCad's Python. This is not a fabrication layout.
"""
from pathlib import Path
import xml.etree.ElementTree as ET
import pcbnew as pcb

root = Path(__file__).resolve().parents[1]
review = root/'review'
netlist = ET.parse(review/'complete_study.xml').getroot()
board = pcb.LoadBoard(str(review/'carrier_v4.kicad_pcb'))
placements = {
    'U21': (15.8, 34.5), 'C21': (11.5, 30.5), 'C22': (20.3, 30.3),
    'C23': (20.3, 34), 'C24': (11.5, 33), 'R21': (8.5, 36.5), 'R22': (23, 36.5),
    'U41': (16, 5), 'C41': (12, 4.2), 'C45': (14, 3.6), 'C43': (19, 4),
    'C42': (10.2, 10), 'C44': (13, 10), 'L41': (20, 9.5),
    'R41': (18, 13.4), 'R42': (18, 15), 'R43': (12, 14), 'R44': (12, 15.5), 'R45': (21, 14),
    'J21': (5.5, 40.5), 'J22': (16, 40.5), 'J23': (26, 40.5),
    'J24': (6, 5), 'J25': (16, 5), 'J41': (26, 5), 'J42': (7, 19), 'J43': (25, 19),
}
assert len(placements) == 27
# Keep new components on a non-overlapping staging grid outside the 32 x 46
# mm outline until the footprint, stack-up and placement constraints are ready.
placements = {ref: (48 + 12*(i % 5), 6 + 12*(i // 5))
              for i, ref in enumerate(placements)}
connections = {}
for node in netlist.findall('./nets/net'):
    name = node.attrib['name']
    info = board.FindNet(name)
    if not info:
        info = pcb.NETINFO_ITEM(board, name)
        board.Add(info)
    for pin in node.findall('node'):
        connections[(pin.attrib['ref'], pin.attrib['pin'])] = info

plugin = pcb.PCB_IO_KICAD_SEXPR()
existing = {f.GetReference():f for f in board.GetFootprints()}
for comp in netlist.findall('./components/comp'):
    ref = comp.attrib['ref']
    if ref in existing:
        fp = existing[ref]
    else:
        lib, name = comp.findtext('footprint').split(':',1)
        folder = review/'Supercar.pretty' if lib == 'Supercar' else Path('/app/extensions/Library/footprints')/(lib+'.pretty')
        fp = plugin.FootprintLoad(str(folder), name)
        if not fp:
            raise RuntimeError('Footprint unavailable: '+str(folder)+'/'+name)
        fp.SetFPID(pcb.LIB_ID(lib, name))
        fp.SetReference(ref)
        fp.SetValue(comp.findtext('value'))
        fp.SetPath(pcb.KIID_PATH('/'+comp.findtext('tstamps')))
        x, y = placements[ref]
        fp.SetPosition(pcb.VECTOR2I(pcb.FromMM(x), pcb.FromMM(y)))
        board.Add(fp)
        # Motor and regulator SMT parts are tentatively placed on the reverse.
        if ref[0] in 'UCRL':
            fp.Flip(fp.GetPosition(), False)
    for pad in fp.Pads():
        key = (ref, str(pad.GetNumber()))
        if key in connections:
            pad.SetNet(connections[key])

# A clear warning is part of the board drawing while it remains unrouted.
warning = pcb.PCB_TEXT(board)
warning.SetText('DRAFT - DO NOT FABRICATE')
warning.SetPosition(pcb.VECTOR2I(pcb.FromMM(16),pcb.FromMM(28)))
warning.SetLayer(pcb.F_SilkS)
warning.SetTextSize(pcb.VECTOR2I(pcb.FromMM(0.8),pcb.FromMM(0.8)))
board.Add(warning)
pcb.SaveBoard(str(review/'complete_study.kicad_pcb'), board)
print('Created', len(list(board.GetFootprints())), 'footprints with no new routing')
