"""Run in the KiCad Flatpak to rebuild the project footprint library."""
from pathlib import Path
import pcbnew

root = Path(__file__).resolve().parents[1]
board = pcbnew.LoadBoard(str(root / 'review' / 'carrier_v4.kicad_pcb'))
folder = root / 'review' / 'Supercar.pretty'
folder.mkdir(exist_ok=True)
writer = pcbnew.PCB_IO_KICAD_SEXPR()
seen = set()
for fp in board.GetFootprints():
    name = str(fp.GetFPID().GetLibItemName())
    if name in seen:
        continue
    seen.add(name)
    fp.SetPosition(pcbnew.VECTOR2I(0, 0))
    fp.SetReference('REF**')
    writer.FootprintSave(str(folder), fp)
print('Saved', len(seen), 'footprints')
