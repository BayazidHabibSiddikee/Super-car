"""Generate the 2S USB-C charger daughterboard project.

Run inside the KiCad Flatpak Python environment. This creates the schematic,
netlist and starter PCB; the routed PCB is generated after Freerouting import.
"""
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL
import xml.etree.ElementTree as ET
import pcbnew as pcb
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "review"
SCHEM = OUT / "usb_c_charger.kicad_sch"
BOARD = OUT / "usb_c_charger.kicad_pcb"


def uid(name):
    return str(uuid5(NAMESPACE_URL, "supercar-usb-c-charger/" + name))


sheet = uid("sheet")
font = '(effects (font (size 1 1)))'
libs, objects = [], []


def sym(name, ref_prefix, pins, w=10.16, h=12.7):
    pintext = []
    for num, pname, x, y, angle in pins:
        pintext.append(f'(pin passive line (at {x} {-y} {angle}) (length 2.54) '
                       f'(name "{pname}" {font}) (number "{num}" {font}))')
    libs.append(f'''(symbol "Charger:{name}" (pin_names (offset 0.5)) (in_bom yes) (on_board yes)
      (property "Reference" "{ref_prefix}" (at 0 0 0) {font})
      (property "Value" "{name}" (at 0 -2.54 0) {font})
      (symbol "{name}_0_1" (rectangle (start {-w} {h}) (end {w} {-h})
        (stroke (width 0.254) (type default)) (fill (type background))))
      (symbol "{name}_1_1" {''.join(pintext)}))''')


def part(ref, name, value, x, y, pins, footprint):
    pids = ' '.join(f'(pin "{n}" (uuid {uid(ref+"-"+str(n))}))' for n, *_ in pins)
    objects.append(f'''(symbol (lib_id "Charger:{name}") (at {x} {y} 0) (unit 1)
      (in_bom yes) (on_board yes) (uuid {uid(ref)})
      (property "Reference" "{ref}" (at {x} {y-4.5} 0) {font})
      (property "Value" "{value}" (at {x} {y-2.2} 0) {font})
      (property "Footprint" "{footprint}" (at {x} {y} 0) (effects (font (size 1 1)) (hide yes)))
      {pids} (instances (project "usb_c_charger" (path "/{sheet}" (reference "{ref}") (unit 1)))))''')


def glabel(net, x, y, angle=0):
    justify = 'right' if angle == 180 else 'left'
    objects.append(f'(global_label "{net}" (shape bidirectional) (at {x} {y} {angle}) '
                   f'(effects (font (size 1 1)) (justify {justify})) (uuid {uid(net+str(x)+str(y))}))')


twopin = [(1, '1', -5.08, 0, 0), (2, '2', 5.08, 0, 180)]
sym('TwoPin', 'U', twopin, 2.54, 1.27)

# The IP2326 internal cell-balance sense pins are left open because the selected
# two-wire pack must contain its own 2S BMS and cell balancing.
pins = []
left = [(1,'DM','NC'),(2,'DP','NC'),(3,'VSET','NC'),(4,'NTC','PACK_NTC'),
        (5,'BAT_STAT','NC'),(6,'LED','NC'),(7,'TIME_SET','TIME_SET'),
        (8,'VIN_UVSET','VIN_UVSET'),(9,'VIN_OVSET','NC'),(10,'CON_SEL','NC'),
        (11,'ISET','ISET'),(12,'EN','USB_5V')]
right = [(13,'VIN','USB_5V'),(14,'BST','BST'),(15,'LX','LX'),(16,'LX','LX'),
         (17,'LX','LX'),(18,'PGND','GND'),(19,'VSYS','VSYS'),(20,'VSYS','VSYS'),
         (21,'VOUT','PACK_POS'),(22,'VOUT','PACK_POS'),(23,'VBATM','NC'),
         (24,'VBAT_GND','NC')]
for i,(n,name,net) in enumerate(left):
    pins.append((n,name,-17.78, i*5.08, 0))
for i,(n,name,net) in enumerate(right):
    pins.append((n,name,17.78, i*5.08, 180))
pins.append((25,'EP',0,27.94,90))
sym('IP2326', 'U', pins, 15.24, 31.75)
part('U1','IP2326','IP2326 2S boost charger',76.2,76.2,pins,
     'Package_DFN_QFN:QFN-24-1EP_4x4mm_P0.5mm_EP2.75x2.75mm')
for i,(_,_,net) in enumerate(left):
    if net == 'NC':
        objects.append(f'(no_connect (at 58.42 {76.2+i*5.08}))')
    else:
        glabel(net,58.42,round(76.2+i*5.08,2),180)
for i,(_,_,net) in enumerate(right):
    if net == 'NC':
        objects.append(f'(no_connect (at 93.98 {76.2+i*5.08}))')
    else:
        glabel(net,93.98,round(76.2+i*5.08,2),0)
glabel('GND',76.2,104.14,0)

# Six-contact USB-C power receptacle, with CC pull-downs; data contacts are
# absent from this charging-only connector and the IP2326 DP/DM pins are NC.
usb_pins = [("A5","CC1",-5.08,0,0),("B5","CC2",-5.08,5.08,0),
            ("A9","VBUS_A",5.08,0,180),("B9","VBUS_B",5.08,5.08,180),
            ("A12","GND_A",-5.08,10.16,0),("B12","GND_B",5.08,10.16,180),
            ("SH","SHIELD",0,15.24,90)]
sym('USB_C_6P','J',usb_pins,10.16,12.7)
part('J1','USB_C_6P','USB-C 5V charging input',76.2,177.8,usb_pins,
     'Connector_USB:USB_C_Receptacle_GCT_USB4125-xx-x_6P_TopMnt_Horizontal')
for n,net,x,y,a in [("A5","CC1",71.12,177.8,180),("B5","CC2",71.12,182.88,180),
                    ("A9","USB_5V",81.28,177.8,0),("B9","USB_5V",81.28,182.88,0),
                    ("A12","GND",71.12,187.96,180),("B12","GND",81.28,187.96,0),
                    ("SH","GND",76.2,193.04,0)]: glabel(net,x,y,a)

parts = [
 ('C1','10uF 25V input bypass','USB_5V','GND','Capacitor_SMD:C_0805_2012Metric'),
 ('C2','100nF 25V VIN bypass','USB_5V','GND','Capacitor_SMD:C_0603_1608Metric'),
 ('C3','22uF 25V VSYS capacitor','VSYS','GND','Capacitor_SMD:C_0805_2012Metric'),
 ('C4','22uF 25V VSYS capacitor','VSYS','GND','Capacitor_SMD:C_0805_2012Metric'),
 ('C5','10uF 25V battery output bypass','PACK_POS','GND','Capacitor_SMD:C_0805_2012Metric'),
 ('C6','100nF BST capacitor','BST','LX','Capacitor_SMD:C_0603_1608Metric'),
 ('R1','180k ISET (500mA)','ISET','GND','Resistor_SMD:R_0603_1608Metric'),
 ('R2','120k charge timer (12h)','TIME_SET','GND','Resistor_SMD:R_0603_1608Metric'),
 ('R3','68k input UV setting','VIN_UVSET','GND','Resistor_SMD:R_0603_1608Metric'),
 ('R4','5.1k USB-C CC1 Rd','CC1','GND','Resistor_SMD:R_0603_1608Metric'),
 ('R5','5.1k USB-C CC2 Rd','CC2','GND','Resistor_SMD:R_0603_1608Metric'),
 ('R6','82k NTC bias resistor','PACK_NTC','GND','Resistor_SMD:R_0603_1608Metric'),
 ('L1','2.2uH boost inductor 6A','LX','PACK_POS','Inductor_SMD:L_Wuerth_WE-PD-Typ-7345'),
 ('F1','Littelfuse 1206L300/12SLYR, 3A hold 12V PPTC','PACK_POS','SYS_VBAT','Fuse:Fuse_1206_3216Metric'),
 ('J2','Battery pack in (2S protected)','PACK_POS','GND','Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical'),
 ('J3','System battery pass-through','SYS_VBAT','GND','Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical'),
 ('J4','Pack thermistor (100k NTC B4100)','PACK_NTC','GND','Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical'),
]
for i,(ref,value,a,b,fp) in enumerate(parts):
    x=139.7+(i//5)*60.96; y=50.8+(i%5)*15.24
    part(ref,'TwoPin',value,x,y,twopin,fp)
    glabel(a,x-5.08,y,180); glabel(b,x+5.08,y,0)

text = [
 'Two-cell 18650 pack: 2S Li-ion, 7.4V nominal / 8.4V full.',
 'Use a prebuilt 2S pack with protection and cell balancing; this board is not a BMS.',
 '500mA CC/CV charge setting (RISET=180k). Attach external 100k B4100 NTC to pack.',
 'USB-C input is 5V only. Charge with vehicle switched off; charger has no system power path.',
 'The IP2326 balance-sense pins are intentionally NC for a protected two-wire pack.',
]
for i,line in enumerate(text):
    objects.append(f'(text "{line}" (at 15 {15+i*7} 0) (effects (font (size 1.2 1.2)) (justify left)) (uuid {uid("note"+str(i))}))')

if '--board' not in sys.argv:
    SCHEM.write_text(f'''(kicad_sch (version 20231120) (generator "eeschema") (uuid {sheet}) (paper "A3")
(lib_symbols {"".join(libs)}) {"".join(objects)}
(sheet_instances (path "/" (page "1"))))\n''')
    (OUT/'Charger.kicad_sym').write_text('(kicad_symbol_lib (version 20231120) (generator "eeschema")\n'+
    '\n'.join(s.replace('(symbol "Charger:', '(symbol "',1) for s in libs)+'\n)\n')
    (OUT/'usb_c_charger.kicad_pro').write_text('{}\n')
    if '--board' not in sys.argv:
        print('Generated charger schematic')
        raise SystemExit(0)

# Export the schematic netlist and use it to create the initial board.
root = ET.parse(OUT/'usb_c_charger.xml').getroot()
board = pcb.BOARD()
board.SetFileName(str(BOARD))
net_items = {}
for net in root.findall('./nets/net'):
    name = net.get('name')
    if not name or name == '': continue
    item = pcb.NETINFO_ITEM(board,name); board.Add(item); net_items[name]=item
io = pcb.PCB_IO_KICAD_SEXPR()
placements = {
 'J1':(21,27.175,0), 'J2':(6,5,0), 'J3':(36,5,0), 'J4':(4,24,0),
 'U1':(21,15,0), 'L1':(30,15,0),
 'C1':(13,20,0),'C2':(17,21,0),'C3':(14,10,0),'C4':(18,10,0),'C5':(27,8,0),'C6':(25,20,0),
 'R1':(10,11,0),'R2':(14,15,0),'R3':(10,16,0),'R4':(29,23,0),'R5':(33,23,0),'R6':(36,23,0),
 'F1':(37,17,0),
}
comps={c.get('ref'):c for c in root.findall('./components/comp')}
for ref,c in comps.items():
    libid=c.findtext('footprint')
    if not libid: continue
    lib,name=libid.split(':',1)
    if lib=='Charger': continue
    folder=Path('/app/extensions/Library/footprints')/(lib+'.pretty')
    fp=io.FootprintLoad(str(folder),name)
    if fp is None: raise RuntimeError('Missing footprint '+libid)
    fp.SetFPID(pcb.LIB_ID(lib,name)); fp.SetReference(ref); fp.SetValue(c.findtext('value') or '')
    x,y,a=placements[ref]; fp.SetPosition(pcb.VECTOR2I(pcb.FromMM(x),pcb.FromMM(y))); fp.SetOrientationDegrees(a)
    board.Add(fp)
    for pad in fp.Pads():
        for net in root.findall('./nets/net'):
            if net_items.get(net.get('name')) is None: continue
            if any(n.get('ref')==ref and n.get('pin')==str(pad.GetNumber()) for n in net.findall('node')):
                pad.SetNet(net_items[net.get('name')]); break

# Board outline. The CAD deck will hold the daughterboard in a printed clip.
shape=pcb.PCB_SHAPE(); shape.SetShape(pcb.SHAPE_T_RECT); shape.SetStart(pcb.VECTOR2I(pcb.FromMM(0),pcb.FromMM(0))); shape.SetEnd(pcb.VECTOR2I(pcb.FromMM(42),pcb.FromMM(30))); shape.SetLayer(pcb.Edge_Cuts); shape.SetWidth(pcb.FromMM(0.05)); board.Add(shape)
pcb.SaveBoard(str(BOARD),board)
print('Generated USB-C 2S charger schematic and 42x30mm unrouted board')
