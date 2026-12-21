"""Check integration nets in KiCad's exported draft netlist."""
from pathlib import Path
import xml.etree.ElementTree as ET

root = ET.parse(Path(__file__).with_name('complete_study.xml')).getroot()
nets = {n.attrib['name']: {(p.attrib['ref'], p.attrib['pin']) for p in n.findall('node')}
        for n in root.findall('./nets/net')}
expected = {
    '+5V': {('J1','1'), ('U41','8'), ('L41','2')},
    'GND': {('J1','2'), ('J2','4'), ('J2','8'), ('U21','13'), ('U21','17'), ('U41','4')},
    'LOGIC_3V3': {('J2','1'), ('U21','1')},
    'FWD': {('R4','2'), ('U21','16'), ('U21','9')},
    'REV': {('R3','2'), ('U21','15'), ('U21','10')},
    'VM': {('J41','1'), ('U21','12'), ('U41','2')},
    'MOTOR_A1': {('U21','2'), ('J21','1')},
    'MOTOR_A2': {('U21','4'), ('J21','2')},
    'MOTOR_B1': {('U21','7'), ('J22','1')},
    'MOTOR_B2': {('U21','5'), ('J22','2')},
}
# FB is connected to the output through R41, not directly to +5 V.
expected['+5V'].remove(('U41','8'))
expected['FB'] = {('U41','8'), ('R41','2'), ('R42','1')}
for name, required in expected.items():
    assert required <= nets.get(name, set()), (name, required - nets.get(name, set()))
refs = [c.attrib['ref'] for c in root.findall('./components/comp')]
assert len(refs) == len(set(refs)) == 49
assert nets['LOGIC_3V3'].isdisjoint(nets['+5V'])
print('Combined study has 49 distinct references and expected power, logic and motor nets.')
