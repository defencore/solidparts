# XZ connector insertion slide

A side-facing vertical carriage rides on a horizontal screw stage. The carrier leaves the space above the receiving fixture open.

Bring a compliant test plug down onto two sockets separated by 110 mm. Attach the connector holder to the vertical carriage.

Use the upright end mounting holes inside the Z stage. Set the motor uppermost. Reference the upper clearance position before translating. Provide a compliant connector holder with a travel stop. Check the actual load moments and cable sweep before fitting the tool. The external frame, tooling and wiring are project specific. Drive the input shafts in SolidCraft to move the carriages. The colored marks show rotation. Input travel follows the nominal drive ratio. Cutaways, shafts and couplings illustrate the transmission. Consult the supplier drawing for internal geometry. Thread profiles, bearings and minor hardware are simplified.

## Mechanical data

- Cycle steps — 6
- Moving axes — 4
- Programmed path — 110 mm station pitch, 26 mm descent
- Cross slide per input turn — 6.35 mm
- Vertical per input turn — 1.27 mm

## Installation

- Base fixing — M6 at 25 × 50 mm
- Output interface — M6 × 1 on 12.5 mm pitch, 6.3 mm deep

## Mechanical bill of materials

- 1 × stage-x-lsq150b (default) — Reference the stage on a flat bed. Place the drive end clear of the transfer window.
- 1 × stage-x-lsq075a (default) — Seat the far end on the supporting carriage. Use the internal end access and factory fixing set. Check tool overhang.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Cross slide Saddle, Cross slide Way 1, Cross slide Way 2, Vertical Saddle, Vertical Way 1, Vertical Way 2 to see the drive.

- Socket pitch — Follows Cross slide screw input × 0.017638889. Moves Cross slide Nut, Cross slide Saddle, Vertical Bed, Vertical Way 1, Vertical Way 2, Vertical Stop, Vertical Bearing, Vertical Motor, Vertical Dial.
- Test stroke — Follows Vertical screw input × 0.0035277778. Moves Vertical Nut, Vertical Saddle.
- Cross slide screw input — Drive from 0 to 6236.22 deg. Moves Cross slide Leadscrew, Cross slide Rotation mark.
- Vertical screw input — Drive from -7370.079 to 0 deg. Moves Vertical Leadscrew, Vertical Rotation mark.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Socket pitch (mm) — 0 → 0 → 0 → 110 → 110 → 110 → 0
- Test stroke (mm) — 0 → -26 → 0 → 0 → -26 → 0 → 0
- Cross slide screw input (degrees) — 0 → 0 → 0 → 6236.22 → 6236.22 → 6236.22 → 0
- Vertical screw input (degrees) — 0 → -7370.08 → 0 → 0 → -7370.08 → 0 → 0
