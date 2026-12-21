# Powertrain component review

The old BOM is not a complete or verified circuit. Do not order its MP1584,
RZ7889, motor or protection parts as a finished design. The motor count,
part numbers and load conditions remain open.

## 2S supply and regulated 5 V

The proposed pack spans 8.4 V when fully charged down to the firmware's
6.5 V warning threshold. These figures describe the proposed configuration,
not a measured pack or verified protection setting. The ideal buck duty
cycle for 5 V is 59.5% at 8.4 V, 67.6% at 7.4 V and 76.9% at 6.5 V.
Losses and voltage drop across protection components increase the requirement.

The [MP1584 manufacturer datasheet](https://www.monolithicpower.com/en/documentview/productdocument/index/version/2/document_type/Datasheet/lang/en/sku/MP1584EN-LF-Z/document_id/204/)
shows its 5 V reference design for 8–28 V input. It recommends an external
bootstrap diode for high-duty-cycle conditions and explains that light-load
operation may require additional input headroom. This needs a design specific
to the entire pack voltage and transient range, including startup and motor
load. The old BOM's statement that the MP1584 simply supplies 5 V throughout
2S discharge is not established by the reference design.

A possible alternative is the [TI TPS563200](https://www.ti.com/lit/ds/symlink/tps563200.pdf).
Its 4.5–17 V input range alone is not sufficient proof. Its datasheet gives a
65% maximum recommended operating duty cycle, which implies 7.69 V minimum
for an ideal 5 V output under that criterion. At 6.5 V input the desired
76.9% duty exceeds that recommendation. Do not substitute it without a
validated design for the chosen battery range. A different topology, a
converter specified for the complete range, or a different system voltage
may be required.

## Motors and driver

The mechanical options currently show one or two motors but do not specify
exact motor part numbers, gearing, measured stall current or mechanical load.
A motor with the label N20 can have very different electrical ratings. For
example, [Pololu's 6 V HP micro metal gearmotor](https://www.pololu.com/product/4794/specs)
lists 1.6 A stall at 6 V. This is an example, not a specification for the
motor in this car. A 6 V-rated motor must not be assumed suitable for the
8.4 V full-charge battery.

The [DRV8833](https://www.ti.com/lit/ds/symlink/drv8833.pdf) is a candidate
for two brushed motors with a 2.7–10.8 V operating range and two bridges.
Its current and thermal limits, motor stall characteristics, battery
transients and protection need verification for the chosen parts. It requires
its charge-pump and internal-supply capacitors, a supply bypass, an nSLEEP
control and a suitable exposed-pad thermal layout. Its 1.5 A rating is not
proof it can continuously survive an unknown stall. One firmware forward and
one reverse GPIO can control both bridges together, but independent speed or
torque control needs more control signals and firmware changes.

The single-motor chassis now has a 2 mm stub-axle placeholder and support for
the undriven wheel. Its retention, bearing surface and motor-to-wheel coupling
remain unverified and it does not prove a functioning drive. Both chassis options and the PCB require
new electrical and mechanical design work followed by prototype testing.

## Motor-stage schematic study

The separate `motor_stage.kicad_sch` is a provisional DRV8833PWP circuit
for one motor on J1 or two motors on J1 and J2. It is not yet integrated
into the carrier, and has no PCB layout. The sense resistors are provisionally
0.2 Ω, corresponding to approximately 1 A nominal chopping threshold using
TI's 0.2 V relation. Select their actual value, power rating and thermal
layout for the specific motors and tolerances. Check motor startup torque.
Both bridges share the FWD and REV signals. Because the motors face opposite
directions, their wiring polarity must be set so the wheels turn together.

The schematic includes VM bypass, VINT bypass and the VCP-to-VM capacitor,
and connects the exposed pad to ground. The nSLEEP line is tied to an
external 3.3 V logic supply. This assumes correct startup, shutdown and
power sequencing and needs validation. nFAULT is brought out but the present
controller has no assigned input for monitoring it. It needs a pull-up and
an agreed host interface before use. Candidate connectors and passive parts are listed in
`motor_stage_candidates.csv`. They require electrical and footprint validation. The provisional IC footprint must be checked
against the selected package drawing. Motor supply, reverse polarity, fusing,
regulator, decoupling for the complete system and the PCB layout are absent.
KiCad ERC verifies symbol connections, not voltage ratings, current capacity,
thermal performance or physical operation.

## Provisional 5 V supply schematic

`power_stage.kicad_sch` studies TI's TPS563211, a synchronous 3 A buck
converter with a 4.2–18 V input range and a listed 98% maximum duty cycle.
This is a candidate for the proposed 2S range, not a tested solution. See
[TI's datasheet](https://www.ti.com/lit/ds/symlink/tps563211.pdf) for limits,
selection and layout guidance. The 73.2 kΩ/10 kΩ feedback divider gives
4.992 V nominal at the 0.6 V reference. MODE is grounded for Eco mode and
power-good operation. PG is pulled to the 5 V rail and must be level-shifted
before connection to any ESP32 3.3 V GPIO.

The schematic now uses TI table 8-2 nominal values for a 5 V output,
4.7 µH and two 22 µF output capacitors. The table requires their effective
L × C product to remain between 50 and 200 µH·µF. At exactly 4.7 µH, the
total effective output capacitance must therefore be 10.64–42.55 µF. Actual
inductor tolerance, DC bias, temperature and capacitor derating must be
included. The candidate inductor part and capacitor choices are listed in
`power_stage_candidates.csv` for further verification. The enable divider
remains a placeholder pending a complete design. At 8.4 V the ideal divider puts EN at 4.2 V, before the
chip's internal currents and transients. The EN pin has a 5.5 V recommended
maximum, so the divider and input protection must be checked together over
all startup, fault and transient conditions. This divider is not a validated
2S undervoltage cutoff. The schematic assumes an external protected pack and
omits reverse-polarity protection, switch, fuse, selected passive footprints,
thermal layout and full-system decoupling. In particular, capacitor DC-bias
derating, loop stability, ripple, startup and 5 V rail excursions under servo
and camera load remain unverified. ERC and netlist checks prove connectivity,
not a safe or functioning regulator. Do not build this schematic as-is.

For an illustrative 4.7 µH inductor at 600 kHz and ideal 5 V output, the
calculated inductor ripple is approximately 0.41 A peak-to-peak at 6.5 V
input and 0.72 A at 8.4 V input. At 3 A output, the latter corresponds to
3.36 A peak before tolerances, bias-dependent inductance and transients.
This is a sizing illustration, not a selected component. TI recommends
considering an inductor saturation rating at least as high as the switch
current limit for a conservative design. Verify the actual limit and selected
inductor's temperature and saturation curves before release.

Candidate values and part numbers come from the [TI evaluation board BOM](https://www.ti.com/lit/ug/sluucc6a/sluucc6a.pdf)
for the 3.3 V example, except for the 4.7 µH inductor, which is the 5 V
value from the device datasheet in the same inductor family. The [Würth
74437349047 datasheet](https://www.we-online.com/components/products/datasheet/74437349047.pdf)
lists 4.7 µH ±20%, 7.5 A typical for 10% inductance reduction and 6.2 A
for 40 K rise. Typical saturation data are not a guaranteed worst-case
limit. Confirm tolerance, temperature, available current and the exact
land pattern. The 22 µF 16 V output capacitor candidates must be checked
for actual capacitance at 5 V bias across tolerance, temperature and aging
against the required LC range. The 25 V input capacitor and 100 nF input
bypass also need their effective capacitance and layout verified. The EVM
uses a 3.3 V output and 2 oz copper, so its test results cannot certify this
5 V design or a different board.

The motor-stage study now has two nominal 10 µF, 25 V VM capacitors. Their
effective capacitance at operating voltage, temperature and tolerance needs
to meet the driver requirement. At 1 A, a 0.2 Ω sense resistor dissipates
0.2 W ideally. The selected 1 W candidate still needs pulse, ambient and
PCB thermal derating. The candidate JST XH header is rated 3 A with AWG 22
wire according to [JST](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf),
but actual connector, crimp, wire and transient currents must all be checked.
None of these candidate part numbers establishes distributor availability or
that a PCB assembly service will fit through-hole connectors.

## Combined schematic study

`complete_study.kicad_sch` combines the controller, motor driver and 5 V
converter studies on one sheet for electrical review. U21 is the motor
driver, U41 the converter, J21/J22 the motor connectors and J41 the
protected battery input. The driver bridges share the forward and reverse
commands, so they are not independently controlled. The controller's J2 pin
1 is connected to the driver's 3.3 V sleep input in this study. Confirm the
actual ESP32-CAM module's pinout, 3.3 V output capability, startup and
shutdown sequence. This is a schematic-only change. The existing v4 carrier
PCB leaves that pin unconnected and does not implement the combined circuit.

The shared VM net is assumed to come from an externally protected 2S pack.
The converter's 5 V output is connected to the carrier's 5 V input. This
omits reverse polarity protection, fusing, switches, finalized regulator
parts and layout, fault monitoring, power switches for the lights, and the
complete audio connection. Component placement, motor voltage and stall
current, regulator stability and power sequencing are not validated. The
schematic uses passive pin types in its custom symbols, so a clean ERC checks
basic connectivity only. Do not order or power it as a complete design.

## Combined PCB staging file

`complete_study.kicad_pcb` imports the 49 schematic footprints onto the
original 32 × 46 mm board. The 27 new motor and regulator footprints are
staged outside the outline on purpose. Only the original carrier tracks are
present. The board is not routed, placed, thermally designed or ready to
fabricate. The existing FreeCAD assembly uses the old carrier board, not this
combined draft. The board dimensions, connectors and both motor options still
need physical integration.

The DRC reports 61 unconnected items and zero parity mismatches. KiCad's DRC
reported no ordinary violations while all 27 new footprints were outside the
outline. Therefore `check_complete_layout.py` also checks pad bounds and fails
for every out-of-board footprint. Its pad test does not check complete
component body overhang or heights. The custom inductor footprint uses a
preliminary 8.4 × 3.5 mm pad arrangement from Würth's drawing, with a 2.5 mm
inner gap. The drawing's restricted area is not yet encoded as a PCB keepout.
Review the exact land pattern, 3D model, solder paste, restricted area and
thermal requirements before placement. No part of this draft proves electrical
operation or fabrication readiness.
