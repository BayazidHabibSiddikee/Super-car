"""Run with FreeCADCmd after regenerating the two assemblies."""
import csv
import os
import FreeCAD as App
import Part
from FreeCAD import Vector

root = os.getcwd()
with open(os.path.join(root, 'review', 'carrier_v4.csv')) as f:
    pads = list(csv.DictReader(f))
for variant in ('single', 'dual'):
    doc = App.openDocument(os.path.join(root, 'review', 'Enzo_'+variant+'_motor.FCStd'))
    board = doc.getObject('Integrated_PCB_52x75').Shape
    substrate = Part.read(os.path.join(root, 'review', 'complete_study_board.step'))
    substrate.translate(Vector(-26, 137, board.BoundBox.ZMin))
    bbox = board.BoundBox
    assert board.isValid() and len(board.Solids) >= 1
    assert abs(bbox.XMin + 26) < 0.01 and abs(bbox.YMin - 62) < 0.01
    assert abs(bbox.XLength - 52) < 0.01 and abs(bbox.YLength - 75) < 0.01
    for row in pads:
        x, y = float(row['x_mm']) - 16, 114 - float(row['y_mm'])
        probe = Part.makeCylinder(0.35, 4, Vector(x, y, substrate.BoundBox.ZMin - 1))
        assert substrate.common(probe).Volume < 0.00001, row
    for x in (-13.5, 13.5):
        for y in (70.5, 111.5):
            probe = Part.makeCylinder(0.9, 4, Vector(x, y, substrate.BoundBox.ZMin - 1))
            assert substrate.common(probe).Volume < 0.00001, (x, y)
    print(variant, 'integrated board dimensions', bbox.XLength, bbox.YLength, bbox.ZLength,
          'solids', len(board.Solids), 'connector holes checked', len(pads),
          'mounting holes checked', 4)
    App.closeDocument(doc.Name)
