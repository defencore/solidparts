# Five-axis dual tilt exchange

The common vertical indexer transports two complete tilt and turn modules. Both local spindle frames follow their own tilt bearings.

Process a valve block from the top and the side, then exchange it with a second nest for robotic removal.

Use horizontal decks for transfer. Tip only the active nest after the exchange finishes. Mount each fixture above the through-bore and check clearance with the opposing station. The base, drives and fixture holes are layout envelopes. Transfer the anchor and fixture patterns from the approved machine drawing. Provide the workholding, compatible external-axis controller, cable set and cell guarding. Check the loaded sweep, inertia and offset moment separately. Drive the illustrated coupling shafts independently. A shaft and its bolted output move one to one. The upstream motor reduction is not modeled. Hide the surrounding bearing housings to inspect the shafts. Internal shapes and drive layouts illustrate the operating principle only. Confirm the production design with the supplier.

## Mechanical data

- Cycle steps — 10
- Moving axes — 10
- Motion — Shared 180° index and two independent tilt and turn stations
- Tip positions — 0° and 90°

## Installation

- Loading height — 863 mm
- Bore — 60 mm
- Fixture radius class — 400 mm

## Mechanical bill of materials

- 1 × kp5-v2h2v500 (default) — Order the two tilt modules, both powered platters and common rotary indexer as a complete positioner.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Index reducer, Thrust bearing, Head A, Head pivot A, Bearing A, Head B, Head pivot B, Bearing B to see the drive.

- Index carrier — Follows Index carrier shaft × 1. Moves Station spine, Head A, Head pivot A, Tail A, Tail pivot A, Head B, Head pivot B, Tail B, Tail pivot B.
- Tilt A — Follows Tilt A shaft × 1. Moves Cradle A, Bearing A.
- Spindle A — Follows Spindle A shaft × 1. Moves Worktable A.
- Tilt B — Follows Tilt B shaft × 1. Moves Cradle B, Bearing B.
- Spindle B — Follows Spindle B shaft × 1. Moves Worktable B.
- Index carrier shaft — Drive from 0 to 180 deg. Moves Index carrier coupling.
- Tilt A shaft — Drive from 0 to 90 deg. Moves Tilt A coupling.
- Spindle A shaft — Drive from -90 to 0 deg. Moves Spindle A coupling.
- Tilt B shaft — Drive from -90 to 0 deg. Moves Tilt B coupling.
- Spindle B shaft — Drive from 0 to 90 deg. Moves Spindle B coupling.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Index carrier (degrees) — 0 → 0 → 0 → 0 → 90 → 180 → 180 → 180 → 180 → 90 → 0
- Tilt A (degrees) — 0 → 90 → 90 → 0 → 0 → 0 → 0 → 0 → 0 → 0 → 0
- Spindle A (degrees) — 0 → 0 → -90 → 0 → 0 → 0 → 0 → 0 → 0 → 0 → 0
- Tilt B (degrees) — 0 → 0 → 0 → 0 → 0 → 0 → -90 → -90 → 0 → 0 → 0
- Spindle B (degrees) — 0 → 0 → 0 → 0 → 0 → 0 → 0 → 90 → 0 → 0 → 0
- Index carrier shaft (degrees) — 0 → 0 → 0 → 0 → 90 → 180 → 180 → 180 → 180 → 90 → 0
- Tilt A shaft (degrees) — 0 → 90 → 90 → 0 → 0 → 0 → 0 → 0 → 0 → 0 → 0
- Spindle A shaft (degrees) — 0 → 0 → -90 → 0 → 0 → 0 → 0 → 0 → 0 → 0 → 0
- Tilt B shaft (degrees) — 0 → 0 → 0 → 0 → 0 → 0 → -90 → -90 → 0 → 0 → 0
- Spindle B shaft (degrees) — 0 → 0 → 0 → 0 → 0 → 0 → 0 → 90 → 0 → 0 → 0
