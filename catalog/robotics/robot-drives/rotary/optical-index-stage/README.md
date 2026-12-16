# Hollow optical indexing stage

An offset stepper drives a cross-roller turntable. The open center leaves a clear path to a fixed backlight.

Index a small connector tray in 60° increments above a fixed inspection window while a robot sorts parts.

Mount on a rigid plate with a relief below the motor. Align the backlight to the through axis. Locate the nest on the table datum and home the drive before indexing. The package motor, casting and switch features are simplified. Verify relief, dowels and driver suffix against the chosen revision. Drive Stepper shaft −240 degrees for one 60 degree index. The example uses a 15-tooth pinion and a 60-tooth hollow wheel at 75 mm centers. The 4 to 1 example illustrates external gear mesh, independent of the specified motor package ratio. Hide Cross roller housing, Driven register, Output ring, Stepper stator. Internal shapes and drive layouts illustrate the operating principle only. Confirm the production design with the supplier.

## Mechanical data

- Cycle steps — 12
- Moving axes — 2
- Index spacing — 60°
- Stations — Six stops per revolution

## Installation

- Mounting flange — 130 mm square
- Base holes — 4 × Ø9 on 110 mm square
- Tool holes — 6 × M5, depth 8 mm
- Center opening — Ø62 mm

## Mechanical bill of materials

- 1 × dg130r-hollow (default) — Specify the 130 mm cross-roller table package. Add a home sensor and a nest separately.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Cross roller housing, Driven register, Output ring, Stepper stator to see the drive.

- Stepper shaft — Drive from -1440 to 0 deg. Moves Stepper rotor, Stepper spindle, Stepper pinion.
- Station angle — Follows Stepper shaft × -0.25. Moves Driven register, Output ring, Index gear, Gear pilot.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Stepper shaft (degrees) — 0 → -240 → -240 → -480 → -480 → -720 → -720 → -960 → -960 → -1200 → -1200 → -1440 → -1440
- Station angle (degrees) — 0 → 60 → 60 → 120 → 120 → 180 → 180 → 240 → 240 → 300 → 300 → 360 → 360
