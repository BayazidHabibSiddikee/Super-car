"""Generate a provisional 2S to 5 V TPS563211 schematic study."""
from pathlib import Path

prefix = Path(__file__).with_name('motor_stage.py').read_text().split('# TI DRV8833PWP')[0]
prefix = prefix.replace('supercar-motor-stage/', 'supercar-power-stage/')
prefix = prefix.replace('Powertrain:', 'PowerSupply:').replace('project "motor_stage"', 'project "power_stage"')
namespace = {'__file__': __file__}
exec(compile(prefix, __file__, 'exec'), namespace)
uid = namespace['uid']
sheet = namespace['sheet']
lib = namespace['lib']
objects = namespace['objects']
symbol, part = namespace['symbol'], namespace['part']
label, text_note = namespace['label'], namespace['text_note']
out = namespace['out']
left = [(1,'PG_SS','PG_5V'), (2,'VIN','VIN_PROTECTED'), (3,'SW','SW'), (4,'GND','GND')]
right = [(8,'FB','FB'), (7,'MODE','GND'), (6,'EN','EN'), (5,'BOOT','BOOT')]
pins = [(n,name,-15.24,i*5.08,0) for i,(n,name,_) in enumerate(left)]
pins += [(n,name,15.24,i*5.08,180) for i,(n,name,_) in enumerate(right)]
symbol('TPS563211',pins,12.7,22.86)
part('U1','TPS563211','TPS563211DRLR',76.2,50.8,pins,
     'Package_TO_SOT_SMD:SOT-583-8')
for i,(_,_,net) in enumerate(left): label(net,60.96,round(50.8+i*5.08,2),180)
for i,(_,_,net) in enumerate(right): label(net,91.44,round(50.8+i*5.08,2),0)

two = [(1,'1',-5.08,0,0), (2,'2',5.08,0,180)]
symbol('TwoPin',two,2.54,1.27)
components = [
 ('C1','Input 22uF 25V','VIN_PROTECTED','GND'),
 ('C5','Input bypass 100nF 50V','VIN_PROTECTED','GND'),
 ('C2','Output 22uF 10V min','VOUT_5V','GND'),
 ('C4','Output 22uF 10V min','VOUT_5V','GND'),
 ('C3','Boot 100nF','BOOT','SW'),
 ('L1','4.7uH WE 74437349047','SW','VOUT_5V'),
 ('R1','73.2k 1pct provisional','VOUT_5V','FB'),
 ('R2','10k 1pct provisional','FB','GND'),
 ('R3','100k EN upper provisional','VIN_PROTECTED','EN'),
 ('R4','100k EN lower provisional','EN','GND'),
 ('R5','100k PG pullup provisional','VOUT_5V','PG_5V'),
 ('J1','Protected battery','VIN_PROTECTED','GND'),
 ('J2','5V output','VOUT_5V','GND'),
 ('J3','Power good 5V logic','PG_5V','GND')]
for i,(ref,value,a,b) in enumerate(components):
    x = round(139.7+(i//5)*60.96,2)
    y = round(45.72+(i%5)*15.24,2)
    if ref in ('C1','C2','C4'):
        footprint = 'Capacitor_SMD:C_0805_2012Metric'
    elif ref in ('C3','C5'):
        footprint = 'Capacitor_SMD:C_0603_1608Metric'
    elif ref == 'L1':
        footprint = 'Supercar:L_WE_LHMI_7050'
    elif ref.startswith('J'):
        footprint = 'Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical'
    elif ref.startswith('R'):
        footprint = 'Resistor_SMD:R_0603_1608Metric'
    else:
        footprint = ''  # exact inductor land pattern and connectors TBD
    part(ref,'TwoPin',value,x,y,two,footprint)
    label(a,round(x-5.08,2),y,180)
    label(b,round(x+5.08,2),y,0)
text_note('REVIEW ONLY - 5V buck study, components and layout incomplete',15,15)
text_note('VIN requires external 2S protection; EN divider is not a battery cutoff',15,23)
text_note('PG is pulled to 5V: level shift before any 3.3V GPIO',15,130)
text_note('Inductor, capacitor derating, thermal and protection design required',15,138)
text_note('Do not fabricate or power this study',15,146)
(out/'power_stage.kicad_sch').write_text(
    f'(kicad_sch (version 20231120) (generator "eeschema") (uuid {sheet}) (paper "A4") '
    f'(lib_symbols {"".join(lib)}) {"".join(objects)} (sheet_instances (path "/" (page "1"))))\n')
(out/'PowerSupply.kicad_sym').write_text('(kicad_symbol_lib (version 20231120) (generator "eeschema")\n'+
    '\n'.join(s.replace('(symbol "PowerSupply:', '(symbol "', 1) for s in lib)+'\n)\n')
(out/'power_stage.kicad_pro').write_text('{}\n')
