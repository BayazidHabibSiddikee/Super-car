"""Generate a review-only DRV8833PWP motor stage; no PCB layout yet."""
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

root = Path(__file__).resolve().parents[1]
out = root / 'review'
def uid(s):
    return str(uuid5(NAMESPACE_URL, 'supercar-motor-stage/' + s))
sheet = uid('sheet')
lib, objects = [], []
font = '(effects (font (size 1.0 1.0)))'

def symbol(name, pins, width, height):
    pin_text = []
    for num, label, x, y, angle in pins:
        pin_text.append(f'(pin passive line (at {x} {-y} {angle}) (length 2.54) '
                        f'(name "{label}" {font}) (number "{num}" {font}))')
    lib.append(f'''(symbol "Powertrain:{name}" (pin_names (offset 0.5)) (in_bom yes) (on_board yes)
    (property "Reference" "U" (at 0 0 0) {font})
    (property "Value" "{name}" (at 0 -2.54 0) {font})
    (symbol "{name}_0_1" (rectangle (start {-width} {height}) (end {width} {-height})
        (stroke (width 0.254) (type default)) (fill (type background))))
    (symbol "{name}_1_1" {''.join(pin_text)}))''')


def part(ref, name, value, x, y, pins, footprint=''):
    pin_ids = ' '.join(f'(pin "{n}" (uuid {uid(ref+str(n))}))' for n, *_ in pins)
    objects.append(f'''(symbol (lib_id "Powertrain:{name}") (at {x} {y} 0) (unit 1)
    (in_bom yes) (on_board yes) (uuid {uid(ref)})
    (property "Reference" "{ref}" (at {x} {y-5.08} 0) {font})
    (property "Value" "{value}" (at {x} {y-2.54} 0) {font})
    (property "Footprint" "{footprint}" (at {x} {y} 0) (effects (font (size 1 1)) (hide yes)))
    {pin_ids} (instances (project "motor_stage" (path "/{sheet}" (reference "{ref}") (unit 1)))))''')


def label(net, x, y, angle):
    justify = 'right' if angle == 180 else 'left'
    objects.append(f'(global_label "{net}" (shape bidirectional) (at {x} {y} {angle}) '
                   f'(effects (font (size 1 1)) (justify {justify})) (uuid {uid(net+str(x)+str(y))}))')


def text_note(note, x, y):
    objects.append(f'(text "{note}" (at {x} {y} 0) '
                   f'(effects (font (size 1.3 1.3)) (justify left)) (uuid {uid(note)}))')

# TI DRV8833PWP, 16-pin HTSSOP plus exposed ground pad 17.
left = [(1,'nSLEEP','LOGIC_3V3'),(2,'AOUT1','MOTOR_A1'),(3,'AISEN','SENSE_A'),
        (4,'AOUT2','MOTOR_A2'),(5,'BOUT2','MOTOR_B2'),(6,'BISEN','SENSE_B'),
        (7,'BOUT1','MOTOR_B1'),(8,'nFAULT','FAULT')]
right = [(16,'AIN1','FWD'),(15,'AIN2','REV'),(14,'VINT','VINT'),(13,'GND','GND'),
         (12,'VM','VM'),(11,'VCP','VCP'),(10,'BIN2','REV'),(9,'BIN1','FWD')]
pins=[]
for i,(n,name,net) in enumerate(left): pins.append((n,name,-15.24,i*5.08,0))
for i,(n,name,net) in enumerate(right): pins.append((n,name,15.24,i*5.08,180))
pins.append((17,'EP',0,45.72,90))
symbol('DRV8833PWP',pins,12.7,43.18)
part('U1','DRV8833PWP','DRV8833PWP',76.2,50.8,pins,
     'Package_SO:TSSOP-16-1EP_4.4x5mm_P0.65mm')
for i,(_,_,net) in enumerate(left): label(net,60.96,round(50.8+i*5.08,2),180)
for i,(_,_,net) in enumerate(right): label(net,91.44,round(50.8+i*5.08,2),0)
label('GND',76.2,96.52,0)

# Discrete component and wire interfaces. Footprints and part numbers are TBD.
two=[(1,'1',-5.08,0,0),(2,'2',5.08,0,180)]
symbol('TwoPin',two,2.54,1.27)
components=[('C1','10uF 25V VM bypass','VM','GND'),
            ('C4','10uF 25V VM bypass','VM','GND'),
            ('C2','2.2uF VINT bypass','VINT','GND'),
            ('C3','10nF VCP bypass','VCP','VM'),
            ('R1','0.2R sense A','SENSE_A','GND'),
            ('R2','0.2R sense B','SENSE_B','GND'),
            ('R3','10k nFAULT pull-up','LOGIC_3V3','FAULT'),
            ('J1','Motor A','MOTOR_A1','MOTOR_A2'),
            ('J2','Motor B optional','MOTOR_B1','MOTOR_B2'),
            ('J3','Motor supply','VM','GND'),
            ('J4','Control','FWD','REV'),
            ('J5','Logic and fault','LOGIC_3V3','FAULT')]
for i,(ref,value,a,b) in enumerate(components):
    x=round(139.7+(i//5)*60.96,2)
    y=round(50.8+(i%5)*15.24,2)
    if ref in ('C1','C2','C4'):
        footprint = 'Capacitor_SMD:C_0805_2012Metric'
    elif ref == 'C3':
        footprint = 'Capacitor_SMD:C_0603_1608Metric'
    elif ref == 'R3':
        footprint = 'Resistor_SMD:R_0603_1608Metric'
    elif ref.startswith('R'):
        footprint = 'Resistor_SMD:R_2512_6332Metric'
    else:
        footprint = 'Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical'
    part(ref,'TwoPin',value,x,y,two,footprint)
    label(a,round(x-5.08,2),y,180)
    label(b,round(x+5.08,2),y,0)
text_note('REVIEW ONLY - no completed PCB or validated part selection',15,15)
text_note('VM must match motor rating and remain within driver limits',15,23)
text_note('One motor: leave J2 unpopulated. Two: fit J1 and J2.',15,145)
text_note('FWD and REV drive both bridges together; no independent control.',15,152)
text_note('0.2 ohm sense nominal trip 1A - verify dissipation and limits.',15,159)
text_note('Sleep tied to controller 3V3; validate reset and power sequencing.',15,166)
(out/'motor_stage.kicad_sch').write_text(f'''(kicad_sch (version 20231120) (generator "eeschema")
(uuid {sheet}) (paper "A4") (lib_symbols {''.join(lib)})
{''.join(objects)} (sheet_instances (path "/" (page "1"))))\n''')
(out/'Powertrain.kicad_sym').write_text('(kicad_symbol_lib (version 20231120) (generator "eeschema")\n'+
   '\n'.join(s.replace('(symbol "Powertrain:', '(symbol "', 1) for s in lib)+'\n)\n')
(out/'motor_stage.kicad_pro').write_text('{}\n')
