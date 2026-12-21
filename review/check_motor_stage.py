"""Check the KiCad-exported motor-stage netlist against its intended pin map."""
from pathlib import Path
import xml.etree.ElementTree as ET

root = ET.parse(Path(__file__).with_name('motor_stage.xml')).getroot()
actual = {net.attrib['name']: {(node.attrib['ref'], node.attrib['pin'])
          for node in net.findall('node')} for net in root.findall('./nets/net')}
expected = {
    'FAULT': {('J5','2'),('U1','8')},
    'FWD': {('J4','1'),('U1','16'),('U1','9')},
    'REV': {('J4','2'),('U1','15'),('U1','10')},
    'GND': {('C1','2'),('C2','2'),('C4','2'),('J3','2'),('R1','2'),('R2','2'),('U1','13'),('U1','17')},
    'LOGIC_3V3': {('J5','1'),('U1','1')},
    'MOTOR_A1': {('J1','1'),('U1','2')},
    'MOTOR_A2': {('J1','2'),('U1','4')},
    'MOTOR_B1': {('J2','1'),('U1','7')},
    'MOTOR_B2': {('J2','2'),('U1','5')},
    'SENSE_A': {('R1','1'),('U1','3')},
    'SENSE_B': {('R2','1'),('U1','6')},
    'VCP': {('C3','1'),('U1','11')},
    'VINT': {('C2','1'),('U1','14')},
    'VM': {('C1','1'),('C3','2'),('C4','1'),('J3','1'),('U1','12')},
}
assert actual == expected, (actual, expected)
print('Motor-stage netlist matches the 17-pin assignment and external components.')
