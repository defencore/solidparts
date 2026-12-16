# O-ring expansion and stripping head

Three expanding sectors stretch a seal over an external shoulder. A separate 5 mm axial stroke retracts the sectors behind their strippers.

Plan installation of a 34 × 2.5 mm seal over a Ø36 mm lead-in onto a piston. Confirm allowable elastomer strain and groove fit on a sample.

Use the A jaw set for external installation. Leave the B set idle. Extend the sectors inside the loose ring and spread them together. The robot moves the head over the shoulder during the hold. Retract the sectors while the visible outer lips push the seal into the groove. Withdraw clear of the shoulder before closing. Order matched tooling sized to the actual seal and shoulder. This interface model shows the unloaded sequence. Cartridge mounts, stripper springs and stem profiles are schematic. Supply an adapter to the robot wrist, mounting screws, air lines and valve control. Confirm the interface and tooling limits on the ordered revision. Ports, internal drives and guide profiles are simplified. Hide Gripper shell to inspect the example drive. The teal piston carries inclined slots. Each slot captures a red cross pin on a guided slide. The drive illustrates one possible internal arrangement. Confirm the production design with the supplier.

## Mechanical data

- Cycle steps — 6
- Moving axes — 7
- Bare gripper — Ø85 × 98 mm
- A travel available — 21 mm per finger
- Demo spread — 5.8 mm per sector
- Strip stroke — 5 mm
- Tool OD at pickup — 32 mm
- Cam model — 5.8 mm piston travel · 45° captive slots · 1∶1

## Installation

- Rear mount — 3 × M5 on Ø55 mm, max 10 mm engagement
- Tooling — Three matched external seal cartridges
- Approach — Coaxial, along Z
- Pneumatic functions — A jaw open and close, A jaw advance and retract

## Mechanical bill of materials

- 1 × org-seal-body (default) — Pneumatic body with three A jaws, three B jaws and independent axial retraction on A.
- 1 × org-outer-tools (default) — Order a complete application-specific cartridge set with fixing hardware. Specify 34 × 2.5 mm seal, Ø36 mm shoulder and 5 mm stripping stroke. Verify spring clearance with the tooling supplier.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Gripper shell, Slide housing to see the drive.

- Pneumatic piston — Drive from 0 to 5.8 mm. Moves Piston crown, Inclined cam 1, Inclined cam 2, Inclined cam 3.
- Expand 1 — Follows Pneumatic piston × 1. Moves Follower pin 1, Cam follower 1, A slide 1, Stripper 1.
- Advance 1 — Drive from 0 to 5 mm. Moves Sector 1.
- Expand 2 — Follows Pneumatic piston × 1. Moves Follower pin 2, Cam follower 2, A slide 2, Stripper 2.
- Advance 2 — Follows Advance 1 × 1. Moves Sector 2.
- Expand 3 — Follows Pneumatic piston × 1. Moves Follower pin 3, Cam follower 3, A slide 3, Stripper 3.
- Advance 3 — Follows Advance 1 × 1. Moves Sector 3.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Pneumatic piston (mm) — 0 → 0 → 5.8 → 5.8 → 5.8 → 5.8 → 0
- Expand 1 (mm) — 0 → 0 → 5.8 → 5.8 → 5.8 → 5.8 → 0
- Advance 1 (mm) — 0 → 5 → 5 → 5 → 0 → 0 → 0
- Expand 2 (mm) — 0 → 0 → 5.8 → 5.8 → 5.8 → 5.8 → 0
- Advance 2 (mm) — 0 → 5 → 5 → 5 → 0 → 0 → 0
- Expand 3 (mm) — 0 → 0 → 5.8 → 5.8 → 5.8 → 5.8 → 0
- Advance 3 (mm) — 0 → 5 → 5 → 5 → 0 → 0 → 0
