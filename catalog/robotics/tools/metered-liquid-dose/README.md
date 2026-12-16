# Positive-displacement dosing module

A motorized syringe draws through one port and discharges through the other after the rotary valve changes position.

Feed a traversing dispensing tip on an automated fill station. A 30 mm metering stroke displaces 5 mL nominally.

Install the pump on the cell frame or on the moving head after checking its mass. Connect the reservoir and tip to opposite valve ports. Supply 24 VDC and a serial controller. Prime and calibrate with the working fluid. The barrel is sectioned, the seal clearance is exaggerated and the valve marker indicates routing. The rear mounting features and port clocking are illustrative. Confirm against the ordered pump revision. The section shows a representative 5 mm lead screw and nut. Rotate the input one turn for 5 mm of carriage movement. The selector has its own actuator.

## Mechanical data

- Cycle steps — 4
- Moving axes — 3
- Metering stroke — 30 mm
- Nominal displacement — 5 mL per stroke
- Drive — Ball screw and selector motor
- Control — RS-232 / RS-485

## Installation

- Space allowance — 46 × 115 × 127 mm, excluding tubing
- Ports — 1/4-28
- Supply — 24 VDC

## Mechanical bill of materials

- 1 × xc-metering-pump (default) — Use the polymer non-distribution valve with the serial controller board. Specify the syringe separately.
- 1 × xc-glass-syringe (default) — Couple the glass barrel to the center valve port and the plunger to the drive carriage.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Drive, Barrel to see the drive.

- Metering screw — Drive from -2160 to 0 deg. Moves Screw shaft, Screw index, Motor shaft.
- Metering carriage — Follows Metering screw × 0.013888889. Moves Carriage, Ball nut, Metering rod, Piston seal.
- Port selector — Drive from 0 to 90 deg. Moves Selector.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Metering screw (degrees) — 0 → -2160 → -2160 → 0 → 0
- Metering carriage (mm) — 0 → -30 → -30 → 0 → 0
- Port selector (degrees) — 0 → 0 → 90 → 90 → 0
