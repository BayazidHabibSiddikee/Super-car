"""Check nominal axle and retainer envelopes in the single-motor model."""
import os
import FreeCAD as App
import Part
from FreeCAD import Vector

path = os.path.join(os.getcwd(), 'review', 'Enzo_single_motor.FCStd')
doc = App.openDocument(path)
rod = doc.getObject('Rear_Left_Axle_Ref').Shape
wheel = doc.getObject('Hub_Rear_L').Shape
chassis = doc.getObject('Chassis').Shape
washer = doc.getObject('Rear_Left_Washer_Ref').Shape
clip = doc.getObject('Rear_Left_EClip_Envelope').Shape
for name, shape in [('rod', rod), ('wheel', wheel), ('chassis', chassis),
                    ('washer', washer), ('clip', clip)]:
    assert shape.isValid() and len(shape.Solids) == 1, name
for a, b in [(rod, wheel), (rod, chassis), (rod, washer), (rod, clip),
             (washer, wheel), (washer, clip)]:
    assert a.common(b).Volume < 1e-6
assert abs(rod.distToShape(wheel)[0] - 0.2) < 0.001
assert abs(rod.distToShape(chassis)[0] - 0.1) < 0.001
assert 0.05 < wheel.distToShape(washer)[0] < 0.15
assert 0.05 < washer.distToShape(clip)[0] < 0.15
# Cross-section at the groove has radius 0.75 mm and material outside it.
probe = Part.makeCylinder(0.74, 0.4, Vector(-45.03, 49, 17), Vector(-1, 0, 0))
assert abs(rod.common(probe).Volume - probe.Volume) < 1e-6
outer = Part.makeCylinder(0.95, 0.4, Vector(-45.03, 49, 17), Vector(-1, 0, 0))
assert rod.common(outer).Volume < outer.Volume - 0.2
print('Axle, wheel, washer and clip envelopes have the expected nominal clearances.')
App.closeDocument(doc.Name)
