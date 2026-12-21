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
