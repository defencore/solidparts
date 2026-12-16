# Diode wood engraving portal

Two synchronized side drives carry the transverse belt axis. The replaceable diode head moves over a stationary ventilated tray.

Lay out a compact enclosed wood engraver or cutter for signs and thin craft stock.

The pair of side motors shares one Y coordinate. Drive the X input to move the head along the crossbeam. The flexible belt path is stationary in CAD. This is a mechanical layout. Source, head and guard dimensions are allowances for an OEM package. Specify a complete enclosed system with extraction, controls, utilities and protective glazing through a qualified integrator. Only a complete enclosed system may be put into service. Glazing and optical paths are omitted for visibility. Extraction, cooling and containment require supplier sizing and acceptance. The CAD model does not verify airflow, filtration or thermal duty. Use only materials approved by the equipment supplier. The motion study is a dry travel check.

## Mechanical data

- Cycle steps — 6
- Moving axes — 8
- Working field — 340 × 300 mm
- Independent axes — 2 · X and Y
- Process package — Diode · wood
- Transmission — Three coupled belt modules
- Fume path — Rear capture collar · Ø100 mm → service cassettes → external suction
- Controls cooling — Separate Rittal fan and outlet · independent of process extraction
- Head cooling — Integrated OEM air cooling · confirm thermal rating
- Belt model — Fixed belt path, moving clamps and indexed pulleys
- Left per input turn — 90 mm
- Linear guide — LC40 recirculating ball carriage
- Belt travel — 90 mm/rev
- Motor — NMS23-E08P1T3A · encoder
- Motor kit — AC183 coupling · AP187 sensor bracket
- Right per input turn — 90 mm
- Cross per input turn — 90 mm

## Installation

- Base — 910 × 760 mm
- Rear projection — 270 mm plus duct and service clearance
- Collection outlet — Ø100 mm nominal · confirm plant connection
- LC40 saddle — 6 × M4 on 25 mm grid · 8 mm deep
- Rail base — 8 mm T-slots · 40 mm centers
- Head bracket — 36 × 40 mm hole pattern · confirm with supplier
- Y centers — 484 mm
- Tray center — X 0 · Y −104 mm
- Head travel — X ±170 mm · Y −175 to +125 mm relative to home

## Assembly sequence

1. Match the heights of the two machined risers and register their centerlines on the base.
2. Mount the Y pair and square the X bridge using the gantry hardware.
3. Check that the angle carrier and simulated head clear the stationary tray at every corner.
4. Reserve the rear utility space and agree the final mounting drawing with the integrator.
5. Check the collector shelf pattern, continuous pickup opening and vertical cassette withdrawal space.
6. Confirm the independent controls ventilation and matched cooling package with the integrator.
7. Require supplier acceptance of the closed enclosure and complete extraction train before use.

## Mechanical bill of materials

- 1 × laser-diode-chassis (default) — Specify the complete cabinet, closed covers, rated glazing, protective controls and utility bay. Verify supplier mounting drawings.
- 1 × laser-diode-collector (default) — Specify the remote extractor and its particle and gas stages for the approved materials. Confirm media compatibility with the supplier. Include the chamber, two removable cassettes, shelf fixings, ductwork, external suction plant and flow supervision. The remote equipment is off model.
- 1 × laser-service-fan (default) — Ventilate only the isolated controls bay. Confirm cabinet heat load, available power and installation clearances.
- 1 × laser-service-vent (default) — Ventilate only the isolated controls bay. Confirm cabinet heat load, available power and installation clearances.
- 1 × laser-diode-deck (default) — Use a replaceable bed approved for the selected material, including the mounting clips and debris tray. The grid is simplified.
- 1 × laser-diode-angle (default) — Machine both legs to 6 mm. Transfer the carriage pattern from the CAD model. Verify the head interface before drilling.
- 8 × socket-head-cap (m4-12) — Four per carriage through the top flange. Use the remaining four at the head interface.
- 1 × laser-diode-package (default) — Obtain the matched head, source, utility and control package with the machine. This reference envelope has no internal optics.
- 2 × laser-diode-riser (default) — Face both risers as a pair. Drill the six holes through each wall. Place the channel slots on the 40 mm transverse spacing.
- 2 × laser-diode-foot (default) — Recess the M4 heads from above and M6 heads from below.
- 3 × Zaber LC40B0500-KM02 (default) — Order three 500 mm KM02 kits. Each contains a recirculating guide, synchronized belt drive, NMS23 motor and coupling. Orient both Y motors outboard.
- 32 × socket-head-cap (m6-16) — Lower walls to base, six screws per rail. Retain with the cabinet hardware. Use six per side rail through the riser and four from below each bridge foot into the crossbeam.
- 8 × socket-head-cap (m4-10) — Secure the bridge feet to the Y carriages through the upper recesses.
- 20 × 80/20 3931 · M6 × 1 · 40 Series (s6-8-14p5-1p6-8p6-5-2p3) — Use 3931 drop-in nuts in the lower channels. Confirm nut rotation and end clearance against the actual slots.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Guard shell, Roof frame, Door frame, Door pull, Operator panel, Status display, Filter chamber, Service lid, Lid grip, Service bay, Left Channel, Left Drive housing, Left Return housing, Right Channel, Right Drive housing, Right Return housing, Cross Channel, Cross Drive housing, Cross Return housing to see the drive.

- Gantry traverse — Follows Left pulley rotation × 0.25. Moves Left Carriage 1, Left Belt clamp 1, Left foot, Right Carriage 1, Right Belt clamp 1, Right foot, Cross Channel, Cross Way 1, Cross Way 2, Cross Drive housing, Cross Drive wrap, Cross Drive strand, Cross Return housing, Cross Return wrap, Cross Return strand, Cross Motor, Cross Encoder, Cross Connector.
- Head carriage — Follows Cross pulley rotation × 0.25. Moves Cross Carriage 1, Cross Belt clamp 1, Head bracket, Head body, Fan housing, Lower collar, Tool tip.
- Left pulley rotation — Drive from -700 to 500 deg. Moves Left Pulley axle, Left Pulley, Left Pulley hub, Left Pulley index.
- Left idler rotation — Follows Left pulley rotation × 1. Moves Left Idler axle, Left Idler, Left Idler hub, Left Idler index.
- Right pulley rotation — Follows Left pulley rotation × 1. Moves Right Pulley axle, Right Pulley, Right Pulley hub, Right Pulley index.
- Right idler rotation — Follows Left pulley rotation × 1. Moves Right Idler axle, Right Idler, Right Idler hub, Right Idler index.
- Cross pulley rotation — Drive from -680 to 680 deg. Moves Cross Pulley axle, Cross Pulley, Cross Pulley hub, Cross Pulley index.
- Cross idler rotation — Follows Cross pulley rotation × 1. Moves Cross Idler axle, Cross Idler, Cross Idler hub, Cross Idler index.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Gantry traverse (mm) — 0 → -175 → -175 → 125 → 125 → -175 → 0
- Head carriage (mm) — 0 → -170 → 170 → 170 → -170 → -170 → 0
- Left pulley rotation (degrees) — 0 → -700 → -700 → 500 → 500 → -700 → 0
- Left idler rotation (degrees) — 0 → -700 → -700 → 500 → 500 → -700 → 0
- Right pulley rotation (degrees) — 0 → -700 → -700 → 500 → 500 → -700 → 0
- Right idler rotation (degrees) — 0 → -700 → -700 → 500 → 500 → -700 → 0
- Cross pulley rotation (degrees) — 0 → -680 → 680 → 680 → -680 → -680 → 0
- Cross idler rotation (degrees) — 0 → -680 → 680 → 680 → -680 → -680 → 0
