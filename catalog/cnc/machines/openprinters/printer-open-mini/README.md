# Compact moving-bed FFF printer · 160

The bed moves in Y while twin screws lift the X beam and direct extruder.

Print small brackets and prototype fittings. Leave space ahead of and behind the frame for bed cables.

Turn each pulley input for 40 mm per revolution. The two right-hand screws move Z by 8 mm per turn. The controller pairs the two Z motors. Hide the drive housing to see filament moving between the two hobs. The first four moves trace a rectangle. The last two demonstrate full Z travel and reset. Feed is illustrative. The fixed belt paths, extrusions, pulley teeth, couplings, threads and heater are simplified. The balls show ideal half-speed orbital motion. Confirm rail clearances, fastener lengths, wiring and bed load before fabrication.

## Mechanical data

- Cycle steps — 6
- Moving axes — 15
- Build volume — 160 × 160 × 180 mm
- XY pitch — 2 mm × 20 teeth
- Z lead — 8 mm
- Nozzle — 0.4 mm
- Filament — 1.75 mm
- Port per input turn — 8 mm
- Starboard per input turn — 8 mm
- Y per input turn — 40 mm
- X per input turn — 40 mm
- Reel — Ø200 × 68 mm · Ø51 mm bore
- Payout model — 85 mm winding radius

## Installation

- Frame — 2040 · slot 6
- Guide blocks — HIWIN MGN12H · M3 on 20 mm square
- Rails — 4 × 300 mm
- Z thrust bearings — 2 × EZO F5-12M
- Belt stock — 2 × 600 mm
- Lift nuts — 4 × M3 on Ø16 mm
- Home gap — 0.25 mm
- Part cooling — Outlet lip 2 mm above nozzle
- Probe — X 0, Y −60 mm · pin stowed +3 mm
- Spool service — Allow 110 mm clear beyond the cap for reel changes

## Assembly sequence

1. Cut the crown and two bolsters to 380 mm. Square the base and mount the two rear columns.
2. Center the Z rails on the uprights. Drill and tap the center webs for M3 rail screws. Align the motor pilots, fit the bearing cups, stationary washers, ball sets and rotating washers.
3. Seat the coupling against each thrust stack with 8 mm engagement at each end. Verify the supplied T8 nut pattern before drilling the cleats, then level the lift brackets.
4. Drill the motor ends of the belt beams for pulley clearance and driver access. Fit the rails, motor plates and idlers before mounting the beams.
5. Mount the Y beam across the two bolsters and the X profile to the lift brackets. Attach the bed support to the Y carriage.
6. Clamp the front X strand and the left strand of each Y belt to their carriages. Tension the belts and verify both ends of travel.
7. Fit the head and bed. Bolt the duct to the overhead bridge, attach the part fan and probe and check the outlet lip clears the heater. Leave the heat-break fan independent.
8. Brace the mast on the crown and center the axle 150 mm above it. Feed from the front of the reel through the polished eye. Leave a free loop into the head. Check the cable and filament sweep at all travel limits.
9. Tram the bed before probing. The pin is 60 mm ahead of the nozzle. Start with the nozzle centered and raised, confirm deployment, calibrate Z and exclude the rear 60 mm from the automatic mesh.
10. Check heater sensors, airflow and extrusion before printing. Spool motion assumes constant fill and a taut strand. A free reel can slip or stay still during retraction.

## Mechanical bill of materials

- 7 × MISUMI HFS5-2040-400 (s400) — Retain four lengths for the sills and uprights. Trim three to 380 mm for the crown and Y bolsters.
- 4 × MISUMI HFS5-2040-300 (s300) — Two base ties and two belt beams.
- 1 × Duet 3 Mainboard 6HC (default) — Use five channels on the mini or all six on the large printer. The model shows board and component clearance. Allow for insulated mounts, homing sensors, heater interfaces, cables and a separately sized supply.
- 2 × open3d-z-seat (default) — Turn the 22.1 mm pilot 2 mm long. Recess the stationary race into the opposite end, Ø12.1 × 1 mm. Check fits against both washers.
- 2 × open3d-z-foot (default) — Fit the pilot and M3 motor pattern. Mount to the upright with the motor face 52 mm above the base.
- 2 × Maker Store HARD-COUP-5X8 (default) — Fit with 8 mm shaft engagement at each end. Includes two M5 set screws. Slots illustrate the flexure zone.
- 2 × open3d-lift-mini (default) — Make one mirrored pair. Machine the nut bore and 16 mm bolt circle relative to the rail mounting face. Use the rear lip to carry the X profile.
- 24 × MISUMI HNTT5-3 (default) — Slide one nut into the top slot for each horizontal guide hole before closing the frame. The assembly shows the first one.
- 2 × open3d-motor-foot (default) — Drill 31 mm square and a 22.3 mm register. Bolt to the underside slot with two M5 screws.
- 2 × Gates G2GT-20-5-6 (default) — Fit the included set screws to the 5 mm motor shaft. Align the belt center 5 mm above the beam.
- 2 × Gates G2GT-I-20-6 (default) — The toothed idler includes two bearings. Check the supplied bearing stack width and shim the inner races only.
- 4 × Team Saxo TS-912-S-0.5 (default) — Seat one shim against each idler inner race. Match the final stack to the actual idler.
- 1 × open3d-saddle-mini (default) — Drill for the MGN block, grip and moving bed carrier.
- 2 × Gates M-BELT-LL-GT2-6 (default) — Each belt takes 600 mm of continuous stock (6 × 100 mm units). Allow 60 mm beyond the 540 mm pitch loop for tensioning and trim to the clamp.
- 2 × open3d-belt-grip (default) — Fit a clamp jaw to the saddle. Transfer the open belt profile and fastener pattern before final cutting.
- 1 × open3d-head-mini (default) — Match the 5 mm upright to the head slots and the 6 mm flange to the carriage. Retain the front bridge over the motor for the cooling module.
- 1 × E3D REVO-HEMERA-XS-175-24V-AS (default) — Use the 24 V direct-drive kit including motor, fan, hot end, 0.4 mm nozzle and M3 slot nuts.
- 1 × Prusament PLA Prusa Galaxy Black NFC · 1.75 mm · 1 kg (default) — One 1.75 mm spool. Confirm the flange spacing and bore before turning the support. Flexible filament between the fixed guide and moving inlet is omitted.
- 1 × Noctua NF-A4x10 24V PWM (default) — Mount with the pads fitted. Blow into the plenum. Keep the separate Hemera heatsink fan supplied with the extrusion kit.
- 1 × ANTCLABS BLTouch Smart V3.1 (default) — Install with the supplied mounting screws. The model shows a stowed pin 3 mm above the nozzle. Check deployment and calibrate the trigger point before homing.
- 1 × open3d-fan-duct (default) — Fabricate with clear internal passages. Tap the fan bosses M4 and the probe and upper mounting holes M3. Check airflow and heater clearance at the outlet.
- 8 × ISO 4762 M4 × 16 (m4-16) — Fasten the fan to the duct through its four padded corners. Secure the plate through the 6 mm frame and 4 mm mounts with two 1 mm washers under each head.
- 74 × ISO 4762 M3 × 8 (m3-8) — Bolt the plenum to the saddle bridge from above. 48 rail screws, 16 motor screws and four head screws. Include four more in the counterbored bed carrier.
- 1 × MISUMI HFS5-2040-200 (s200) — Use full height above the crown.
- 1 × ISO 4762 M5 × 16 (m5-16) — Secure the removable cap with the center screw.
- 1 × open3d-spool-axle (default) — Turn to Ø50 mm for a 51 mm bore. Tap the end M5. Fit four M5 screws in the two mast slots.
- 1 × open3d-spool-cap (default) — Drill Ø5.5 mm centrally. Leave axial clearance for the reel to turn.
- 1 × open3d-fairlead (default) — Round and polish both guide edges. Bolt the upright tab to the front slot of the mast with two M5 screws.
- 1 × open3d-support-mini (default) — Transfer the four saddle holes and drill the leveling pattern before fitting the bed.
- 1 × HTA3D CC-Silicona100x100-24V (default) — Center the heater on the underside of the plate. The 2 mm pad represents the installation space. Verify the sensor and cable exit separately.
- 1 × open3d-bed-mini (default) — Finish both faces flat. Tap four M4 × 5 mm blind holes. Fit a 1 mm PEI surface and four Ø12 × 4 mm silicone mounts. Heater ordered separately.
- 24 × MISUMI HBLFSN5 · 6 mm slot (s20-18-3-2-13-5p5) — Fit pairs at load-bearing corners and single brackets at cross ties. Reserve four for the reel mast.
- 66 × Open Electronics 2846-DADOTM5 · M5 slot 6 (s5-6-10p4-0p9-6p5-3p1-1p4) — M5 for slot 6. Order 7 packs of ten for the gussets, motor brackets, bridge mounts, reel axle and guide.
- 48 × ISO 4762 M5 × 10 (m5-10) — M5 gusset fasteners.
- 18 × ISO 4762 M5 × 12 (m5-12) — Motor brackets and cross beams. Four more screws mount the reel axle and two attach the guide.
- 2 × ISO 4762 M5 × 35 (m5-35) — One axle through the shimmed bearing idler and 20 mm beam.
- 2 × ISO 4035 M5 (m5) — Retain each idler axle below the beam.
- 16 × ISO 4762 M3 × 10 (m3-10) — Four per long carriage. Limit thread engagement to 3 mm with two 0.5 mm washers per screw.
- 32 × ISO 7092 M3 · 3.2 × 6 × 0.5 mm (m3) — Two per carriage screw. The 6 mm outside diameter fits through the access holes in the mini carrier.
- 8 × ISO 4762 M3 × 16 (m3-16) — Fit the T8 flange screws from below through each 6 mm lift cleat.
- 8 × ISO 7040 M3 (m3) — Retain the flange screws above the brass nuts. Check clearance to both lead screws.
- 8 × ISO 7093-1 M4 · 4.3 × 12 × 1 mm (m4) — Stack two under each M4 plate screw to leave 4 mm engagement in the blind hole.
- 4 × HIWIN MGN12H1R300Z0CM (mgn12h-300) — One HIWIN rail and long carriage at X, Y and both Z columns. Request 12 holes per rail, pitch 25 mm, 12.5 mm to each end.
- 2 × RM Components RM9244-03 · Tr8×8 (P2) × 300 mm (s8-2-4-300) — Each 300 mm Tr8×8 screw includes a brass nut. Check its flange pattern before drilling.
- 4 × STEPPERONLINE 17HS15-1504S-X1 (s42p3-40-31-22-2-4p5-5-24-15-0p5-0) — One for each belt and each Z column. Extruder motor comes with the head.
- 2 × EZO F5-12M · 5 × 12 × 4 mm (d5) — One EZO F5-12M per Z motor. The shaft washer rotates against the coupler and the housing washer rests in the cup.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Drive housing, Noctua part fan, Part cooling plenum to see the drive.

- Rising bridge — Follows Port screw input × 0.022222222. Moves Port MGN12H, Port Return cap 1, Port Return cap 2, Port lift bracket, Port nut, Starboard MGN12H, Starboard Return cap 1, Starboard Return cap 2, Starboard lift bracket, Starboard nut, X Beam, X Rail, X Stepper, X Motor bracket, X Drive wrap, X Drive span, X Bearing bore 1, X Bearing bore 2, X Idler shim 1, X Idler shim 2, X Idler axle, X Return wrap, X Return span.
- Y bed — Follows Y drive pulley × 0.11111111. Moves Y MGN12H, Y Return cap 1, Y Return cap 2, Y Belt grip, Y saddle, Bed support, Heated bed, Print sheet, Silicone mat, Leveling post 1, Leveling post 2, Leveling post 3, Leveling post 4.
- X print carriage — Follows X drive pulley × 0.11111111. Moves X MGN12H, X Return cap 1, X Return cap 2, X Belt grip, X Head bracket, Stepper, Drive housing, Inlet, Heat break, Fin 1, Fin 2, Fin 3, Fin 4, Heater, Nozzle, Part cooling plenum, Noctua part fan, BLTouch probe.
- Port screw input — Drive from 0 to 8100 deg. Moves Port shaft, Port shaft washer, Port coupling, Port leadscrew, Port index.
- Port ball orbit — Follows Port screw input × 0.5. Moves Port thrust ball 1, Port thrust ball 2, Port thrust ball 3, Port thrust ball 4, Port thrust ball 5, Port thrust ball 6, Port thrust ball 7, Port thrust ball 8.
- Starboard screw input — Follows Port screw input × 1. Moves Starboard shaft, Starboard shaft washer, Starboard coupling, Starboard leadscrew, Starboard index.
- Starboard ball orbit — Follows Port screw input × 0.5. Moves Starboard thrust ball 1, Starboard thrust ball 2, Starboard thrust ball 3, Starboard thrust ball 4, Starboard thrust ball 5, Starboard thrust ball 6, Starboard thrust ball 7, Starboard thrust ball 8.
- Y drive pulley — Drive from -1440 to 0 deg. Moves Y Motor shaft, Y Driver drum.
- Y return pulley — Follows Y drive pulley × 1. Moves Y Idler drum, Y Bearing shell 1, Y Bearing shell 2.
- X drive pulley — Drive from 0 to 1440 deg. Moves X Motor shaft, X Driver drum.
- X return pulley — Follows X drive pulley × 1. Moves X Idler drum, X Bearing shell 1, X Bearing shell 2.
- Extruder input — Drive from -177.4321 to -0 deg. Moves Left shaft, Left hob.
- Opposing hob — Follows Extruder input × -1. Moves Right shaft, Right hob.
- Filament advance — Follows Extruder input × -0.067631509. Moves Filament.
- Reel payout — Follows Extruder input × -0.045588235. Moves Filament reel, Wound filament.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Rising bridge (mm) — 0 → 0 → 0 → 0 → 0 → 180 → 0
- Y bed (mm) — 0 → 0 → -160 → -160 → 0 → 0 → 0
- X print carriage (mm) — 0 → 160 → 160 → 0 → 0 → 0 → 0
- Port screw input (degrees) — 0 → 0 → 0 → 0 → 0 → 8100 → 0
- Port ball orbit (degrees) — 0 → 0 → 0 → 0 → 0 → 4050 → 0
- Starboard screw input (degrees) — 0 → 0 → 0 → 0 → 0 → 8100 → 0
- Starboard ball orbit (degrees) — 0 → 0 → 0 → 0 → 0 → 4050 → 0
- Y drive pulley (degrees) — 0 → 0 → -1440 → -1440 → 0 → 0 → 0
- Y return pulley (degrees) — 0 → 0 → -1440 → -1440 → 0 → 0 → 0
- X drive pulley (degrees) — 0 → 1440 → 1440 → 0 → 0 → 0 → 0
- X return pulley (degrees) — 0 → 1440 → 1440 → 0 → 0 → 0 → 0
- Extruder input (degrees) — -0 → -44.358 → -88.716 → -133.074 → -177.432 → -162.646 → -0
- Opposing hob (degrees) — 0 → 44.358 → 88.716 → 133.074 → 177.432 → 162.646 → 0
- Filament advance (mm) — 0 → 3 → 6 → 9 → 12 → 11 → 0
- Reel payout (degrees) — 0 → 2.0222 → 4.04441 → 6.06661 → 8.08882 → 7.41475 → 0
