# Steerable AGV traction pod

A horizontal traction servo and slewing stage steer a single drive tyre about the contact centre.

Use one pod at the steering end of a three-wheel tug with two passive rear wheels.

The example aligns the pod at rest, rolls along an arc, backs out and straightens. Compute chassis curvature from the actual wheelbase. Drive the traction rotor through 270° for 10° at the tyre. Hide the motor and gearhead to see the input and output shafts. The steering pinion walks around the fixed crown, carrying the yoke with it. The pitch surfaces and transmission internals are illustrative. Mount the fixed crown under the chassis with the zero mark toward +X. Allow a cable loop for steering and provide traction and steering controllers. The ring pitch circle, motor cases and wheel hubs are layout approximations. Transfer the actual hole positions from the ordered drawing before drilling.

## Mechanical data

- Cycle steps — 4
- Moving axes — 4
- Tread — Ø210 mm per pod
- Example steering — 0 to +36°
- Steering input — 157.846° pinion travel relative to yoke
- Traction input — Rotor · 27:1
- Roll per traverse — 150° or 274.9 mm nominal

## Installation

- Top datum — 275 mm over floor
- Pilot — Ø228 mm
- Planning circle — 8 × M8 on Ø198 mm, confirm before cutting

## Mechanical bill of materials

- 1 × agv-tyd210 (default) — Complete unit with steering motor, traction motor, encoder and tyre set. Check controller and connector options at order.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Pod 1 motor, Pod 1 gearhead to see the drive.

- Pod 1 steering — Follows Pod 1 steering pinion × 0.22807018. Moves Pod 1 slew bearing, Pod 1 yoke deck, Pod 1 steering flange, Pod 1 steering reducer, Pod 1 steering servo, Pod 1 steering encoder, Pod 1 gearhead, Pod 1 motor, Pod 1 feedback, Pod 1 reduction stage.
- Pod 1 traction rotor — Drive from 0 to 4050 deg. Moves Pod 1 rotor.
- Pod 1 steering pinion — Drive from 0 to 157.8462 deg. Moves Pod 1 pinion.
- Pod 1 outer traction — Follows Pod 1 traction rotor × 0.037037037. Moves Pod 1 wheel spindle, Pod 1 outer rim, Pod 1 outer tyre, Pod 1 outer hub.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Pod 1 steering (degrees) — 0 → 36 → 36 → 36 → 0
- Pod 1 traction rotor (degrees) — 0 → 0 → 4050 → 0 → 0
- Pod 1 steering pinion (degrees) — 0 → 157.846 → 157.846 → 157.846 → 0
- Pod 1 outer traction (degrees) — 0 → 0 → 150 → 0 → 0
