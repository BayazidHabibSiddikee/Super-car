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
    board = doc.getObject('Carrier_PCB_46x32').Shape
    bbox = board.BoundBox
    assert board.isValid() and len(board.Solids) == 1
    assert abs(bbox.XMin + 16) < 0.01 and abs(bbox.YMin - 68) < 0.01
    assert abs(bbox.XLength - 32) < 0.01 and abs(bbox.YLength - 46) < 0.01
    for row in pads:
        x, y = float(row['x_mm']) - 16, 114 - float(row['y_mm'])
        probe = Part.makeCylinder(0.35, 4, Vector(x, y, bbox.ZMin - 1))
        assert board.common(probe).Volume < 0.00001, row
    for x in (-13.5, 13.5):
        for y in (70.5, 111.5):
            probe = Part.makeCylinder(0.9, 4, Vector(x, y, bbox.ZMin - 1))
            assert board.common(probe).Volume < 0.00001, (x, y)
    print(variant, 'board dimensions', bbox.XLength, bbox.YLength, bbox.ZLength,
          'connector holes checked', len(pads), 'mounting holes checked', 4)
    App.closeDocument(doc.Name)
