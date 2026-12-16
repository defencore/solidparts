# Crab-steering drive bridge

Two coordinated steering pods on one subframe change the direction of travel without rotating the load.

Shift a long cart sideways into a conveyor lane using the same module at both ends of the load and compliant support casters.

Centre the steering encoders together. Command both pods to +90° before driving the traverse. The return stroke brings the load back with unchanged heading. Drive the traction rotor through 270° for 10° at the tyre. Hide the motor and gearhead to see the input and output shafts. The steering pinion walks around the fixed crown, carrying the yoke with it. The pitch surfaces and transmission internals are illustrative. Mount the fixed crown under the chassis with the zero mark toward +X. Allow a cable loop for steering and provide traction and steering controllers. The ring pitch circle, motor cases and wheel hubs are layout approximations. Transfer the actual hole positions from the ordered drawing before drilling.

## Mechanical data

- Cycle steps — 4
- Moving axes — 8
- Tread — Ø210 mm per pod
- Example steering — 0 to +90°
- Steering input — 394.615° pinion travel relative to yoke
- Traction input — Rotor · 27:1
- Roll per traverse — 150° or 274.9 mm nominal

## Installation

- Centres — 600 mm along X
- Deck attachment — 4 × Ø13 on 290 × 208 mm
- Top datum — 275 mm over floor
- Pilot — Ø228 mm
- Planning circle — 8 × M8 on Ø198 mm, confirm before cutting

## Mechanical bill of materials

- 2 × agv-tyd210 (default) — Complete unit with steering motor, traction motor, encoder and tyre set. Check controller and connector options at order.
- 1 × agv-bridge-stock (default) — Machine two cable holes and transfer the eight-hole pattern per drive. Keep both zero marks parallel.
- 16 × socket-head-cap (m8-30) — Eight screws per crown through 12 mm plate. Confirm usable thread depth on the supplied drives.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Pod 1 motor, Pod 1 gearhead, Pod 2 motor, Pod 2 gearhead to see the drive.

- Pod 1 steering — Follows Pod 1 steering pinion × 0.22807018. Moves Pod 1 slew bearing, Pod 1 yoke deck, Pod 1 steering flange, Pod 1 steering reducer, Pod 1 steering servo, Pod 1 steering encoder, Pod 1 gearhead, Pod 1 motor, Pod 1 feedback, Pod 1 reduction stage.
- Pod 1 traction rotor — Drive from 0 to 4050 deg. Moves Pod 1 rotor.
- Pod 1 steering pinion — Drive from 0 to 394.6154 deg. Moves Pod 1 pinion.
- Pod 1 outer traction — Follows Pod 1 traction rotor × 0.037037037. Moves Pod 1 wheel spindle, Pod 1 outer rim, Pod 1 outer tyre, Pod 1 outer hub.
- Pod 2 steering — Follows Pod 2 steering pinion × 0.22807018. Moves Pod 2 slew bearing, Pod 2 yoke deck, Pod 2 steering flange, Pod 2 steering reducer, Pod 2 steering servo, Pod 2 steering encoder, Pod 2 gearhead, Pod 2 motor, Pod 2 feedback, Pod 2 reduction stage.
- Pod 2 traction rotor — Drive from 0 to 4050 deg. Moves Pod 2 rotor.
- Pod 2 steering pinion — Drive from 0 to 394.6154 deg. Moves Pod 2 pinion.
- Pod 2 outer traction — Follows Pod 2 traction rotor × 0.037037037. Moves Pod 2 wheel spindle, Pod 2 outer rim, Pod 2 outer tyre, Pod 2 outer hub.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Pod 1 steering (degrees) — 0 → 90 → 90 → 90 → 0
- Pod 1 traction rotor (degrees) — 0 → 0 → 4050 → 0 → 0
- Pod 1 steering pinion (degrees) — 0 → 394.615 → 394.615 → 394.615 → 0
- Pod 1 outer traction (degrees) — 0 → 0 → 150 → 0 → 0
- Pod 2 steering (degrees) — 0 → 90 → 90 → 90 → 0
- Pod 2 traction rotor (degrees) — 0 → 0 → 4050 → 0 → 0
- Pod 2 steering pinion (degrees) — 0 → 394.615 → 394.615 → 394.615 → 0
- Pod 2 outer traction (degrees) — 0 → 0 → 150 → 0 → 0
