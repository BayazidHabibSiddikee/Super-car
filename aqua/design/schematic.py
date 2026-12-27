"""Generate a labelled functional schematic, using KiCad S-expression format."""
from uuid import uuid4
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)
root=uuid4()
defs={}
body=[]
def prop(name,val,x,y,hide=''):
    return f'(property "{name}" "{val}" (at {x} {y} 0)(effects(font(size 1.27 1.27)){hide}))'
def symbol(ref,val,lib,x,y,names,nets):
    kind=ref[0]+str(len(names))
    pins=''
    fields=''
    for i,(name,n) in enumerate(zip(names,nets),1):
        dy=2.54*(i-1)
        typ='passive'
        if name in ('IN1','IN2'):typ='input'
        if name in ('OUT1','OUT2'):typ='output'
        pins+=f'(pin {typ} line (at -10.16 {-dy} 0)(length 2.54)(name "{name}" (effects(font(size 1 1))))(number "{i}" (effects(font(size 1 1)))))'
        fields+=f'(pin "{i}" (uuid "{uuid4()}"))'
        body.append(f'(label "{n}" (at {x-10.16} {y+dy} 180)(effects(font(size 1.1 1.1))(justify right bottom))(uuid "{uuid4()}"))')
    defs[kind]=f'(symbol "Aqua:{kind}" (pin_names(offset 0.6))(in_bom yes)(on_board yes)'+prop('Reference',ref[0],0,5)+prop('Value',kind,0,2.54)+f'(symbol "{kind}_0_1"(rectangle(start -7.62 1.27)(end 7.62 {-max(len(names)-1,0)*2.54-1.27})(stroke(width 0.254)(type default))(fill(type background))))(symbol "{kind}_1_1"{pins}))'
    body.append(f'(symbol(lib_id "Aqua:{kind}")(at {x} {y} 0)(unit 1)(in_bom {"yes" if names else "no"})(on_board yes)(uuid "{uuid4()}")'+prop('Reference',ref,x,y-5.08)+prop('Value',val,x,y-2.54)+prop('Footprint',lib,x,y,'(hide yes)')+fields+f'(instances(project "Aqua"(path "/{root}"(reference "{ref}")(unit 1)))))')
def header(ref,x,y,pins):
    symbol(ref,ref,'Connector_PinHeader_2.54mm:PinHeader_1x0%d_P2.54mm_Vertical'%len(pins),x,y,['P'+str(i+1) for i in range(len(pins))],pins)
for i in range(1,5):
    s=str(i)
    y=25.4+38.1*(i-1)
    a,c,l,o,q=[n+s for n in ['IN1_','IN2_','LIM','OUT1_','OUT2_']]
    header('J'+s,38.1,y,['GND',c,a])
    symbol('U'+s,'DRV8871DDA','Package_SO:Texas_HTSOP-8-1EP_3.9x4.9mm_P1.27mm_EP2.95x4.9mm_Mask2.4x3.1mm_ThermalVias',81.28,y,'GND IN2 IN1 ILIM VM OUT1 PGND OUT2 EP'.split(),['GND',c,a,l,'VM',o,'GND',q,'GND'])
    symbol('R'+s,'64.9k','Resistor_SMD:R_0805_2012Metric',121.92,y,['1','2'],['GND',l])
    symbol('C'+s,'100n 25V','Capacitor_SMD:C_0805_2012Metric',157.48,y,['1','2'],['GND','VM'])
    symbol('C'+str(i+4),'47u 16V','Capacitor_SMD:C_1210_3225Metric',193.04,y,['1','2'],['GND','VM'])
    header('M'+s,231.14,y,[q,o])
    symbol('H'+s,'M3','MountingHole:MountingHole_3.2mm_M3',266.7,y,[],[])
header('J5',38.1,172.72,['VM','GND'])
open('Aqua.kicad_sch','w').write(f'(kicad_sch(version 20231120)(generator "aqua")(uuid "{root}")(paper "A4")(lib_symbols '+''.join(defs.values())+')'+ '\n'.join(body)+'(sheet_instances(path "/"(page "1"))))')

open('Aqua.kicad_sym','w').write('(kicad_symbol_lib(version 20231120)(generator "aqua")'+''.join(defs.values()).replace('"Aqua:', '"')+')')
open('sym-lib-table','w').write('(sym_lib_table\n (version 7)\n (lib (name "Aqua")(type "KiCad")(uri "${KIPRJMOD}/Aqua.kicad_sym")(options "")(descr "")))')
