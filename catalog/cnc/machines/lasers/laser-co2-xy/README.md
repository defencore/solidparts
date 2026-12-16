# CO₂ acrylic and wood XY station

A fixed bridge carries the X optics carriage. A pair of synchronized Y modules moves the entire work tray beneath it.

Size an enclosed two-axis station for laser-compatible PMMA or wood. Exclude PVC and unidentified plastics.

Positive work coordinates correspond to opposite table travel. The crosshead rides two saddles on one belt. Beam delivery is part of the OEM package. This is a mechanical layout. Source, head and guard dimensions are allowances for an OEM package. Specify a complete enclosed system with extraction, controls, utilities and protective glazing through a qualified integrator. Only a complete enclosed system may be put into service. Glazing and optical paths are omitted for visibility. Extraction, cooling and containment require supplier sizing and acceptance. The CAD model does not verify airflow, filtration or thermal duty. Use only materials approved by the equipment supplier. The motion study is a dry travel check.

## Mechanical data

- Cycle steps — 6
- Moving axes — 8
- Working field — 600 × 400 mm
- Independent axes — 2 · X and Y
- Process package — CO₂ · compatible acrylic and wood
- Transmission — Moving bed and crossbeam belts
- Fume path — Rear capture collar · Ø125 mm → service cassettes → external suction
- Controls cooling — Separate Rittal fan and outlet · independent of process extraction
- Process cooling — Independent external liquid loop · supply and return shown
- Belt model — Fixed belt path, moving clamps and indexed pulleys
- Port per input turn — 90 mm
- Linear guide — LC40 recirculating ball carriage
- Belt travel — 90 mm/rev
- Motor — NMS23-E08P1T3A · encoder
- Motor kit — AC183 coupling · AP187 sensor bracket
- Starboard per input turn — 90 mm
- Cross per input turn — 90 mm

## Installation

- Base — 1040 × 990 mm
- Rear projection — 270 mm plus duct and service clearance
- Collection outlet — Ø125 mm nominal · confirm plant connection
- LC40 saddle — 6 × M4 on 25 mm grid · 8 mm deep
- Rail base — 8 mm T-slots · 40 mm centers
- Head bracket — 36 × 40 mm hole pattern · confirm with supplier
- X support centers — 750 mm
- Y support centers — 490 mm
- Work surface — 108.7 mm above pan datum

## Assembly sequence

1. Fit and indicate the two Y ways on the packing bars. Mount the plate with flush socket heads.
2. Register the posts outside the swept tray and fit the two-saddle bridge above it.
3. Check the four relative corners with the template head. The table moves opposite to the work coordinates.
4. Submit the final interface and tray mass to the enclosure and motion system suppliers.
5. Check the collector shelf pattern, continuous pickup opening and vertical cassette withdrawal space.
6. Confirm the independent controls ventilation and matched cooling package with the integrator.
7. Require supplier acceptance of the closed enclosure and complete extraction train before use.

## Mechanical bill of materials

- 1 × laser-co2-chassis (default) — Specify the complete cabinet, closed covers, rated glazing, protective controls and utility bay. Verify supplier mounting drawings.
- 1 × laser-co2-collector (default) — Specify the remote extractor and its particle and gas stages for the approved materials. Confirm media compatibility with the supplier. Include the chamber, two removable cassettes, shelf fixings, ductwork, external suction plant and flow supervision. The remote equipment is off model.
- 1 × laser-service-fan (default) — Ventilate only the isolated controls bay. Confirm cabinet heat load, available power and installation clearances.
- 1 × laser-service-vent (default) — Ventilate only the isolated controls bay. Confirm cabinet heat load, available power and installation clearances.
- 2 × laser-cooling-coupling (default) — Provide two valved panel bodies. Confirm matching inserts, fluid compatibility and circuit capacity with the thermal system supplier.
- 1 × laser-co2-cooling (default) — Include the external recirculator, matching hose set, source connections and monitoring. The CAD model ends at the cabinet manifold. Confirm or revise the two service fittings after sizing the complete loop.
- 1 × laser-co2-deck (default) — Use a replaceable bed approved for the selected material, including the mounting clips and debris tray. The grid is simplified.
- 1 × laser-co2-angle (default) — Machine both legs to 6 mm. Transfer the carriage pattern from the CAD model. Verify the head interface before drilling.
- 12 × socket-head-cap (m4-12) — Four per carriage through the top flange. Use the remaining four at the head interface.
- 1 × laser-co2-package (default) — Obtain the matched head, source, utility and control package with the machine. This reference envelope has no internal optics.
- 2 × Zaber LC40B0500-KM02 (default) — Order two 500 mm LC40B axes with the KM02 motor kit. Allocate 400 mm of synchronized movement to the table.
- 1 × Zaber LC40B0750-N2-KM02 (default) — One powered saddle and one free saddle. The rigid bracket sets 100 mm centers, leaving 650 mm travel for a 600 mm field.
- 12 × socket-head-cap (m6-30) — Six per Y rail through the 6 mm pan and 14 mm packing bars.
- 8 × socket-head-cap (m6-25) — Four from inside each post through its 15 mm upper pad.
- 20 × 80/20 3931 · M6 × 1 · 40 Series (s6-8-14p5-1p6-8p6-5-2p3) — Insert six 3931 drop-in nuts into each Y rail and eight into the bridge base T-slots.
- 2 × laser-co2-plinth (default) — Finish both bars to equal thickness. Drill each for the two LC40 mounting channels.
- 2 × laser-co2-post (default) — Pocket each upright from below. Leave the 15 mm upper pad and maintain the 40 mm cross-slot spacing. Vendor base anchors are omitted.
- 1 × laser-co2-table (default) — Drill the two saddle patterns and recess the screw heads flush. Check the supported mass including the workpiece.
- 8 × socket-head-cap (m4-10) — Eight counterbored seats for the Y saddle pair. Use the factory T-slot hardware on the bridge.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Guard shell, Roof frame, Door frame, Door pull, Operator panel, Status display, Filter chamber, Service lid, Lid grip, Service bay, Liquid bay partition, Port Channel, Port Drive housing, Port Return housing, Starboard Channel, Starboard Drive housing, Starboard Return housing, Cross Channel, Cross Drive housing, Cross Return housing to see the drive.

- Table traverse — Follows Port pulley rotation × 0.25. Moves Port Carriage 1, Port Belt clamp 1, Starboard Carriage 1, Starboard Belt clamp 1, Table plate, Vacuum tray, Grid cartridge.
- Head carriage — Follows Cross pulley rotation × 0.25. Moves Cross Carriage 1, Cross Belt clamp 1, Cross Carriage 2, Head bracket, Head body, Upper cartridge, Service union, Lower collar, Tool tip.
- Port pulley rotation — Drive from -800 to 800 deg. Moves Port Pulley axle, Port Pulley, Port Pulley hub, Port Pulley index.
- Port idler rotation — Follows Port pulley rotation × 1. Moves Port Idler axle, Port Idler, Port Idler hub, Port Idler index.
- Starboard pulley rotation — Follows Port pulley rotation × 1. Moves Starboard Pulley axle, Starboard Pulley, Starboard Pulley hub, Starboard Pulley index.
- Starboard idler rotation — Follows Port pulley rotation × 1. Moves Starboard Idler axle, Starboard Idler, Starboard Idler hub, Starboard Idler index.
- Cross pulley rotation — Drive from -1200 to 1200 deg. Moves Cross Pulley axle, Cross Pulley, Cross Pulley hub, Cross Pulley index.
- Cross idler rotation — Follows Cross pulley rotation × 1. Moves Cross Idler axle, Cross Idler, Cross Idler hub, Cross Idler index.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Table traverse (mm) — 0 → 200 → 200 → -200 → -200 → 200 → 0
- Head carriage (mm) — 0 → -300 → 300 → 300 → -300 → -300 → 0
- Port pulley rotation (degrees) — 0 → 800 → 800 → -800 → -800 → 800 → 0
- Port idler rotation (degrees) — 0 → 800 → 800 → -800 → -800 → 800 → 0
- Starboard pulley rotation (degrees) — 0 → 800 → 800 → -800 → -800 → 800 → 0
- Starboard idler rotation (degrees) — 0 → 800 → 800 → -800 → -800 → 800 → 0
- Cross pulley rotation (degrees) — 0 → -1200 → 1200 → 1200 → -1200 → -1200 → 0
- Cross idler rotation (degrees) — 0 → -1200 → 1200 → 1200 → -1200 → -1200 → 0
