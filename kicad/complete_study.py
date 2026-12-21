"""Combine the three circuit studies onto one sheet for integration review."""
import re
import json
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL

root = Path(__file__).resolve().parents[1]
out = root/'review'
sources = root/'kicad'/'integration_sources'


def children(text):
    """Return complete top-level S-expressions while respecting strings."""
    level = 0
    start = None
    quoted = escaped = False
    for i, ch in enumerate(text):
        if quoted:
            if escaped:
                escaped = False
            elif ch == '\\':
                escaped = True
            elif ch == '"':
                quoted = False
            continue
        if ch == '"':
            quoted = True
        elif ch == '(':
            if level == 0:
                start = i
            level += 1
        elif ch == ')':
            level -= 1
            if level == 0:
                yield text[start:i+1]
    if level or quoted:
        raise ValueError('Unbalanced KiCad expression')


def contents(node):
    return list(children(node[node.index(' ')+1:-1]))


def field(node):
    return node[1:].split(None, 1)[0].rstrip(')')


def source(path):
    node, = children(path.read_text())
    return contents(node)


def shift(node, offset):
    def translate(match):
        x, y, angle = match.groups()
        return f'(at {x} {float(y)+offset:g}{angle or ""})'
    return re.sub(r'\(at\s+(-?[0-9.]+)\s+(-?[0-9.]+)(\s+-?[0-9.]+)?\)', translate, node)


def renamed(node, offset, sheet):
    def rename_ref(ref):
        m = re.fullmatch(r'([A-Z]+)(\d+)', ref)
        if not m:
            raise ValueError(ref)
        return m.group(1)+str(int(m.group(2))+offset)
    if field(node) == 'symbol':
        node = re.sub(r'(\(property "Reference" ")([A-Z]+\d+)(")',
                      lambda m: m.group(1)+rename_ref(m.group(2))+m.group(3), node, count=1)
        node = re.sub(r'(\(reference ")([A-Z]+\d+)(")',
                      lambda m: m.group(1)+rename_ref(m.group(2))+m.group(3), node)
    node = re.sub(r'\(project "(?:motor_stage|power_stage|carrier_v4)"', '(project "complete_study"', node)
    node = re.sub(r'(\(path "/)[0-9a-f-]+("\s+\(reference )', r'\g<1>'+sheet+r'\2', node)
    return node


def reference(node):
    match = re.search(r'\(property "Reference" "([A-Z]+\d+)"', node)
    return match.group(1) if match else None


sources = [source(sources/'carrier_v4.kicad_sch'), source(sources/'motor_stage.kicad_sch'), source(sources/'power_stage.kicad_sch')]
sheet = next(n for n in sources[0] if field(n)=='uuid').split()[1].rstrip(')')
libraries, objects = [], []
for index, nodes in enumerate(sources):
    lib, = [n for n in nodes if field(n)=='lib_symbols']
    libraries.extend(contents(lib))
    for node in nodes:
        kind = field(node)
        if kind not in ('symbol','global_label','no_connect','text','wire','junction'):
            continue
        # The integration board connects these signals directly between the
        # carrier and power stages. Keep the useful motor/battery connectors;
        # remove redundant board-to-board and duplicate supply connectors.
        if kind == 'symbol' and index == 1 and reference(node) in {'J3','J4','J5'}:
            continue
        if kind == 'symbol' and index == 2 and reference(node) in {'J2','J3'}:
            continue
        # Drop dangling labels that belonged only to removed connector symbols.
        if kind == 'global_label' and index == 1 and any(
                f'(at {x} {y} ' in node for x,y in (
                    ('195.58','111.76'),('205.74','111.76'),
                    ('256.54','50.8'),('266.7','50.8'),
                    ('256.54','66.04'),('266.7','66.04'))):
            continue
        if kind == 'global_label' and index == 2 and any(
                f'(at {x} {y} ' in node for x,y in (
                    ('256.54','60.96'),('266.7','60.96'))):
            continue
        if index == 0 and kind == 'no_connect' and '(at 99.06 30.48)' in node:
            pinid = str(uuid5(NAMESPACE_URL, 'supercar-complete-3v3'))
            node = f'(global_label "LOGIC_3V3" (shape bidirectional) (at 99.06 30.48 0) (effects (font (size 1.27 1.27)) (justify left)) (uuid {pinid}))'
        node = renamed(node, (0,20,40)[index], sheet)
        if index == 2:
            node = node.replace('"VIN_PROTECTED"','"VM"').replace('"VOUT_5V"','"+5V"')
        objects.append(shift(node,index*203.2))

(out/'complete_study.kicad_sch').write_text(
    f'(kicad_sch (version 20231120) (generator "eeschema") (uuid {sheet}) (paper "A0")\n'
    f'(lib_symbols {" ".join(libraries)})\n{" ".join(objects)}\n'
    '(sheet_instances (path "/" (page "1"))))\n')
pro_path = out/'complete_study.kicad_pro'
try:
    project = json.loads(pro_path.read_text())
except (OSError, json.JSONDecodeError):
    project = {}
net_settings = project.setdefault('net_settings', {})
base = {
    'bus_width': 12, 'clearance': 0.2, 'diff_pair_gap': 0.25,
    'diff_pair_via_gap': 0.25, 'diff_pair_width': 0.2, 'line_style': 0,
    'microvia_diameter': 0.3, 'microvia_drill': 0.1,
    'pcb_color': 'rgba(0, 0, 0, 0.000)',
    'schematic_color': 'rgba(0, 0, 0, 0.000)', 'tuning_profile': '',
    'via_diameter': 0.6, 'via_drill': 0.3, 'wire_width': 6,
}
classes = []
for name,width in (('Default',0.2),('SupplyPower',0.5),
                   ('MotorOutput',0.4),('SenseCurrent',0.4)):
    classes.append({**base,'name':name,'track_width':width,
                    'priority':2147483647 if name=='Default' else len(classes)})
net_settings['classes'] = classes
net_settings['meta'] = {'version':5}
net_settings.setdefault('net_colors', {})
net_settings['netclass_assignments'] = {}
net_settings['netclass_patterns'] = [
    {'netclass':'SupplyPower','pattern':name} for name in ('VM','+5V')
] + [
    {'netclass':'MotorOutput','pattern':name}
    for name in ('MOTOR_A1','MOTOR_A2','MOTOR_B1','MOTOR_B2')
] + [
    {'netclass':'SenseCurrent','pattern':name} for name in ('SENSE_A','SENSE_B')
]
pro_path.write_text(json.dumps(project,indent=2)+'\n')
print('Generated combined controller, motor and regulator study')
