# XY wire EDM with measured pay-off tension

A pair of screw slides moves an open fixture around a stationary vertical wire. A torque-controlled supply spindle feeds a grooved measuring roller, two perpendicular banks of five straightening rolls and paired diamond guides. A powered nip draws the wire into a separate take-up reel.

Check travel and workholding for small conductive coupons.

Turn the capstan to drive the entire wire path. The passive lower U-turn transfers the upward force of both wire legs to a fixed measuring pin. A separate controller must trim the braking torque on the supply motor from this reading. The pump turns independently of wire transport. Use the capstan control to inspect the wire train. Pump rotation demonstrates the mechanical drive. Flow, gap voltage, debris removal, wire bow and surface finish require physical tests.

## Mechanical data

- Cycle steps — 6
- Moving axes — 22
- Transport — 100.53 mm per capstan turn at 16 mm wire centre radius
- Wire — Ø0.25 mm brass, 91 mm between diamond land centres
- Load roller — 180° wrap on Ø50 pitch. Two 132 mm wire spans, centred at X−100 and X−50 mm.
- Straightener — 5 + 5 grooved rolls, 12 mm pitch, 0.25 mm eccentric adjustment
- Nip — Ø31.75 drive wheel and Ø23.75 compliant wheel on 28 mm centres at first contact
- Reels — K100 with a 12 mm winding channel at Y0 and a 40 mm nominal radius
- Y per input turn — 1.27 mm
- X per input turn — 1.27 mm
- Sample path — 50 × 36 mm rectangle with lead-in and return
- XY stage travel — 75 mm per axis, motion limited here to X ±25 and Y ±18 mm
- Window — 92 × 80 mm, lower guide ends 5 mm beneath fixture
- Screw lead — 1.27 mm per revolution on each stage
- Flushing — Stationary opposed jets at Z177 and Z206. Fixture top Z194. Allow clearance for clamps and a thin coupon.
- Return — Vented Ø20 gravity drain → settling weir → screened pickup
- Main circuit — Pump → 1 µm nominal sediment element → upper and lower jets
- Side circuit — Filtered tee → controlled mixed bed → clean chamber → EC and temperature check

## Installation

- Wire datum — X0 Y0, land centres at Z170 and Z261 mm. Retainer faces at Z173 and Z258 mm.
- Spine — Three M6 holes at X −185, −90 and 35 mm on Y58, bottom face Z3
- Wire model — Steady transport at centred take-off, 40 mm pack radii and neutral straightening rolls. The two U-turns have full half-circle contact and no variable spans.
- Force calibration — Tare the unloaded measuring roller. With vertical legs and low bearing drag the mean line tension is half the net upward force. Check the actual tension at the dies independently because the rolls add drag.
- Reel correction — For each reel subtract the filtered range in mm from the calibrated 62 mm standoff. Average over a revolution and check both sensor beams clear the inserted cheeks.
- Feed law — Set line speed with the draw wheel. The nominal speed of each reel in rad/s is line speed in mm/s divided by its measured pack radius in mm.
- Tension loop — Use a torque-capable spindle drive. At steady speed initial resisting torque in N·m equals measured radius in metres times the target tension in N. Reduce braking on high tension. Limit take-up torque independently to avoid pulling through the nip.
- Limits — The linked CAD ratios represent one operating point. External controls, regenerative braking, tension feedback and winding distribution require physical validation. Monitor the narrow take-up pack and stop before piling or flange contact.
- Mount — Four Ø9 holes on a 555 × 280 mm rectangle
- Stack — Y at X150 Y0, Z3 mm. X stage starts at Z48.5 mm.
- Workholding — Check overhung load, fixture deflection and clamp clearance before sizing the axes.
- Process equipment — Fit a matched EDM generator, isolating contacts, guarded wet cell and motion controller with gap feedback. Confirm materials and seals before wet testing.
- Wet zone — Jet flushing with gravity drainage. Keep the X/Y stack dry with fitted splash screens, seals and a machine enclosure.

## Assembly sequence

1. Locate the spine and Y axis on the base. Stack X at right angles and centre both saddles.
2. Bolt the riser to X through its deep counterbores and align the window centre to the wire.
3. Fit two 688ZZ bearings per drive and per free roller. Mount each motor on four spacers and align the couplings.
4. Fit the removable K100 winding cheeks. Check face runout and calibrate both radius heads before transferring a short winding onto the supply core.
5. Mount the load pin with its sensitivity axis vertical. Route the shielded lead out the rear. Measure unloaded zero and calibrate the roller against a known radial load.
6. Insert the stepped sleeves with their recesses facing the cut. Seat the matched dies, fit the two-pin retainers and centre both apertures with the opposed screw pairs.
7. Route wire down the left eye, under the measuring roller, up the right eye and over the return wheel. Confirm both runs seat in the centre grooves.
8. Thread both roll banks at neutral. On a sample adjust the alternating offsets in each plane, reducing the bend toward the exit. Check residual curvature before locking.
9. Pass the wire through both dies and the nip. Set eccentric pressure for traction without flattening. Check 100.53 mm travel per turn and inspect the strand for marks.
10. Compare half the tared load signal with a strand gauge near the cutting guides. Check the radius correction, torque limits and wire break response before commissioning.
11. Isolate the wet zone from the slides and contacts. Route the open drain to the settling chamber and check overflow containment.
12. Fit the strainer and both cartridges. Connect the sediment outlet to the nozzle tee and the metered resin leg to the clean side.
13. With process energy isolated, leak-test the circuit. Measure both nozzle flows, filter pressure drop, return capacity, conductivity, temperature and low-level trips.
14. Commission with the machine integrator. Use measured tension and gap feedback. Inhibit discharge on feed loss, wire break, poor flushing or dielectric alarms. Inspect a test cut before accepting a finish.

## Mechanical bill of materials

- 1 × edm-nip-eccentric (default) — Set the Ø8 stud at the leftmost eccentric position for zero squeeze. Rotate to bring the compliant roller towards the capstan. Check traction and wire roundness before locking.
- 1 × edm-spine (default) — Mill the 225 × 140 open throat and line-bore the spindle seats.
- 1 × edm-die-arm (default) — Machine as a matched pair. Align the cartridge bores to the nip tangent.
- 1 × edm-pan-arm (default) — Keep the guide datum aligned with the upper arm. Add two M4 pan fixing holes on top.
- 2 × edm-guide (default) — Request a matched pair of polished dies. Agree bore tolerance, edge radii and runout with the die supplier against measured wire diameter before machining the sleeves.
- 2 × edm-guide-sleeve (default) — Finish the die recess and outer pilot in one setup. Lap the face to the measured insert thickness. Check seating and free wire passage after tightening.
- 2 × edm-contact-adapter (default) — Bore the pilot to the matched sleeve and tap for the flush retainer. Reverse the lower adapter. Cross-drill Ø8.2 parallel to X, offset 3.625 mm from the wire and 17 mm from the die face.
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
- 1 × edm-bed (default) — Grind the locating face. Drill the spine row and tap the Y stage pattern from the same datum.
- 2 × Zaber X-LSQ075A (default) — Buy two complete 75 mm stages with integrated recirculating ball guides and precision lead screws. Stack at 90°.
- 1 × edm-riser (default) — Counterbore through the riser to leave a 7 mm web. Tap the separate top pattern M6.
- 1 × edm-fixture (default) — Mill the clear window and tap both clamping rails for light test coupons.
- 12 × socket-head-cap (m6-12) — Fasten both slide beds and the counterbored riser foot. Check the supplier thread depth.
- 4 × socket-head-cap (m6-25) — Attach the window fixture to the riser.
- 3 × socket-head-cap (m6-30) — Bolt the spine from the counterbores beneath the tooling plate.
- 2 × socket-head-cap (m4-10) — Retain the drain pan on the lower arm. Seal the heads and the lower register.
- 1 × edm-drain-pan (default) — Keep a 3 mm clearance below the entire fixture stroke. Seal the jet inlet and cartridge. Fit a removable strainer above the outlet.
- 1 × edm-drain (default) — Seal to the pan, route through the bed and discharge over the settling compartment. Keep the return vented.
- 1 × edm-lower-jet (default) — Seal the Ø16 guide pilot. Match the concentric outlet to the part thickness and confirm equal jet alignment with the process supplier.
- 1 × edm-upper-jet (default) — Seal the Ø16 guide pilot. Match the concentric outlet to the part thickness and confirm equal jet alignment with the process supplier.
- 2 × edm-contact (default) — Fit a matched pair in sealed, isolated holders. The study shows the tangent position. Have the process integrator verify contact preload, seals and insulation.
- 2 × edm-insulator (default) — Bore through the sleeve at the wire axis. Retain and seal both ends with the matched contact holder.
- 1 × edm-service-base (default) — Drill all four support seats in one setup. Add external diagonal bracing and anchor to a rigid cabinet.
- 4 × edm-service-post (default) — Match all four posts. Tap both ends M8 on center.
- 4 × socket-head-cap (m8-30) — Fix the lower posts through the 18 mm plate.
- 4 × socket-head-cap (m8-40) — Clamp the EDM bed to the posts through the 25 mm plate.
- 1 × edm-settler (default) — Weld the partition liquid-tight. Return to the left chamber, skim across the weir to the suction side. Clean out trapped fines separately.
- 1 × edm-tank-cover (default) — Keep the vent clear. Provide split grommets around the removable pipes and probes.
- 1 × edm-float (default) — Specify a compatible level switch and independent low suction protection. Verify trip and reset heights in both chambers.
- 1 × edm-conductivity (default) — Use the supplied sensor with a mating adapter on the clean side. Include the panel meter and cable. Check calibration in the working range.
- 1 × edm-flush-pump (default) — Select a water-compatible sealed drive by the measured head at both jets with a loaded cartridge. Specify relief, low-level trip and an inlet screen. Check inlet submergence.
- 2 × socket-head-cap (m5-30) — Fit the pump foot with sealed washers and captive nuts beneath the tank. Provide access through the bench.
- 2 × ISO 4032 M5 (m5) — Retain both pump feet from below through the service holes.
- 2 × edm-filter-body (default) — Use two complete housings with their seals, caps and support brackets. Allow front access for bowl withdrawal. Confirm cap tapping and matching adapters.
- 1 × edm-sediment (default) — Full flow after the strainer. Monitor differential pressure. Check the rating against actual particulate loading.
- 1 × edm-polisher (default) — Fit on the metered side stream only. Check end seal compression and track conductivity in the clean compartment.
- 2 × edm-filter-bracket (default) — Match drill the supplier bracket to the blank. Drill the deck pattern from below without breaking into the slide mounts.
- 8 × socket-head-cap (m6-40) — Attach the filter bridges to the underside of the base before installing the caps.
- 1 × edm-metering-orifice (default) — Start with a pilot bore and qualify the final restrictor against measured flow through the resin. A bore alone does not regulate pressure.
- 1 × edm-pressure (default) — Use compatible impulse lines across the particle housing. Confirm port, gauge range and change limit against pump and filter data.
- 2 × edm-jet-needle (default) — Fit a sealed stem and lockable trim at each nozzle branch. Qualify trim settings using measured flows.
- 1 × edm-pump-tube (default) — Connect to the left filter inlet. Retain the high-side tap and fit a service union at the cap.
- 1 × edm-splitter (default) — Feed the jets from the branch. Use a metering valve at the second cap inlet. Keep the low-side tap upstream of the restriction.
- 1 × edm-di-return (default) — Join the resin outlet to the vented clean compartment. Confirm actual flow with a low-flow meter and avoid siphoning.
- 1 × edm-jet-feed (default) — Feed both stationary nozzles from a common header. Fit independent trimming valves, verify flow and keep both sprays concentric with the wire.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Upper guide sleeve, Upper die retainer, Lower guide sleeve, Lower die retainer, Supply front flange, Return front flange, Y Saddle, Y Way 1, Y Way 2, X Saddle, X Way 1, X Way 2, Drain pan, Lower contact insulator, Lower guide cartridge, Lower flush head, Upper contact insulator, Upper guide cartridge, Upper flush head, Settling tank, Reservoir cover, Pump casing, Intake screen, Particle head, Particle sump, Resin head, Resin sump to see the drive.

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
- Table cross feed — Follows Y screw input × 0.0035277778. Moves Y Nut, Y Saddle, X Bed, X Way 1, X Way 2, X Stop, X Bearing, X Motor, X Dial.
- Table traverse — Follows X screw input × 0.0035277778. Moves X Nut, X Saddle, Fixture riser, Window fixture.
- Y screw input — Drive from -5102.362 to 5102.362 deg. Moves Y Leadscrew, Y Rotation mark.
- X screw input — Drive from -7086.614 to 7086.614 deg. Moves X Leadscrew, X Rotation mark.
- Suction chamber float — Drive from -20 to 10 mm. Moves Level float.
- Dielectric pump rotor — Drive from 0 to 720 deg. Moves Flush impeller.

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
- Table cross feed (mm) — 0 → 18 → -18 → -18 → 18 → 18 → 0
- Table traverse (mm) — 0 → 25 → 25 → -25 → -25 → 25 → 0
- Y screw input (degrees) — 0 → 5102.36 → -5102.36 → -5102.36 → 5102.36 → 5102.36 → 0
- X screw input (degrees) — 0 → 7086.61 → 7086.61 → -7086.61 → -7086.61 → 7086.61 → 0
- Suction chamber float (mm) — 0 → 10 → 6 → -8 → -20 → -8 → 0
- Dielectric pump rotor (degrees) — 0 → 120 → 240 → 360 → 480 → 600 → 720
