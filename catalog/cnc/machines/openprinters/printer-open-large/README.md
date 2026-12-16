# Open gantry FFF printer · 350

A synchronized pair of Y carriages transports the X beam above a descending bed.

Print wide fixtures on a bed that stays still in XY. The open sides give access to the lift and belt drives.

Turn each pulley input for 40 mm per revolution. The two right-hand screws move Z by 8 mm per turn. The controller pairs the two Z motors and the Y motors. Hide the drive housing to see filament moving between the two hobs. The first four moves trace a rectangle. The last two demonstrate full Z travel and reset. Feed is illustrative. The fixed belt paths, extrusions, pulley teeth, couplings, threads and heater are simplified. The balls show ideal half-speed orbital motion. Confirm rail clearances, fastener lengths, wiring and bed load before fabrication.

## Mechanical data

- Cycle steps — 6
- Moving axes — 17
- Build volume — 350 × 350 × 360 mm
- XY pitch — 2 mm × 20 teeth
- Z lead — 8 mm
- Nozzle — 0.4 mm
- Filament — 1.75 mm
- Port per input turn — 8 mm
- Starboard per input turn — 8 mm
- Y port per input turn — 40 mm
- Y starboard per input turn — 40 mm
- X per input turn — 40 mm
- Reel — Ø200 × 68 mm · Ø51 mm bore
- Payout model — 85 mm winding radius

## Installation

- Frame — 2040 · slot 6
- Guide blocks — HIWIN MGN12H · M3 on 20 mm square
- Rails — 3 × 500 mm XY, 2 × 420 mm Z
- Z thrust bearings — 2 × EZO F5-12M
- Belt stock — 3 × 1000 mm
- Lift nuts — 4 × M3 on Ø16 mm
- Home gap — 0.25 mm
- Part cooling — Outlet lip 2 mm above nozzle
- Probe — X 0, Y −60 mm · pin stowed +3 mm
- Spool service — Allow 110 mm clear beyond the cap for reel changes

## Assembly sequence

1. Square the 600 mm sills with the 400 mm ties. Fit the six 500 mm posts and rear brace.
2. Center the Z rails on the uprights. Drill and tap the center webs for M3 rail screws. Align the motor pilots, fit the bearing cups, stationary washers, ball sets and rotating washers.
3. Seat the coupling against each thrust stack with 8 mm engagement at each end. Verify the supplied T8 nut pattern before drilling the cleats, then level the lift brackets.
4. Drill the motor ends of the belt beams for pulley clearance and driver access. Fit the rails, motor plates and idlers before mounting the beams.
5. Bolt the bed support to both lift tongues. Mount the Y beams parallel, then fix the X profile across the rear risers.
6. Clamp the front X strand and the left strand of each Y belt to their carriages. Tension the belts and verify both ends of travel.
7. Fit the head and bed. Bolt the duct to the overhead bridge, attach the part fan and probe and check the outlet lip clears the heater. Leave the heat-break fan independent.
8. Brace the spool mast on the rear base tie and center the axle 850 mm above it. Feed from the front of the reel through the polished eye. Leave a free loop into the head. Check the cable and filament sweep at all travel limits.
9. Tram the bed before probing. The pin is 60 mm ahead of the nozzle. Start with the nozzle centered and raised, confirm deployment, calibrate Z and exclude the rear 60 mm from the automatic mesh.
10. Check heater sensors, airflow and extrusion before printing. Spool motion assumes constant fill and a taut strand. A free reel can slip or stay still during retraction.

## Mechanical bill of materials

- 2 × MISUMI HFS5-2040-600 (s600) — Side sills.
- 9 × MISUMI HFS5-2040-500 (s500) — Six uprights, two Y supports and one X bridge.
- 3 × MISUMI HFS5-2040-400 (s400) — Front and rear base ties and a rear upper brace.
- 1 × Duet 3 Mainboard 6HC (default) — Use five channels on the mini or all six on the large printer. The model shows board and component clearance. Allow for insulated mounts, homing sensors, heater interfaces, cables and a separately sized supply.
- 2 × HIWIN MGN12H1R420Z0CM (default) — One long carriage on a 420 mm stainless rail. Request symmetric 10 mm end distances.
- 2 × open3d-z-seat (default) — Turn the 22.1 mm pilot 2 mm long. Recess the stationary race into the opposite end, Ø12.1 × 1 mm. Check fits against both washers.
- 2 × open3d-z-foot (default) — Fit the pilot and M3 motor pattern. Mount to the upright with the motor face 52 mm above the base.
- 2 × Maker Store HARD-COUP-5X8 (default) — Fit with 8 mm shaft engagement at each end. Includes two M5 set screws. Slots illustrate the flexure zone.
- 2 × open3d-lift-large (default) — Make one mirrored pair. Machine the nut bore and 16 mm bolt circle relative to the rail mounting face. Mate the inward tongue to the bed frame.
- 2 × RM Components RM9244-02 (default) — Use the full 400 mm screw with its supplied brass nut. Confirm the flange layout before machining the cleats.
- 3 × HIWIN MGN12H1R500Z0CM (default) — One long carriage on a 500 mm stainless rail. Request symmetric 12.5 mm end distances.
- 60 × MISUMI HNTT5-3 (default) — Slide one nut into the top slot for each horizontal guide hole before closing the frame. The assembly shows the first one.
- 3 × open3d-motor-foot (default) — Drill 31 mm square and a 22.3 mm register. Bolt to the underside slot with two M5 screws.
- 3 × Gates G2GT-20-5-6 (default) — Fit the included set screws to the 5 mm motor shaft. Align the belt center 5 mm above the beam.
- 3 × Gates G2GT-I-20-6 (default) — The toothed idler includes two bearings. Check the supplied bearing stack width and shim the inner races only.
- 6 × Team Saxo TS-912-S-0.5 (default) — Seat one shim against each idler inner race. Match the final stack to the actual idler.
- 2 × open3d-saddle-large (default) — Drill the 20 mm square pattern for the block. Fasten the moving cross member to the rear flange.
- 3 × Gates M-BELT-LL-GT2-6 (default) — Each belt takes 1000 mm of continuous stock (10 × 100 mm units). Allow 60 mm beyond the 940 mm pitch loop for tensioning and trim to the clamp.
- 3 × open3d-belt-grip (default) — Fit a clamp jaw to the saddle. Transfer the open belt profile and fastener pattern before final cutting.
- 1 × open3d-head-large (default) — Match the 5 mm upright to the head slots and the 6 mm flange to the carriage. Retain the front bridge over the motor for the cooling module.
- 1 × E3D REVO-HEMERA-XS-175-24V-AS (default) — Use the 24 V direct-drive kit including motor, fan, hot end, 0.4 mm nozzle and M3 slot nuts.
- 1 × Prusament PLA Prusa Galaxy Black NFC · 1.75 mm · 1 kg (default) — One 1.75 mm spool. Confirm the flange spacing and bore before turning the support. Flexible filament between the fixed guide and moving inlet is omitted.
- 1 × Noctua NF-A4x10 24V PWM (default) — Mount with the pads fitted. Blow into the plenum. Keep the separate Hemera heatsink fan supplied with the extrusion kit.
- 1 × ANTCLABS BLTouch Smart V3.1 (default) — Install with the supplied mounting screws. The model shows a stowed pin 3 mm above the nozzle. Check deployment and calibrate the trigger point before homing.
- 1 × open3d-fan-duct (default) — Fabricate with clear internal passages. Tap the fan bosses M4 and the probe and upper mounting holes M3. Check airflow and heater clearance at the outlet.
- 4 × ISO 4762 M4 × 16 (m4-16) — Fasten the fan to the duct through its four padded corners.
- 120 × ISO 4762 M3 × 8 (m3-8) — Bolt the plenum to the saddle bridge from above. 94 rail screws, 20 motor screws and four head screws.
- 1 × MISUMI HFS5-2040-1000 (s1000) — Cut the rear spool mast to 900 mm.
- 1 × ISO 4762 M5 × 16 (m5-16) — Secure the removable cap with the center screw.
- 1 × open3d-spool-axle (default) — Turn to Ø50 mm for a 51 mm bore. Tap the end M5. Fit four M5 screws in the two mast slots.
- 1 × open3d-spool-cap (default) — Drill Ø5.5 mm centrally. Leave axial clearance for the reel to turn.
- 1 × open3d-fairlead (default) — Round and polish both guide edges. Bolt the upright tab to the front slot of the mast with two M5 screws.
- 1 × open3d-support-large (default) — Cut out the center, retain the four leveling seats and tap four M4 holes for the lift cleats.
- 1 × HTA3D CC-Silicona300x300-24V (default) — Center the heater on the underside of the plate. The 2 mm pad represents the installation space. Verify the sensor and cable exit separately.
- 1 × open3d-bed-large (default) — Finish both faces flat. Tap four M4 × 5 mm blind holes. Fit a 1 mm PEI surface and four Ø12 × 16 mm silicone mounts. Heater ordered separately.
- 30 × MISUMI HBLFSN5 · 6 mm slot (s20-18-3-2-13-5p5) — Fit pairs at load-bearing corners and single brackets at cross ties. Reserve four for the reel mast.
- 80 × Open Electronics 2846-DADOTM5 · M5 slot 6 (s5-6-10p4-0p9-6p5-3p1-1p4) — M5 for slot 6. Order 8 packs of ten for the gussets, motor brackets, bridge mounts, reel axle and guide.
- 60 × ISO 4762 M5 × 10 (m5-10) — M5 gusset fasteners.
- 20 × ISO 4762 M5 × 12 (m5-12) — Motor brackets and cross beams. Four more screws mount the reel axle and two attach the guide.
- 3 × ISO 4762 M5 × 35 (m5-35) — One axle through the shimmed bearing idler and 20 mm beam.
- 3 × ISO 4035 M5 (m5) — Retain each idler axle below the beam.
- 20 × ISO 4762 M3 × 10 (m3-10) — Four per long carriage. Limit thread engagement to 3 mm with two 0.5 mm washers per screw.
- 40 × ISO 7092 M3 · 3.2 × 6 × 0.5 mm (m3) — Two per carriage screw. The 6 mm outside diameter fits through the access holes in the mini carrier.
- 8 × ISO 4762 M3 × 16 (m3-16) — Fit the T8 flange screws from below through each 6 mm lift cleat.
- 8 × ISO 7040 M3 (m3) — Retain the flange screws above the brass nuts. Check clearance to both lead screws.
- 4 × ISO 4762 M4 × 10 (m4-10) — Fasten the two lift tongues to tapped bed carrier holes.
- 4 × ISO 4762 M4 × 25 (m4-25) — Secure the plate through the 6 mm frame and 16 mm mounts.
- 5 × STEPPERONLINE 17HS15-1504S-X1 (s42p3-40-31-22-2-4p5-5-24-15-0p5-0) — One for each belt and each Z column. Extruder motor comes with the head.
- 2 × EZO F5-12M · 5 × 12 × 4 mm (d5) — One EZO F5-12M per Z motor. The shaft washer rotates against the coupler and the housing washer rests in the cup.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Drive housing, Noctua part fan, Part cooling plenum to see the drive.

- Descending bed — Follows Port screw input × 0.022222222. Moves Port MGN12H, Port Return cap 1, Port Return cap 2, Port lift bracket, Port nut, Starboard MGN12H, Starboard Return cap 1, Starboard Return cap 2, Starboard lift bracket, Starboard nut, Bed support, Heated bed, Print sheet, Silicone mat, Leveling post 1, Leveling post 2, Leveling post 3, Leveling post 4.
- Y gantry — Follows Y port drive pulley × 0.11111111. Moves Y port MGN12H, Y port Return cap 1, Y port Return cap 2, Y port Belt grip, Y port saddle, Y starboard MGN12H, Y starboard Return cap 1, Y starboard Return cap 2, Y starboard Belt grip, Y starboard saddle, X Beam, X Rail, X Stepper, X Motor bracket, X Drive wrap, X Drive span, X Bearing bore 1, X Bearing bore 2, X Idler shim 1, X Idler shim 2, X Idler axle, X Return wrap, X Return span.
- X print carriage — Follows X drive pulley × 0.11111111. Moves X MGN12H, X Return cap 1, X Return cap 2, X Belt grip, X Head bracket, Stepper, Drive housing, Inlet, Heat break, Fin 1, Fin 2, Fin 3, Fin 4, Heater, Nozzle, Part cooling plenum, Noctua part fan, BLTouch probe.
- Port screw input — Drive from -16200 to 0 deg. Moves Port shaft, Port shaft washer, Port coupling, Port leadscrew, Port index.
- Port ball orbit — Follows Port screw input × 0.5. Moves Port thrust ball 1, Port thrust ball 2, Port thrust ball 3, Port thrust ball 4, Port thrust ball 5, Port thrust ball 6, Port thrust ball 7, Port thrust ball 8.
- Starboard screw input — Follows Port screw input × 1. Moves Starboard shaft, Starboard shaft washer, Starboard coupling, Starboard leadscrew, Starboard index.
- Starboard ball orbit — Follows Port screw input × 0.5. Moves Starboard thrust ball 1, Starboard thrust ball 2, Starboard thrust ball 3, Starboard thrust ball 4, Starboard thrust ball 5, Starboard thrust ball 6, Starboard thrust ball 7, Starboard thrust ball 8.
- Y port drive pulley — Drive from 0 to 3150 deg. Moves Y port Motor shaft, Y port Driver drum.
- Y port return pulley — Follows Y port drive pulley × 1. Moves Y port Idler drum, Y port Bearing shell 1, Y port Bearing shell 2.
- Y starboard drive pulley — Follows Y port drive pulley × 1. Moves Y starboard Motor shaft, Y starboard Driver drum.
- Y starboard return pulley — Follows Y port drive pulley × 1. Moves Y starboard Idler drum, Y starboard Bearing shell 1, Y starboard Bearing shell 2.
- X drive pulley — Drive from 0 to 3150 deg. Moves X Motor shaft, X Driver drum.
- X return pulley — Follows X drive pulley × 1. Moves X Idler drum, X Bearing shell 1, X Bearing shell 2.
- Extruder input — Drive from -177.4321 to -0 deg. Moves Left shaft, Left hob.
- Opposing hob — Follows Extruder input × -1. Moves Right shaft, Right hob.
- Filament advance — Follows Extruder input × -0.067631509. Moves Filament.
- Reel payout — Follows Extruder input × -0.045588235. Moves Filament reel, Wound filament.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Descending bed (mm) — 0 → 0 → 0 → 0 → 0 → -360 → 0
- Y gantry (mm) — 0 → 0 → 350 → 350 → 0 → 0 → 0
- X print carriage (mm) — 0 → 350 → 350 → 0 → 0 → 0 → 0
- Port screw input (degrees) — 0 → 0 → 0 → 0 → 0 → -16200 → 0
- Port ball orbit (degrees) — 0 → 0 → 0 → 0 → 0 → -8100 → 0
- Starboard screw input (degrees) — 0 → 0 → 0 → 0 → 0 → -16200 → 0
- Starboard ball orbit (degrees) — 0 → 0 → 0 → 0 → 0 → -8100 → 0
- Y port drive pulley (degrees) — 0 → 0 → 3150 → 3150 → 0 → 0 → 0
- Y port return pulley (degrees) — 0 → 0 → 3150 → 3150 → 0 → 0 → 0
- Y starboard drive pulley (degrees) — 0 → 0 → 3150 → 3150 → 0 → 0 → 0
- Y starboard return pulley (degrees) — 0 → 0 → 3150 → 3150 → 0 → 0 → 0
- X drive pulley (degrees) — 0 → 3150 → 3150 → 0 → 0 → 0 → 0
- X return pulley (degrees) — 0 → 3150 → 3150 → 0 → 0 → 0 → 0
- Extruder input (degrees) — -0 → -44.358 → -88.716 → -133.074 → -177.432 → -162.646 → -0
- Opposing hob (degrees) — 0 → 44.358 → 88.716 → 133.074 → 177.432 → 162.646 → 0
- Filament advance (mm) — 0 → 3 → 6 → 9 → 12 → 11 → 0
- Reel payout (degrees) — 0 → 2.0222 → 4.04441 → 6.06661 → 8.08882 → 7.41475 → 0
