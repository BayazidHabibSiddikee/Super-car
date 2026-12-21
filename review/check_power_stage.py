"""Compare the exported power-stage netlist with the provisional design."""
from pathlib import Path
import xml.etree.ElementTree as ET

root = ET.parse(Path(__file__).with_name('power_stage.xml')).getroot()
actual = {net.attrib['name']: {(n.attrib['ref'], n.attrib['pin']) for n in net.findall('node')}
          for net in root.findall('./nets/net')}
expected = {
    'BOOT': {('C3','1'),('U1','5')},
    'EN': {('R3','2'),('R4','1'),('U1','6')},
    'FB': {('R1','2'),('R2','1'),('U1','8')},
    'GND': {('C1','2'),('C2','2'),('C4','2'),('C5','2'),('J1','2'),('J2','2'),('J3','2'),('R2','2'),('R4','2'),('U1','4'),('U1','7')},
    'PG_5V': {('J3','1'),('R5','2'),('U1','1')},
    'SW': {('C3','2'),('L1','1'),('U1','3')},
    'VIN_PROTECTED': {('C1','1'),('C5','1'),('J1','1'),('R3','1'),('U1','2')},
    'VOUT_5V': {('C2','1'),('C4','1'),('J2','1'),('L1','2'),('R1','1'),('R5','1')},
}
assert actual == expected, (actual, expected)
nominal = 0.6 * (1 + 73.2 / 10)
assert abs(nominal - 4.992) < 1e-9
print(f'Power-stage netlist matches the 8-pin assignment. Nominal feedback output {nominal:.3f} V.')
