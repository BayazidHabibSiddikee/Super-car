"""Export an autorouter DSN with explicit current-carrying net widths.

Run with KiCad's Python after complete_layout.py. The temporary DSN is not a
fabrication deliverable; import the router's SES and run KiCad DRC afterwards.
"""
from pathlib import Path
import pcbnew as pcb

root = Path(__file__).resolve().parents[1]
review = root/'review'
board = pcb.LoadBoard(str(review/'complete_study.kicad_pcb'))
dsn_path = review/'complete_study.dsn'
assert pcb.ExportSpecctraDSN(board, str(dsn_path))
text = dsn_path.read_text()

start = text.index('(class kicad_default')

def expression_end(source, offset):
    depth = 0
    quoted = escaped = False
    for i in range(offset, len(source)):
        ch = source[i]
        if quoted:
            if escaped:
                escaped = False
            elif ch == '\\':
                escaped = True
            elif ch == '"':
                quoted = False
        elif ch == '"':
            quoted = True
        elif ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
            if depth == 0:
                return i+1
    raise ValueError('Unbalanced DSN expression')

end = expression_end(text, start)

nets = sorted({pad.GetNetname() for fp in board.GetFootprints() for pad in fp.Pads()
               if pad.GetNetname()})
power = {'+5V','VM'}
motor = {'MOTOR_A1','MOTOR_A2','MOTOR_B1','MOTOR_B2'}
sense = {'SENSE_A','SENSE_B'}
assert power|motor|sense <= set(nets)

def wrap(names):
    lines, line = [], '      '
    for name in names:
        token = '"'+name+'"' if ' ' in name else name
        if len(line)+len(token)+1 > 76:
            lines.append(line.rstrip())
            line = '      '
        line += token+' '
    if line.strip():
        lines.append(line.rstrip())
    return '\n'.join(lines)

classes = f'''(class kicad_default
{wrap([n for n in nets if n not in power|motor|sense])}
      (circuit (use_via "Via[0-1]_600:300_um"))
      (rule (width 200) (clearance 200))
    )
    (class SupplyPower
{wrap(sorted(power))}
      (circuit (use_via "Via[0-1]_600:300_um"))
      (rule (width 400) (clearance 200))
    )
    (class MotorOutput
{wrap(sorted(motor))}
      (circuit (use_via "Via[0-1]_600:300_um"))
      (rule (width 300) (clearance 200))
    )
    (class SenseCurrent
{wrap(sorted(sense))}
      (circuit (use_via "Via[0-1]_600:300_um"))
      (rule (width 300) (clearance 200))
    )'''
text = text[:start]+classes+text[end:]
dsn_path.write_text(text)
print('Prepared DSN: VM/+5V 0.4 mm; motor outputs and sense nets 0.3 mm.')
