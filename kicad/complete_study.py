"""Combine the three circuit studies onto one sheet for integration review."""
import re
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL

root = Path(__file__).resolve().parents[1]
out = root/'review'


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


sources = [source(out/'carrier_v4.kicad_sch'), source(out/'motor_stage.kicad_sch'), source(out/'power_stage.kicad_sch')]
sheet = next(n for n in sources[0] if field(n)=='uuid').split()[1].rstrip(')')
libraries, objects = [], []
for index, nodes in enumerate(sources):
    lib, = [n for n in nodes if field(n)=='lib_symbols']
    libraries.extend(contents(lib))
    for node in nodes:
        kind = field(node)
        if kind not in ('symbol','global_label','no_connect','text','wire','junction'):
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
(out/'complete_study.kicad_pro').write_text('{}\n')
print('Generated combined controller, motor and regulator study')
