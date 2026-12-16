# Axial seating compensator

A guided tool plate takes up height error during a vertical seating operation. A pneumatic lock holds it for transfer.

Seat a plastic lid on a varying stack height. The example uses 6 mm of the available 8 mm travel.

Fit between robot and lid tooling. Release the lock for the seating move, unload, then relock. Independent guide columns show the axial degree of freedom. The internal spring and locking piston are omitted. Verify the tool-side adapter and lock sequence for the selected hardware.

## Mechanical data

- Cycle steps — 5
- Moving axes — 1
- Envelope — 64 × 64 × 53 mm
- Available stroke — 8 mm
- Example compression — 6 mm
- Return — Spring

## Installation

- Robot side — ISO 9409-1-50-4-M6
- Tool side — AGE-Z 2 size 50 adapter
- Lock — Compressed air

## Mechanical bill of materials

- 1 × age-z2-050 (default) — Use the locking version. Payload, moment and return force depend on the attached tooling.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Housing to see the drive.

- Axial compliance — Drive from -6 to 0 mm. Moves Center guide, Guide 1, Guide 2, Guide 3, Guide 4, Tool plate.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Axial compliance (mm) — 0 → 0 → -2 → -6 → 0 → 0
