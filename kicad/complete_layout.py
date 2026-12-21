"""Build a 52 x 75 mm integrated placement draft from the combined netlist.

Run with KiCad's Python. The layout is deliberately unrouted and not for
fabrication; placement is tied to the 52 x 75 mm FreeCAD electronics deck.
"""
from pathlib import Path
import xml.etree.ElementTree as ET
import pcbnew as pcb

root = Path(__file__).resolve().parents[1]
review = root/'review'
netlist = ET.parse(review/'complete_study.xml').getroot()
sources = root/'kicad'/'integration_sources'
board = pcb.LoadBoard(str(sources/'carrier_v4.kicad_pcb'))

# Preserve the carrier's routed circuitry and mounting pattern while extending
# its 32 x 46 mm outline into the CAD deck envelope. This coordinate transform
# maps board (0,0) to vehicle (-26,137), matching the FreeCAD board placement.
delta = pcb.VECTOR2I(pcb.FromMM(10), pcb.FromMM(23))
tracks = board.Tracks()
for i in range(tracks.size()):
    track = tracks[i]
    track.Move(delta)
    width = {'+5V':0.8}.get(track.GetNetname())
    if width and not isinstance(track, pcb.PCB_VIA):
        track.SetWidth(pcb.FromMM(width))
for footprint in board.GetFootprints():
    footprint.Move(delta)
for zone in board.Zones():
    zone.Move(delta)
drawings = list(board.GetDrawings())
edges_draw = [d for d in drawings if d.GetLayer() == pcb.Edge_Cuts]
for drawing in drawings:
    if drawing.GetLayer() != pcb.Edge_Cuts:
        if isinstance(drawing, pcb.PCB_TEXT) and drawing.GetText() == 'V4   REGULATED 5V ONLY':
            board.Remove(drawing)
        else:
            drawing.Move(delta)

edges = [(0,0,52,0), (52,0,52,75), (52,75,0,75), (0,75,0,0)]
assert len(edges_draw) == 4
for edge,(x1,y1,x2,y2) in zip(edges_draw,edges):
    edge.SetShape(pcb.SHAPE_T_SEGMENT)
    edge.SetStart(pcb.VECTOR2I(pcb.FromMM(x1),pcb.FromMM(y1)))
    edge.SetEnd(pcb.VECTOR2I(pcb.FromMM(x2),pcb.FromMM(y2)))
    edge.SetLayer(pcb.Edge_Cuts)
    edge.SetWidth(pcb.FromMM(0.05))

placements = {
    'J21': (5,60), 'J22': (46,60), 'J41': (26,6.5),
    'U21': (32,16), 'C21': (46,15), 'C22': (38,13.5),
    'C23': (38,16), 'C24': (42,21),
    'R23': (37,21),
    'U41': (8,17), 'C41': (3.5,16), 'C45': (3.5,20),
    'C42': (19,10), 'C44': (20,25.5), 'C43': (13,11),
    'L41': (14,17), 'R21': (23.5,14.5), 'R22': (23.5,19.5),
    'R41': (13.5,22.5), 'R42': (17,22.5),
    'R43': (6.5,23), 'R44': (9.5,23),
}
components = {item.attrib['ref']:item for item in netlist.findall('./components/comp')}
existing = {fp.GetReference():fp for fp in board.GetFootprints()}
assert set(placements) == set(components)-set(existing), (set(placements), set(components)-set(existing))

connections = {}
for net in netlist.findall('./nets/net'):
    name = net.attrib['name']
    info = board.FindNet(name)
    if not info:
        info = pcb.NETINFO_ITEM(board, name)
        board.Add(info)
    for pin in net.findall('node'):
        connections[(pin.attrib['ref'],pin.attrib['pin'])] = info

plugin = pcb.PCB_IO_KICAD_SEXPR()
for ref, comp in components.items():
    fp = existing.get(ref)
    if fp is None:
        lib, name = comp.findtext('footprint').split(':',1)
        folder = root/'kicad'/'libraries'/'Supercar.pretty' if lib == 'Supercar' else Path('/app/extensions/Library/footprints')/(lib+'.pretty')
        fp = plugin.FootprintLoad(str(folder), name)
        if not fp:
            raise RuntimeError(f'Footprint unavailable: {folder}/{name}')
        fp.SetFPID(pcb.LIB_ID(lib, name))
        fp.SetReference(ref)
        fp.SetValue(comp.findtext('value'))
        fp.SetPath(pcb.KIID_PATH('/'+comp.findtext('tstamps')))
        if ref in {'R21','R22','C22','C23','C44'}:
            fp.Reference().SetVisible(False)
        x,y = placements[ref]
        fp.SetPosition(pcb.VECTOR2I(pcb.FromMM(x),pcb.FromMM(y)))
        if ref in {'R21','R22'}:
            fp.SetOrientationDegrees(180)
        board.Add(fp)
    for pad in fp.Pads():
        info = connections.get((ref,str(pad.GetNumber())))
        if info:
            pad.SetNet(info)

# Full bottom-layer ground plane for low-impedance return and thermal spreading.
# The DRV8833PWP exposed pad and nearby ground vias bond into this plane.
gnd = board.FindNet('GND')
assert gnd
zone = pcb.ZONE(board)
zone.SetLayer(pcb.B_Cu)
zone.SetNet(gnd)
zone.SetAssignedPriority(0)
zone.SetLocalClearance(pcb.FromMM(0.2))
zone.SetThermalReliefGap(pcb.FromMM(0.25))
zone.SetThermalReliefSpokeWidth(pcb.FromMM(0.3))
zone.SetPadConnection(pcb.ZONE_CONNECTION_THERMAL)
outline = zone.Outline()
outline.NewOutline()
for x,y in ((0.4,0.4),(51.6,0.4),(51.6,74.6),(0.4,74.6)):
    outline.Append(pcb.FromMM(x),pcb.FromMM(y))
board.Add(zone)
pcb.ZONE_FILLER(board).Fill(board.Zones())

pcb.SaveBoard(str(review/'complete_study.kicad_pcb'), board)
print(f'Created {len(list(board.GetFootprints()))} footprints and filled B.Cu GND plane; no new routing')
