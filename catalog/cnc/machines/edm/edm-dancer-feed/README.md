# Wire EDM feed with a load roller

A torque-controlled supply spindle feeds a grooved measuring roller, two perpendicular banks of five straightening rolls and paired diamond guides. A powered nip draws the wire into a separate take-up reel.

Integrate the short-run wire path and tension sensor with a separate work stage.

Turn the capstan to drive the entire wire path. The passive lower U-turn transfers the upward force of both wire legs to a fixed measuring pin. A separate controller must trim the braking torque on the supply motor from this reading.

## Mechanical data

- Cycle steps — 6
- Moving axes — 16
- Transport — 100.53 mm per capstan turn at 16 mm wire centre radius
- Wire — Ø0.25 mm brass, 91 mm between diamond land centres
- Load roller — 180° wrap on Ø50 pitch. Two 132 mm wire spans, centred at X−100 and X−50 mm.
- Straightener — 5 + 5 grooved rolls, 12 mm pitch, 0.25 mm eccentric adjustment
- Nip — Ø31.75 drive wheel and Ø23.75 compliant wheel on 28 mm centres at first contact
- Reels — K100 with a 12 mm winding channel at Y0 and a 40 mm nominal radius

## Installation

- Wire datum — X0 Y0, land centres at Z170 and Z261 mm. Retainer faces at Z173 and Z258 mm.
- Spine — Three M6 holes at X −185, −90 and 35 mm on Y58, bottom face Z3
- Wire model — Steady transport at centred take-off, 40 mm pack radii and neutral straightening rolls. The two U-turns have full half-circle contact and no variable spans.
- Force calibration — Tare the unloaded measuring roller. With vertical legs and low bearing drag the mean line tension is half the net upward force. Check the actual tension at the dies independently because the rolls add drag.
- Reel correction — For each reel subtract the filtered range in mm from the calibrated 62 mm standoff. Average over a revolution and check both sensor beams clear the inserted cheeks.
- Feed law — Set line speed with the draw wheel. The nominal speed of each reel in rad/s is line speed in mm/s divided by its measured pack radius in mm.
- Tension loop — Use a torque-capable spindle drive. At steady speed initial resisting torque in N·m equals measured radius in metres times the target tension in N. Reduce braking on high tension. Limit take-up torque independently to avoid pulling through the nip.
- Limits — The linked CAD ratios represent one operating point. External controls, regenerative braking, tension feedback and winding distribution require physical validation. Monitor the narrow take-up pack and stop before piling or flange contact.

## Assembly sequence

1. Secure the spine to a flat base with space behind for the reel and capstan units.
2. Fit two 688ZZ bearings per drive and per free roller. Mount each motor on four spacers and align the couplings.
3. Fit the removable K100 winding cheeks. Check face runout and calibrate both radius heads before transferring a short winding onto the supply core.
4. Mount the load pin with its sensitivity axis vertical. Route the shielded lead out the rear. Measure unloaded zero and calibrate the roller against a known radial load.
5. Insert the stepped sleeves with their recesses facing the cut. Seat the matched dies, fit the two-pin retainers and centre both apertures with the opposed screw pairs.
6. Route wire down the left eye, under the measuring roller, up the right eye and over the return wheel. Confirm both runs seat in the centre grooves.
7. Thread both roll banks at neutral. On a sample adjust the alternating offsets in each plane, reducing the bend toward the exit. Check residual curvature before locking.
8. Pass the wire through both dies and the nip. Set eccentric pressure for traction without flattening. Check 100.53 mm travel per turn and inspect the strand for marks.
9. Compare half the tared load signal with a strand gauge near the cutting guides. Check the radius correction, torque limits and wire break response before commissioning.

## Mechanical bill of materials

- 1 × edm-nip-eccentric (default) — Set the Ø8 stud at the leftmost eccentric position for zero squeeze. Rotate to bring the compliant roller towards the capstan. Check traction and wire roundness before locking.
- 1 × edm-spine (default) — Mill the 225 × 140 open throat and line-bore the spindle seats.
- 2 × edm-die-arm (default) — Machine as a matched pair. Align the cartridge bores to the nip tangent.
- 2 × edm-guide (default) — Request a matched pair of polished dies. Agree bore tolerance, edge radii and runout with the die supplier against measured wire diameter before machining the sleeves.
- 2 × edm-guide-sleeve (default) — Finish the die recess and outer pilot in one setup. Lap the face to the measured insert thickness. Check seating and free wire passage after tightening.
- 2 × edm-guide-adapter (default) — Bore the pilot to the matched sleeve and tap for the flush retainer. Reverse the lower adapter.
- 2 × edm-die-retainer (default) — Fit the flat face toward the die and the two blind pin holes toward the jet. Check that the die sits flat.
- 13 × edm-guide-trim (default) — Use eight opposed adjusters at the dies, four radial locks at the spool collars and one on the capstan shaft flat.
- 8 × socket-head-cap (m5-25) — Attach both matched guide arms and the load pin support through the spine.
- 3 × STEPPERONLINE 17HS15-1504S-X1 (s42p3-40-31-22-2-4p5-5-24-15-0p5-0) — One pull motor and two controlled reel drives. Allow the 40 mm maximum housing length and check both reel torques.
- 3 × edm-disc-coupling (default) — Connect each Ø5 motor shaft to the Ø8 bearing journal. Confirm hub insertion before tightening.
- 12 × edm-drive-spacer (default) — Face twelve spacers to matching lengths for three four-post mounts.
- 12 × edm-drive-screw (default) — Seat in the 5 mm deep front counterbores and pass through the stand-offs into the motor face.
- 12 × edm-shielded-bearing (default) — Use a pair in each free roller and a pair in each of three drive seats. The open 688 has a different width.
- 2 × edm-pack-front (default) — Fit over a removable-flange Ø63 barrel. Stack 41, 4, 12 clear, 4 and 19 mm front to back. Break sharp edges toward wire.
- 2 × edm-pack-rear (default) — Fit over a removable-flange Ø63 barrel. Stack 41, 4, 12 clear, 4 and 19 mm front to back. Break sharp edges toward wire.
- 4 × edm-pack-cheek (default) — Fit over a removable-flange Ø63 barrel. Stack 41, 4, 12 clear, 4 and 19 mm front to back. Break sharp edges toward wire.
- 1 × edm-wire-k100 (default) — Order Ø0.25 mm brass wire on a 5 kg P5 delivery spool. Transfer a partial winding onto the K100 before installation.
- 2 × edm-reel-arbor (default) — Turn the bearing journal and fit removable end stops to retain each spool.
- 4 × edm-reel-clamp (default) — Square both faces to the Ø16 bore. Locate the spool between paired collars and secure with radial M4 screws.
- 2 × edm-empty-k100 (default) — Specify removable-flange K100 reels for supply and collection. Confirm disassembly and barrel diameter before ordering the spacer set.
- 2 × edm-pack-sensor (default) — Use separate sensor channels. Calibrate each optical origin against an empty core and check return quality on the actual wire.
- 2 × edm-range-rail (default) — Mount the insulated board on the inner face. Route the sensor lead behind the web and leave the winding path clear.
- 4 × edm-range-screw (default) — Secure each sensor support with two screws through the rear web.
- 1 × edm-dancer (default) — Register the pin with its measuring direction vertical. Clamp the mount to the spine and route the signal through the rear clearance.
- 1 × edm-dancer-axle (default) — Request a calibrated cantilever load pin and matched bridge amplifier. Confirm bending span, deflection, thermal drift and mechanical overload limit.
- 1 × edm-pin-spacer (default) — Match the axial separation of the two inner races and confirm free rotation after tightening.
- 2 × socket-head-cap (m3-12) — Secure the sensor flange on the 24 mm pitch.
- 1 × socket-head-cap (m5-10) — Retain the measuring roller by the inner rings only.
- 1 × edm-pin-washer (default) — Seat against the front inner race without touching the roller hub.
- 1 × edm-feed-roller (default) — Secure the roller to the drive journal.
- 1 × edm-nip-roller (default) — Fit a pair of 688ZZ bearings and adjust the stud position for nip preload.
- 2 × edm-return-pulley (default) — Match the guide and dancer wheels. Seat two shielded bearings in each pulley.
- 1 × edm-axle (default) — Align the milled flat to the capstan lock screw and leave 11 mm inside the coupling.
- 2 × edm-stud (default) — Turn two stepped idler pins. Thread the rear 9 mm M8 to locate each stud through the clearance hole.
- 2 × ISO 4032 M8 (m8) — Lock each adjustable stud against the spine.
- 1 × edm-roll-block-y (default) — Drill the staggered eccentric seats. Start with each journal outboard of its socket. Clock inward for the required bend and retain after proving the setting.
- 1 × edm-roll-block-x (default) — Drill the staggered eccentric seats. Start with each journal outboard of its socket. Clock inward for the required bend and retain after proving the setting.
- 10 × edm-straightening-roll (default) — Grind and polish the groove and round both entry edges. Install one 693ZZ in each roll.
- 10 × edm-roll-stud (default) — Turn the Ø3 journal 0.25 mm off the shank axis. Fit the bearing and swage the exposed end to form the retaining head.
- 10 × edm-roll-bearing (default) — Fit one shielded bearing to each grooved wheel. Clamp the inner ring only.
- 4 × socket-head-cap (m4-25) — Bolt the two straightener blocks through the spine.
- 2 × socket-head-cap (m3-25) — Fix the wire fairlead plate through the spine.
- 2 × edm-fairlead (default) — Polish both flares through the throat. Secure at the measured pitch without edge loading.
- 1 × edm-fairlead-plate (default) — Bore at the two wire tangents and secure the rear edge to the spine.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Upper guide sleeve, Upper die retainer, Upper guide cartridge, Lower guide sleeve, Lower die retainer, Lower guide cartridge, Supply front flange, Return front flange to see the drive.

- Capstan drive — Drive from 0 to 360 deg. Moves Pull motor shaft, Pull coupling, Capstan axle, Capstan roller, Capstan lock screw.
- Pressure wheel — Follows Capstan drive × 1.3333333. Moves Pinch roller, Pinch bearing 1, Pinch bearing 2.
- Take-up spindle — Follows Capstan drive × 0.4. Moves Return motor shaft, Return coupling, Return arbor, Return collar, Return face clamp, Return face clamp screw, Return collar screw, Return core, Return winding, Return front pack spacer, Return rear pack spacer, Return front pack cheek, Return rear pack cheek, Return rear flange, Return front flange.
- Head return pulley — Follows Capstan drive × 0.64. Moves Guide roller, Guide bearing 1, Guide bearing 2, Guide hub, Guide outer cheek, Guide inner cheek.
- Braked pay-off spindle — Follows Capstan drive × 0.4. Moves Supply motor shaft, Supply coupling, Supply arbor, Supply collar, Supply face clamp, Supply face clamp screw, Supply collar screw, Supply core, Supply winding, Supply front pack spacer, Supply rear pack spacer, Supply front pack cheek, Supply rear pack cheek, Supply rear flange, Supply front flange.
- Load measuring roller — Follows Capstan drive × -0.64. Moves Dancer roller, Dancer bearing 1, Dancer bearing 2, Dancer hub, Dancer outer cheek, Dancer inner cheek.
- Y roll 1 spin — Follows Capstan drive × 2.6666667. Moves Y roll 1 bearing, Y roll 1.
- Y roll 2 spin — Follows Capstan drive × -2.6666667. Moves Y roll 2 bearing, Y roll 2.
- Y roll 3 spin — Follows Capstan drive × 2.6666667. Moves Y roll 3 bearing, Y roll 3.
- Y roll 4 spin — Follows Capstan drive × -2.6666667. Moves Y roll 4 bearing, Y roll 4.
- Y roll 5 spin — Follows Capstan drive × 2.6666667. Moves Y roll 5 bearing, Y roll 5.
- X roll 1 spin — Follows Capstan drive × -2.6666667. Moves X roll 1 bearing, X roll 1.
- X roll 2 spin — Follows Capstan drive × 2.6666667. Moves X roll 2 bearing, X roll 2.
- X roll 3 spin — Follows Capstan drive × -2.6666667. Moves X roll 3 bearing, X roll 3.
- X roll 4 spin — Follows Capstan drive × 2.6666667. Moves X roll 4 bearing, X roll 4.
- X roll 5 spin — Follows Capstan drive × -2.6666667. Moves X roll 5 bearing, X roll 5.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Capstan drive (degrees) — 0 → 60 → 120 → 180 → 240 → 300 → 360
- Pressure wheel (degrees) — 0 → 80 → 160 → 240 → 320 → 400 → 480
- Take-up spindle (degrees) — 0 → 24 → 48 → 72 → 96 → 120 → 144
- Head return pulley (degrees) — 0 → 38.4 → 76.8 → 115.2 → 153.6 → 192 → 230.4
- Braked pay-off spindle (degrees) — 0 → 24 → 48 → 72 → 96 → 120 → 144
- Load measuring roller (degrees) — -0 → -38.4 → -76.8 → -115.2 → -153.6 → -192 → -230.4
- Y roll 1 spin (degrees) — 0 → 160 → 320 → 480 → 640 → 800 → 960
- Y roll 2 spin (degrees) — -0 → -160 → -320 → -480 → -640 → -800 → -960
- Y roll 3 spin (degrees) — 0 → 160 → 320 → 480 → 640 → 800 → 960
- Y roll 4 spin (degrees) — -0 → -160 → -320 → -480 → -640 → -800 → -960
- Y roll 5 spin (degrees) — 0 → 160 → 320 → 480 → 640 → 800 → 960
- X roll 1 spin (degrees) — -0 → -160 → -320 → -480 → -640 → -800 → -960
- X roll 2 spin (degrees) — 0 → 160 → 320 → 480 → 640 → 800 → 960
- X roll 3 spin (degrees) — -0 → -160 → -320 → -480 → -640 → -800 → -960
- X roll 4 spin (degrees) — 0 → 160 → 320 → 480 → 640 → 800 → 960
- X roll 5 spin (degrees) — -0 → -160 → -320 → -480 → -640 → -800 → -960
