"""Self-contained KiCad schematic for the v4 controller."""
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL

def uid(key):
    return str(uuid5(NAMESPACE_URL,'supercar-v4/'+key))

sheet=uid('sheet')
lib=[]
items=[]
font='(effects (font (size 1.27 1.27)))'
pen='(stroke (width 0.254) (type default))'
fill='(fill (type none))'


def prop(name,value,x,y,hidden=False):
    hide='(hide yes)' if hidden else ''
    return f'(property "{name}" "{value}" (at {x} {y} 0) (effects (font (size 1.27 1.27)) {hide}))'


def symbol(kind,pins,graphics):
    ports=[]
    for number,(x,y,a) in pins.items():
        ports.append(f'''(pin passive line (at {x} {-y} {a}) (length 2.54)
        (name "~" {font}) (number "{number}" {font}))''')
    lib.append(f'''(symbol "Supercar:{kind}" (pin_names (offset 0.5) hide)
    (in_bom yes) (on_board yes)
    {prop('Reference',kind[0],0,5)} {prop('Value',kind,0,-5)}
    (symbol "{kind}_0_1" {graphics})
    (symbol "{kind}_1_1" {" ".join(ports)}))''')


def rect(x1,y1,x2,y2):
    return f'(rectangle (start {x1} {y1})(end {x2} {y2}) {pen} {fill})'


def part(ref,kind,value,x,y,pins):
    port_ids=' '.join(f'(pin "{n}" (uuid {uid(ref+"-"+str(n))}))' for n in pins)
    items.append(f'''(symbol (lib_id "Supercar:{kind}") (at {x} {y} 0) (unit 1)
    (in_bom yes) (on_board yes) (uuid {uid(ref)})
    {prop('Reference',ref,x,y-5.08)}
    {prop('Value',value,x,y-2.54)}
    {prop('Footprint','Supercar:'+value,x,y,True)}
    {port_ids}
    (instances (project "carrier_v4" (path "/{sheet}" (reference "{ref}") (unit 1)))))''')


def label(name,x,y,rot=0):
    key=uid(f'{name}:{x}:{y}')
    if not name:
        items.append(f'(no_connect (at {x} {y}) (uuid {key}))')
        return
    side='left' if rot==0 else 'right'
    items.append(f'''(global_label "{name}" (shape bidirectional) (at {x} {y} {rot})
    (effects (font (size 1.27 1.27))(justify {side})) (uuid {key}))''')


def caption(txt,x,y):
    items.append(f'(text "{txt}" (at {x} {y} 0) (effects (font (size 1.65 1.65))(justify left)) (uuid {uid(txt)}))')


both={1:(-5.08,0,0),2:(5.08,0,180)}
symbol('R',both,rect(-2.54,1.016,2.54,-1.016))
symbol('C',both,rect(-2.54,1.524,-2.032,-1.524)+rect(2.032,1.524,2.54,-1.524))
symbol('H',{},f'(circle (center 0 0)(radius 1.27) {pen} {fill})')
caption('V4     ESP32-CAM controller     /     Review only     /     Regulated 5 V input',20.32,15.24)
rows=[['+5V','GND','IO12','IO13','IO15','IO14','IO2','IO4'],
      ['','','BOOT','GND','','RX0','TX0','GND'],
      ['+5V','GND','DF_RX','SERVO','REV','FWD','TAIL','HEAD'],
      [None,None,'BOOT','GND',None,'RX0','TX0','GND']]
for j,row in enumerate(rows):
    x=round(30.48+63.5*j,2)
    pins={i+1:(5.08,round(i*5.08,2),180) for i,s in enumerate(row) if s is not None}
    kind='J'+str(j+1)
    symbol(kind,pins,rect(-2.54,2,2.54,-37.56))
    part(kind,kind,'Socket_1x08' if j<2 else ('WirePads_8' if j == 2 else 'WirePads_5'),x,30.48,pins)
    for n,(_,dy,_) in pins.items():
        label(row[n-1],round(x+5.08,2),round(30.48+dy,2))
caption('Series resistors',20.32,78.74)
caption('Output pulldowns',101.6,78.74)
caption('Local bypass',182.88,78.74)
for i in range(6):
    y=round(88.9+i*12.7,2)
    for x,n,v,a,b in [(50.8,i+1,['1k','330','100','100','100','100'][i],rows[0][2+i],rows[2][2+i]),
                      (127,i+7,'4k7',rows[2][2+i],'GND')]:
        part('R'+str(n),'R',v+'_0805',x,y,both)
        label(a,round(x-5.08,2),y,180)
        label(b,round(x+5.08,2),y)
for i,y in enumerate([88.9,101.6]):
    part('C'+str(i+1),'C',['100n','10u'][i]+'_0805',203.2,y,both)
    label('+5V',198.12,y,180)
    label('GND',208.28,y)
for i in range(4):
    part('H'+str(i+1),'H','M2',round(187.96+i*15.24,2),127,{})
caption('J3 signals require external drivers. Keep IO12 low during reset.',20.32,170.18)
caption('Do not connect a battery or motor directly to this board.',20.32,177.8)
out=Path(__file__).resolve().parents[1]/'review'/'carrier_v4.kicad_sch'
out.write_text(f'''(kicad_sch (version 20231120) (generator "eeschema")
(uuid {sheet}) (paper "A4")
(lib_symbols {" ".join(lib)})
{" ".join(items)}
(sheet_instances (path "/" (page "1"))))
''')
library = '\n'.join(s.replace('(symbol "Supercar:', '(symbol "', 1) for s in lib)
(out.parent/'Supercar.kicad_sym').write_text(
    f'(kicad_symbol_lib (version 20231120) (generator "eeschema")\n{library}\n)\n')

# Keep generated text stable and free of whitespace-only lines.
for path in (out, out.parent / 'Supercar.kicad_sym'):
    path.write_text('\n'.join(line.rstrip() for line in path.read_text().splitlines()) + '\n')
