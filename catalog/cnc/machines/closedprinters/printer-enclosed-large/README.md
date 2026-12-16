# Enclosed Cartesian printer · 350 mm

A cubic FDM printer with a travelling XY bridge, direct extrusion and a descending heated bed. Two independently hinged doors expose the full build plate.

Keep large parts stationary in XY when printing long ducts, enclosures and panel fixtures.

Drive the bridge and port pulleys separately to position the nozzle. Paired Y slides and paired Z screws represent synchronized motors. Rotate one hob to turn its partner and advance the filament. The reel follows the opposed hobs and the rear fan can be turned independently. The dry cycle traces a perimeter, lowers the bed and resets. Door motion is independent. Belts show their paths. Screw threads, wiring, flexible guides and material deposition are omitted.

## Mechanical data

- Cycle steps — 10
- Moving axes — 18
- Print volume — 350 × 350 × 350 mm
- Frame — 640 × 640 × 600 mm
- Belt travel — 40 mm/rev
- MGNR12R lengths — XY 3 × 500 mm · Z 4 × 400 mm
- Guide blocks — 7 × MGN12H
- Bed travel — 8 mm/rev
- Feed — Ø1.75 mm filament · Ø0.4 mm nozzle
- Doors — Two
- Overall height — 1019.5 mm including reel and pads
- Spool — Ø200 × 65.6 mm · Ø55 nominal bore
- Motion sensor — SFS V2.0 · Ø1.75 mm filament
- Exhaust — 24 V · 80 × 80 × 25 mm · Ø75 duct

## Installation

- Initial nozzle gap — 0.30 mm
- Table centre — 25 mm forward of frame centre
- X slide — 58 mm behind nozzle
- Side drives — 547 mm centre spacing
- Overhead rise — 190 mm
- Rear clearance — 91 mm plus extraction duct bend

## Assembly sequence

1. Square the base and crown. Locate the ledges from the floor and check diagonals before fitting the skins.
2. Fit each MGNR12R and MGN12H pair, then centre each belt on its 20T pulleys. Attach the two Y beams to the ledges with the paired support plates. Bolt the X beam onto the saddles.
3. Fit the four Z guides before installing the bed yokes. Check the brass nut pattern, turn the upper journals and dry-fit the 626 bearings. Align the motors and clamp the couplings.
4. Home each Y drive independently to square the bridge. Match both Z lift heights, install the cradle and bed, then tram the surface to the nozzle.
5. Install the drive head and controls. Allow a free service loop to every moving cable and the filament guide.
6. Check home sensors, individual motor directions, heater ratings and thermal protection. Dry-run the full travel cold before extrusion.
7. Mount the reel and sensor on the supported lid. Route through the PTFE guide and allow a loose loop to the head. Check every XY corner for snagging before enabling heat.
8. Test runout and loss of filament motion with the controller. Confirm cold-side cooling and extraction with the door closed. Keep the intake slots clear. Add a separate part-cooling duct for materials that require it.
9. The reel uses an illustrative constant 85 mm payout radius. Actual rotation varies with fill and retraction can introduce slack. The fan motion does not predict flow or temperature.

## Mechanical bill of materials

- 16 × profile-2020 (s600) — Four full posts, eight rails, two lid supports and two ledges at Z 474 mm.
- 20 × profile-gusset (s20-18-3-2-13-5p5) — One per rail end. Install the ledge brackets outboard or beneath the ledges.
- 4 × adhesive-foot (s12p7-3p5-0p15) — Fit below the corner posts.
- 1 × box3d-canopy-600 (default) — Build the square riser on the crown. Through-fasten the two lid support beams at 90 mm centres before attaching the lid. The overhead space keeps the guide clear of the moving bridge.
- 1 × box3d-skins-600 (default) — Cut three 640 × 600 side and rear sheets and two 640 mm squares. Bore the top feed and the rear loom passage. Fit grommets and leave cable slack for the full stroke.
- 1 × BIGTREETECH Octopus V1.1 F446 + 6 × TMC2209 (default) — Select the six-driver bundle for X, Y1, Y2, Z1, Z2 and E. The CAD box reserves space for a ventilated enclosure. Source the 24 V supply, cooling, endstops, harness and protected heater control separately.
- 2 × box3d-window-600 (default) — Cut the polycarbonate panel using the hinge edge as datum. Use washers on both faces. Mirror the second door on the wide cabinet.
- 4 × box3d-shim (default) — Fit one packer at each fixed hinge leaf.
- 4 × butt-hinge (s40-36-1p4-7-3p5-4p5-24-25) — Fit pins on Z at the opening edge, 8 mm forward of the posts.
- 2 × bridge-handle (s96-36-14-5-12) — Fit at mid-height with two M5 screws.
- 4 × socket-head-cap (m5-16) — Clamp each reel stand through the roof into the 2020 crossbars.
- 44 × socket-head-cap (m5-10) — Two per angle bracket and two per handle. Adjust engagement to the extrusion and panel.
- 44 × hammer-nut (s5-6-10p4-0p9-6p5-3p1-1p4) — M5 nuts for the frame angles and reel stands.
- 56 × hammer-nut (s4-6-10p4-0p9-6p5-3p1-1p4) — Hinge packers and skin screws. Reserve eight nuts in the ledges for the beam supports.
- 64 × socket-head-cap (m4-12) — Two per fixed hinge leaf and eight screws per cabinet skin. Fit washers under the skin screws. Each ledge plate takes two screws in the beam and two in the slot nuts.
- 8 × socket-head-cap (m4-16) — Two per moving hinge leaf through the window with washers and locknuts.
- 12 × nylon-lock-nut (m4) — Capture the window screws without crushing the clear panels. Use four more at the exhaust flange.
- 56 × flat-washer (m4) — Two per moving hinge screw with one washer under every skin screw.
- 148 × socket-head-cap (m3-8) — Seat NEMA 14 motors in the bottom pockets before mounting the belt. Fix all MGNR12R rail holes to the tapped seats. Attach the adapter to the X saddle. Use the extrusion kit screws in the two slots. Secure the Z motor faces through their 5 mm plates.
- 2 × box3d-beam-y-600 (default) — Mill the motor recess and register. Tap M3 for the rail and M4 below for the two mounting angles.
- 3 × HIWIN MGNR12R · 500 mm (default) — Order the rail cut symmetrically. Fit one MGN12H block before removing the transport retainer.
- 7 × HIWIN MGN12H (default) — Fit one long carriage per rail. Order three for the belt axes and two per Z column.
- 28 × socket-head-cap (m3-6) — Attach each saddle with 3 mm of screw engagement in the MGN12H.
- 24 × socket-head-cap (m3-12) — Secure both ends of the open belt in the keyed clamp. Use the recessed holes in each end of the X slide to fit the Y saddles. Attach the motor and bearing brackets from the rear of the columns. Fix the upper two ears of the bundled 40 mm fan to the drive housing.
- 3 × RobotDigg GT2-20T-5B-6 (default) — Set the centre of each 6 mm belt 18 mm from the motor face. Tighten on the shaft flat.
- 3 × RobotDigg IP2GT-20T3B-7-T (default) — Buy the version supplied with bearings. Secure the inner races on the 3 mm pin and shim to centre the belt. The bearing insert is represented by a single sleeve.
- 3 × STEPPERONLINE 14HS11-1004S (s35p2-28-26-22-2-4-5-24-15-0p5-0) — One motor per beam. Home the two Y motors separately before synchronizing them.
- 3 × socket-head-cap (m3-20) — Fit a smooth shank and inner race spacers through the idler bearings.
- 3 × box3d-saddle (default) — Recess the carriage screws and clamp both ends of the open belt below the saddle. Match the final jaw profile and screw size to the belt teeth.
- 3 × Gates LL2MR06 · 1100 mm (default) — Cut three 1100 mm blanks from open stock. Allow for clamping and trim after tensioning. Pitch paths are 1004 mm on Y and 968 mm on X. The diagram shows the Y loop.
- 2 × box3d-ledge-plates (default) — Cut a left and right plate for each end. The left motor needs 3 mm extra side clearance. Locate the wide pair of holes against the beam and the close pair against the profile slot.
- 1 × box3d-beam-x-600 (default) — Mill the lower stepper pocket and top register. Drill the rail seat at 25 mm pitch and tap M3. Use the end holes to attach the bridge.
- 1 × E3D Revo Hemera XS · 24 V · 1.75 mm · 0.4 mm (default) — Use the 24 V direct drive kit with fan, nozzle and M3 slot hardware.
- 1 × Polymaker PolyLite PETG · Ø1.75 mm · 1 kg cardboard spool (default) — Use a 1 kg reel above the sensor. Allow a slack service loop under the roof. Only the tangent and the short feed through the hobs are drawn.
- 1 × box3d-mount (default) — Machine an angle adapter. Match the two slot centres to the motor before drilling. Fix the motor first, then lower the assembly over the slide.
- 4 × HIWIN MGNR12R · 400 mm (default) — Order the rail cut symmetrically. Fit one MGN12H block before removing the transport retainer.
- 2 × JSumo 18352 (default) — Buy the matched four-start screw and brass nut set. Turn an 8 mm long Ø6 journal at the top for the 626 inner race. Gauge the supplied flange pattern before drilling the lift block. The screw thread is shown at its major diameter.
- 2 × STEPPERONLINE 17HS15-1504S1 (default) — Use the 24 mm shaft version. Keep a 2 mm gap between the motor shaft and the screw.
- 2 × JSumo T1281 (default) — Clamp the Ø5 end on the motor flat and the Ø8 end to the threaded rod. The flexure cuts are schematic.
- 2 × box3d-column-350 (default) — Tap both rows for the rail screws with a 70 mm gauge. Register the bottom on the floor plate and align the two columns parallel.
- 2 × box3d-cap (default) — Bore the bearing seat Ø19 × 7 mm above a Ø12 mm relief. Leave the top support axially floating.
- 2 × box3d-foot (default) — Bore for a 22 mm pilot. Fasten to the column through its side edge.
- 2 × box3d-slide (default) — Counterbore from the inside face for the carriage screws. Face the upper pad after milling the nut pocket.
- 2 × SKF 626-2Z · 6 × 19 × 6 mm (626zz) — Fit the upper journals to the inner races without preloading the screw.
- 8 × socket-head-cap (m3-10) — Fasten each brass nut to the upper pocket in the bed yoke.
- 1 × box3d-cradle-350 (default) — Cut the centre and corner reliefs before surfacing the pads. Drill the heatbed pattern to suit the purchased stack. Bolt the ears down to the two lifts at equal heights.
- 1 × box3d-bed-350 (default) — Machine the four blind taps in the aluminium plate. Fit insulating washers, a magnetic surface and a trimmed PEI spring sheet. Locate the separate heater centrally underneath and check its lead exit before bonding.
- 1 × Keenovo Standard Square · 300 × 300 mm · 220 V · 750 W (default) — This mains heater requires independent, professionally installed power and protection. Never connect it directly to the 24 V controller. Check actual heater thickness, sensor, thermal cutoff and strain relief. The model only locates the pad.
- 8 × socket-head-cap (m4-10) — Four for the lift carriage pads and four for the bed bosses, fitted from below.
- 2 × box3d-stand (default) — Make two identical stands with 20 × 96 mm feet. Fasten through the lid into the roof beams and align the Ø8.1 axle holes.
- 1 × box3d-axle (default) — Cut and deburr ground rod, then retain its ends in the supports with removable clips.
- 2 × SKF 608-2Z · 8 × 22 × 7 mm (608zz) — Press the outer races in the removable bushes. Space the inner races off the stands.
- 2 × box3d-reel-bush (default) — Machine an insert and 7 mm spacer per side. Fit or shim the spigot to the measured cardboard core. Adjust spacer length to actual reel width.
- 1 × ptfe-guide (s40-4-2) — Feed the short guide into the sensor outlet. Leave working room for the flexible strand below.
- 1 × BIGTREETECH SFS V2.0 (default) — Feed Ø1.75 mm filament down from the reel into the sensor. Match the connector exit and tube insertion depth on the physical unit. Use its presence and motion signals to pause on runout or blocked feed.
- 1 × box3d-sensor-saddle (default) — Print the saddle with resilient cheeks. Bond its foot to the roof over the feed opening. Check retention and provide cable relief.
- 4 × Würth 0083440 · ISO 4762 M4 × 40 (default) — Fit from inside the chamber and lock at the flange. The socket and shank are simplified.
- 1 × fan-slat-grille (s80-71p5-4p5-74-2-2p5) — Guard the fan from inside the chamber. Match the 71.5 mm hole spacing.
- 1 × SUNON PF80252V2-1000U-A99 · 24 V (s80-71p5-4p5-74-25-1p85-3p7-0) — Install blowing out through the rear panel. The motion study illustrates rotation only. Validate airflow with the actual duct attached.
- 1 × fan-duct-flange (s80-71p5-4p5-71-3-75-40) — Attach a short Ø75 mm extraction duct to the spigot. Fit four M4 × 40 through-bolts on the 71.5 mm square. Connect to suitable external extraction. A chamber fan alone does not filter fumes.

## Manual motion in SolidCraft

Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts. Hide Roof, Port skin, Starboard skin, Rear skin, Feed canopy, Left window, Left 70 hinge, Left 530 hinge, Left grip stud 252.0, Left grip stud 348.0, Left handle, Right window, Right 70 hinge, Right 530 hinge, Right grip stud 252.0, Right grip stud 348.0, Right handle, Drive housing, Exhaust flange, Exhaust guard, Head cooling frame, Head cooling rotor to see the drive.

- Left service door — Drive from 0 to 72 deg. Moves Left window, Left 70 hinge, Left 530 hinge, Left grip stud 252.0, Left grip stud 348.0, Left handle.
- Right service door — Drive from -72 to 0 deg. Moves Right window, Right 70 hinge, Right 530 hinge, Right grip stud 252.0, Right grip stud 348.0, Right handle.
- Y bridge — Follows Port drive × 0.11111111. Moves Port MGN12H, Port saddle, Port clamp, Starboard MGN12H, Starboard saddle, Starboard clamp, Bridge axis, Bridge 14HS11-1004S, Bridge MGNR12R, Bridge belt -15.365, Bridge belt -2.635, Bridge drive return, Bridge idler bearings, Bridge idler pin, Bridge idler return.
- X carriage — Follows Bridge drive × 0.11111111. Moves Bridge MGN12H, Bridge saddle, Bridge clamp, Stepper, Drive housing, Inlet, Heat break, Fin 1, Fin 2, Fin 3, Fin 4, Heater, Nozzle, Printhead mount, Head cooling frame, Head cooling rotor.
- Port drive — Drive from -1575 to 1575 deg. Moves Port drive pulley, Port drive shaft.
- Port idler — Follows Port drive × 1. Moves Port idler pulley.
- Starboard drive — Follows Port drive × 1. Moves Starboard drive pulley, Starboard drive shaft.
- Starboard idler — Follows Port drive × 1. Moves Starboard idler pulley.
- Bridge drive — Drive from -1575 to 1575 deg. Moves Bridge drive pulley, Bridge drive shaft.
- Bridge idler — Follows Bridge drive × 1. Moves Bridge idler pulley.
- Drive hob — Drive from -177.4321 to 0 deg. Moves Left shaft, Left hob.
- Pinch hob — Follows Drive hob × -1. Moves Right shaft, Right hob.
- Filament feed — Follows Drive hob × -0.067631509. Moves Filament.
- Descending table — Follows Port Z screw × 0.022222222. Moves Port lift block, Port T8 flange nut, Port front MGN12H, Port rear MGN12H, Starboard lift block, Starboard T8 flange nut, Starboard front MGN12H, Starboard rear MGN12H, Bed cradle, Bed isolator -1 -1, Bed isolator -1 1, Bed isolator 1 -1, Bed isolator 1 1, Heater plate, PEI sheet, Silicone pad.
- Port Z screw — Drive from 0 to 15750 deg. Moves Port motor shaft, Port T1281, Port T8, Port 626 inner.
- Starboard Z screw — Follows Port Z screw × 1. Moves Starboard motor shaft, Starboard T1281, Starboard T8, Starboard 626 inner.
- Filament reel — Follows Drive hob × -0.045588235. Moves Left spool bush, Left 608 outer, Left spool cheek, Right spool bush, Right 608 outer, Right spool cheek, Spool core, Filament winding.
- Extract fan — Drive from 0 to 720 deg. Moves Exhaust hub.

## Operating cycle

Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.

- Left service door (degrees) — 0 → 72 → 72 → 72 → 72 → 72 → 72 → 72 → 72 → 72 → 0
- Right service door (degrees) — 0 → -72 → -72 → -72 → -72 → -72 → -72 → -72 → -72 → -72 → 0
- Y bridge (mm) — 0 → 0 → -175 → -175 → 175 → 175 → -175 → 0 → 0 → 0 → 0
- X carriage (mm) — 0 → 0 → -175 → 175 → 175 → -175 → -175 → 0 → 0 → 0 → 0
- Port drive (degrees) — 0 → 0 → -1575 → -1575 → 1575 → 1575 → -1575 → 0 → 0 → 0 → 0
- Port idler (degrees) — 0 → 0 → -1575 → -1575 → 1575 → 1575 → -1575 → 0 → 0 → 0 → 0
- Starboard drive (degrees) — 0 → 0 → -1575 → -1575 → 1575 → 1575 → -1575 → 0 → 0 → 0 → 0
- Starboard idler (degrees) — 0 → 0 → -1575 → -1575 → 1575 → 1575 → -1575 → 0 → 0 → 0 → 0
- Bridge drive (degrees) — 0 → 0 → -1575 → 1575 → 1575 → -1575 → -1575 → 0 → 0 → 0 → 0
- Bridge idler (degrees) — 0 → 0 → -1575 → 1575 → 1575 → -1575 → -1575 → 0 → 0 → 0 → 0
- Drive hob (degrees) — 0 → 0 → 0 → -44.358 → -88.716 → -133.074 → -177.432 → -177.432 → 0 → 0 → 0
- Pinch hob (degrees) — 0 → 0 → 0 → 44.358 → 88.716 → 133.074 → 177.432 → 177.432 → 0 → 0 → 0
- Filament feed (mm) — 0 → 0 → 0 → 3 → 6 → 9 → 12 → 12 → 0 → 0 → 0
- Descending table (mm) — 0 → 0 → 0 → 0 → 0 → 0 → 0 → 350 → 350 → 0 → 0
- Port Z screw (degrees) — 0 → 0 → 0 → 0 → 0 → 0 → 0 → 15750 → 15750 → 0 → 0
- Starboard Z screw (degrees) — 0 → 0 → 0 → 0 → 0 → 0 → 0 → 15750 → 15750 → 0 → 0
- Filament reel (degrees) — 0 → 0 → 0 → 2.0222 → 4.04441 → 6.06661 → 8.08882 → 8.08882 → 0 → 0 → 0
- Extract fan (degrees) — 0 → 0 → 90 → 180 → 270 → 360 → 450 → 540 → 630 → 720 → 720
