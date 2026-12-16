# Four-jaw square locator

Four radial jaws close on the faces of a square part, locating both centerlines with a single air valve.

Orient an 18 mm square terminal block in a wiring fixture.

Align the four flats with the workpiece before closing. A rectangular section needs two pairs of different offsets. Use the center of travel for contact. The preview shows unloaded limits. Finish all shoes together, then fasten each shoe with two M5 screws. Supply an adapter to the robot wrist, mounting screws, air lines and valve control. Confirm the interface and tooling limits on the ordered revision. Ports, internal drives and guide profiles are simplified. Hide Air chuck to inspect the example drive. The teal piston carries inclined slots. Each slot captures a red cross pin on a guided slide. The drive illustrates one possible internal arrangement. Confirm the production design with the supplier.

## Mechanical data

- Cycle steps — 3
- Moving axes — 5
- Master jaws — 4
- Stroke per jaw — 6 mm
- Tool opening — 14–26 mm
- Grip — External
- Jaw face height — 55 mm
- Cam model — 6 mm piston travel · 45° captive slots · 1∶1

## Installation

- Mounting threads — 4 × M6, 52 × 34 mm, 12 mm deep
- Shoe holes — 2 × M5 on 14 mm centers per jaw
- Rear face — Z = 0
- Tooling — 30 × 10 × 28 mm finished shoes, 10 mm soles

## Mechanical bill of materials

- 1 × chuck-mhs4-50d (default) — Double acting, master jaws included. Match the rear mounting pattern and pneumatic option.
- 4 × chuck-step-shoe (default) — Cut a 10 mm sole, leave a 4 × 18 mm toe at one end. Drill two Ø5.5 holes on the centerline at 11 and 25 mm from the toe end. Counterbore Ø9 × 5 mm from the tool side. The model shows the finished part.
- 8 × socket-head-cap (m5-12) — Seat each head flush. The nominal thread engagement is 7 mm.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Air chuck, Guide cover to see the drive.

- Pneumatic piston — Drive from 0 to 6 mm. Moves Piston crown, Inclined cam 1, Inclined cam 2, Inclined cam 3, Inclined cam 4.
- Radial jaw 1 — Follows Pneumatic piston × -1. Moves Follower pin 1, Cam follower 1, Master jaw 1, Shoe 1, Shoe screw 1 1, Shoe screw 1 2.
- Radial jaw 2 — Follows Pneumatic piston × -1. Moves Follower pin 2, Cam follower 2, Master jaw 2, Shoe 2, Shoe screw 2 1, Shoe screw 2 2.
- Radial jaw 3 — Follows Pneumatic piston × -1. Moves Follower pin 3, Cam follower 3, Master jaw 3, Shoe 3, Shoe screw 3 1, Shoe screw 3 2.
- Radial jaw 4 — Follows Pneumatic piston × -1. Moves Follower pin 4, Cam follower 4, Master jaw 4, Shoe 4, Shoe screw 4 1, Shoe screw 4 2.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Pneumatic piston (mm) — 0 → 6 → 6 → 0
- Radial jaw 1 (mm) — 0 → -6 → -6 → 0
- Radial jaw 2 (mm) — 0 → -6 → -6 → 0
- Radial jaw 3 (mm) — 0 → -6 → -6 → 0
- Radial jaw 4 (mm) — 0 → -6 → -6 → 0
