# Split-tread steering carriage

Two driven tyres share the load across a central slewing yoke. Differential wheel speed reduces scrub during steering.

Package a low-profile twin-wheel steering drive below a pallet shuttle with passive support wheels.

The animation includes equal and opposite roll during a stationary steering change, using wheel offsets of ±100 mm. The internal differential is enclosed. Drive the differential carrier for equal-wheel travel. Turning the steering pinion counter-rotates the wheels relative to the carrier under the no-slip assumption. The steering pinion walks around the fixed crown, carrying the yoke with it. The pitch surfaces and transmission internals are illustrative. Mount the fixed crown under the chassis with the zero mark toward +X. Allow a cable loop for steering and provide traction and steering controllers. The ring pitch circle, motor cases and wheel hubs are layout approximations. Transfer the actual hole positions from the ordered drawing before drilling.

## Mechanical data

- Cycle steps — 4
- Moving axes — 5
- Tread — 2 × Ø210 mm
- Example steering — 0 to +36°
- Steering input — 90° pinion travel relative to yoke
- Traction input — Differential carrier · 1:1 average
- Roll per traverse — 150° or 274.9 mm nominal

## Installation

- Top datum — 260 mm over floor
- Pilot — Ø200 mm
- Planning circle — 12 × M10 on Ø172 mm, confirm before cutting

## Mechanical bill of materials

- 1 × agv-tysd210 (default) — Complete unit with steering motor, traction motor, encoder and tyre set. Check controller and connector options at order.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Pod 1 differential to see the drive.

- Pod 1 steering — Follows Pod 1 steering pinion × 0.4. Moves Pod 1 slew bearing, Pod 1 yoke deck, Pod 1 steering flange, Pod 1 steering reducer, Pod 1 steering servo, Pod 1 steering encoder, Pod 1 differential, Pod 1 motor, Pod 1 feedback.
- Pod 1 differential carrier — Drive from 0 to 150 deg. Moves Pod 1 carrier.
- Pod 1 steering pinion — Drive from 0 to 90 deg. Moves Pod 1 pinion.
- Pod 1 outer steering correction — Follows Pod 1 steering pinion × 0.38095238. Moves Pod 1 outer drive, Pod 1 outer rim, Pod 1 outer tyre, Pod 1 outer hub.
- Pod 1 inner steering correction — Follows Pod 1 steering pinion × -0.38095238. Moves Pod 1 inner drive, Pod 1 inner rim, Pod 1 inner tyre, Pod 1 inner hub.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Pod 1 steering (degrees) — 0 → 36 → 36 → 36 → 0
- Pod 1 differential carrier (degrees) — 0 → 0 → 150 → 0 → 0
- Pod 1 steering pinion (degrees) — 0 → 90 → 90 → 90 → 0
- Pod 1 outer steering correction (degrees) — 0 → 34.2857 → 34.2857 → 34.2857 → 0
- Pod 1 inner steering correction (degrees) — 0 → -34.2857 → -34.2857 → -34.2857 → 0
