# Hollow strain-wave wrist joint

An integrated servo, strain-wave reduction and output bearing drive a compact wrist flange around a continuous cable passage.

Rotate the gripper on a transfer arm to match an asymmetric tray pocket without twisting the upstream link.

Center the joint on the arm register and locate the tool by the output pilot. Route a flexible service loop through the axis. Specify the matching servo amplifier and encoder harness. The winding, strain-wave internals and connectors are simplified. Confirm the suffix, screw depths, heat path and radial load on the selected actuator. Drive Wave generator by one turn. The oval cam carries the engagement zones around the fixed circular spline. The tool moves −3.6 degrees. The flex cup shows a rigid clearance envelope. Elastic deformation and spline teeth are omitted. Hide Servo barrel, Heat spreader, Arm flange, Reducer case, Circular spline, Flex cup. Internal shapes and drive layouts illustrate the operating principle only. Confirm the production design with the supplier.

## Mechanical data

- Cycle steps — 7
- Moving axes — 2
- Reduction — 100 to 1
- Example excursion — −90° to +90°

## Installation

- Through bore — 18 mm
- Support flange — Ø128 mm, 6 × Ø5.6 on Ø118 mm
- Tool face — 6 × M5, 8 mm deep on Ø60 mm
- Pilot — Ø25 H7

## Mechanical bill of materials

- 1 × fha-17c-100 (default) — Select the 100 ratio hollow actuator with the matching feedback interface and amplifier.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Servo barrel, Heat spreader, Arm flange, Reducer case, Circular spline, Flex cup to see the drive.

- Wave generator — Drive from -9000 to 9000 deg. Moves Motor rotor, Rotor shaft, Oval cam.
- Wrist roll — Follows Wave generator × -0.01. Moves Flex cup, Tool flange.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Wave generator (degrees) — 0 → -4500 → -9000 → -9000 → 0 → 9000 → 9000 → 0
- Wrist roll (degrees) — 0 → 45 → 90 → 90 → 0 → -90 → -90 → 0
