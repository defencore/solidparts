# Fiber sheet cutting portal

A pair of 500 mm Festo ball screw axes carries a 1000 mm transverse axis over a replaceable slat cassette.

Reserve space for a certified enclosed commercial sheet metal cutter and check its mechanical travel against fixtures.

Follow each input through its direct coupling, screw and captive nut. Both Y slides move one bridge. The head height is fixed in this study. Travel uses the full nominal strokes. Allow homing and stopping margins before assigning usable limits. Validate loads, speed, debris protection and service clearances with the integrator. Internal bearing, nut and coupling profiles are schematic. This is a mechanical layout. Source, head and guard dimensions are allowances for an OEM package. Specify a complete enclosed system with extraction, controls, utilities and protective glazing through a qualified integrator. Only a complete enclosed system may be put into service. Glazing and optical paths are omitted for visibility. Extraction, cooling and containment require supplier sizing and acceptance. The CAD model does not verify airflow, filtration or thermal duty. Use only materials approved by the equipment supplier. The motion study is a dry travel check.

## Mechanical data

- Cycle steps — 6
- Moving axes — 5
- Working field — 1000 × 500 mm
- Independent axes — 2 · X and Y
- Process package — Fiber · sheet metal
- Transmission — ELGC · 16 mm lead
- Fume path — Under-slat pickup · 324 × 29 mm clear opening → service cassettes → external suction
- Controls cooling — Separate Rittal fan and outlet · independent of process extraction
- Process cooling — Independent external liquid loop · supply and return shown
- Left per input turn — 16 mm
- Right per input turn — 16 mm
- Cross per input turn — 16 mm
- Guide — Festo ELGC-BS-KF-80 · recirculating bearing
- Ball screw — 16 mm/rev · direct coupling

## Installation

- Base — 1740 × 1120 mm
- Rear projection — 270 mm plus duct and service clearance
- Collection outlet — Ø150 mm nominal · confirm plant connection
- Head bracket — 36 × 40 mm hole pattern · confirm with supplier
- Portal centers — 1240 mm
- Bed surface — 96 mm above pan datum
- Bridge feet — 4 × Ø6.6 on 63 × 73 mm per end

## Assembly sequence

1. Confirm the enclosure, isolation of drive components and utility space with the machine supplier.
2. Match both sills and register each Y profile with three pairs of EAHF clamps.
3. Seat the bridge plate on the two slides. Fit the X profile with its five mounting pairs.
4. Check the three servo and coupling envelopes. Inspect screw and nut travel with covers hidden.
5. Verify clearance around the cassette and proposed clamps through the rectangular cycle.
6. Check the collector shelf pattern, continuous pickup opening and vertical cassette withdrawal space.
7. Confirm the independent controls ventilation and matched cooling package with the integrator.
8. Require supplier acceptance of the closed enclosure and complete extraction train before use.

## Mechanical bill of materials

- 1 × laser-fiber-chassis (default) — Specify the complete cabinet, closed covers, rated glazing, protective controls and utility bay. Verify supplier mounting drawings.
- 1 × laser-fiber-collector (default) — Require a dedicated metal cutting collector and a matched inlet stage for the actual particulate, sparks and combustible dust risk. Include the chamber, two removable cassettes, shelf fixings, ductwork, external suction plant and flow supervision. The remote equipment is off model.
- 1 × laser-service-fan (default) — Ventilate only the isolated controls bay. Confirm cabinet heat load, available power and installation clearances.
- 1 × laser-service-vent (default) — Ventilate only the isolated controls bay. Confirm cabinet heat load, available power and installation clearances.
- 2 × laser-cooling-coupling (default) — Provide two valved panel bodies. Confirm matching inserts, fluid compatibility and circuit capacity with the thermal system supplier.
- 1 × laser-fiber-cooling (default) — Include the external recirculator, matching hose set, source connections and monitoring. The CAD model ends at the cabinet manifold. Confirm or revise the two service fittings after sizing the complete loop.
- 1 × laser-fiber-tray (default) — Specify the bed assembly with the supplier. Include edge rails and clips for the replaceable supports.
- 22 × laser-fiber-slat (default) — Use matched replacement slats across the cassette. The model shows the nominal contact envelope.
- 1 × laser-fiber-angle (default) — Machine both legs to 6 mm. Transfer the carriage pattern from the CAD model. Verify the head interface before drilling.
- 4 × socket-head-cap (m6-20) — Use the four ELGC slide threads. Insertion through the 6 mm flange is 14 mm.
- 4 × socket-head-cap (m4-12) — Confirm the four head attachment threads with the integrator.
- 1 × laser-fiber-package (default) — Obtain the matched head, source, utility and control package with the machine. This reference envelope has no internal optics.
- 2 × laser-fiber-sill (default) — Finish both rail pads together. Tap the upper pattern M5 for the profile clamps. Drill the lower wall for cabinet anchorage.
- 1 × laser-fiber-bridge (default) — Machine the two Y slide seats in one setup. Counterbore the retaining screws from above and tap the ten X profile mounting holes M5.
- 2 × laser-fiber-y-module (default) — Order two 8061502 axes. Both include the ball screw, spindle bearings, recirculating guide and slide. Coordinate the two external drives as a gantry.
- 1 × laser-fiber-x-module (default) — Order 8061505 with integral screw, spindle bearings and recirculating guide. Support the full axis on the bridge plate.
- 3 × laser-fiber-kit (default) — Order one 4824833 axial coupling kit per ELGC axis to match the unkeyed servo shaft.
- 3 × laser-fiber-motor (default) — Specify the 5242197 short body with no brake or shaft key. Confirm controller, cables and torque requirements before purchase.
- 11 × laser-fiber-clamp (default) — Provide eleven opposing pairs of blocks with the mounting screws. Use three pairs per Y profile and five on the X bridge. Confirm packaging units.
- 8 × socket-head-cap (m6-25) — Fasten each end of the bridge with four screws through the 12 mm remaining web. Insertion is 13 mm.
- 12 × socket-head-cap (m6-16) — Anchor the two sill lower walls to the tapped base pan. Confirm cabinet anchor hardware.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Guard shell, Roof frame, Door frame, Door pull, Operator panel, Status display, Filter chamber, Service lid, Lid grip, Service bay, Liquid bay partition, Left Floating housing, Left Fixed housing, Left Bearing way 1, Left Bearing way 2, Left Slide, Left Coupling housing, Left Motor plate, Right Floating housing, Right Fixed housing, Right Bearing way 1, Right Bearing way 2, Right Slide, Right Coupling housing, Right Motor plate, Cross Floating housing, Cross Fixed housing, Cross Bearing way 1, Cross Bearing way 2, Cross Slide, Cross Coupling housing, Cross Motor plate to see the drive.

- Gantry traverse — Follows Left screw input × 0.044444444. Moves Left Ball nut, Left Slide, Right Ball nut, Right Slide, Bridge plate, Cross Profile, Cross Floating housing, Cross Floating bearing, Cross Fixed housing, Cross Fixed bearing, Cross Bearing way 1, Cross Bearing way 2, Cross Coupling housing, Cross Motor plate, Cross Servo flange, Cross Servo, Cross Service connector, Cross Hold down 1 -1, Cross Hold down 1 1, Cross Hold down 2 -1, Cross Hold down 2 1, Cross Hold down 3 -1, Cross Hold down 3 1, Cross Hold down 4 -1, Cross Hold down 4 1, Cross Hold down 5 -1, Cross Hold down 5 1.
- Head carriage — Follows Cross screw input × 0.044444444. Moves Cross Ball nut, Cross Slide, Head bracket, Head body, Upper cartridge, Service union, Process monitor, Lower collar, Tool tip.
- Left screw input — Drive from -5625 to 5625 deg. Moves Left Leadscrew, Left Rotation mark, Left Coupling, Left Servo shaft.
- Right screw input — Follows Left screw input × 1. Moves Right Leadscrew, Right Rotation mark, Right Coupling, Right Servo shaft.
- Cross screw input — Drive from -11250 to 11250 deg. Moves Cross Leadscrew, Cross Rotation mark, Cross Coupling, Cross Servo shaft.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Gantry traverse (mm) — 0 → -250 → -250 → 250 → 250 → -250 → 0
- Head carriage (mm) — 0 → -500 → 500 → 500 → -500 → -500 → 0
- Left screw input (degrees) — 0 → -5625 → -5625 → 5625 → 5625 → -5625 → 0
- Right screw input (degrees) — 0 → -5625 → -5625 → 5625 → 5625 → -5625 → 0
- Cross screw input (degrees) — 0 → -11250 → 11250 → 11250 → -11250 → -11250 → 0
