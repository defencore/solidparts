# Orbital finishing head

A 2.5 mm eccentric carries a perforated pad. Its floating bearing isolates the pad from direct spindle rotation.

Sand a flat composite panel with a robot following overlapping passes. Reserve perimeter clearance for the orbit and extraction line.

Mount the sander with the quick coupling and route dust extraction to the moving head. Align the disc with the pad holes. The study isolates one orbit with pad orientation held constant to show eccentric motion. Free pad spin varies under load. Housing and dust routing are schematic.

## Mechanical data

- Cycle steps — 4
- Moving axes — 2
- Pad diameter — 127 mm
- Orbit — Ø5 mm
- Swept diameter — 132 mm
- Backing height — 9.5 mm

## Installation

- Mount — OnRobot Quick Changer with BC50 adapter
- Disc — 127 mm hook and loop, match hole pattern

## Mechanical bill of materials

- 1 × orbital-sander-kit (default) — Use the tool with its standard backing plate and robot-specific mounting kit.
- 1 × abrasive-127 (default) — Match the hole pattern to the actual pad. Select grit for the coating.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Skirt to see the drive.

- Eccentric drive — Drive from 0 to 360 deg. Moves Eccentric, Crank pin.
- Floating pad bearing — Drive from -360 to 0 deg. Moves Backing plate, Foam, Abrasive.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Eccentric drive (degrees) — 0 → 90 → 180 → 270 → 360
- Floating pad bearing (degrees) — 0 → -90 → -180 → -270 → -360
