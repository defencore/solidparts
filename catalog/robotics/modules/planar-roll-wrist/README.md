# Planar transfer with side wrist

Three parallel turning axes set planar position and heading. A short elbow carries the fourth, transverse orientation axis.

Present a sensor to multiple sides of a part on a horizontal table.

## Assembly and adjustment

In SolidCraft drag the tool flange near its rim to reposition the chain, or drive a single joint under Joints. J1 moves the whole arm. Each following T8 motor turns its own flange and carries the remaining links. Manual adjustments and DriveAngle offsets add together. Reopen the original before playing Coordinated cycle. J1 to J2 uses the 150 mm tube, 175 mm extension, 0° twist. J2 to J3 uses the 150 mm tube, 175 mm extension, 0° twist. J3 to J4 uses the outside elbow facing local −Y. Measure twist around the outgoing +X tube. Insert the pins in the first and last index holes, shown on the tube part. DriveAngle runs from 0° to 360°. From the original pose, each joint follows Center + Arc × sin(DriveAngle + phase). Check cable clearance and joint torque with the actual tool installed. These are mounting envelopes. Threads, small alignment features, kit screws, internal drives and cabling are omitted.

## Mechanical bill of materials

- 4 × t8-rotary-module (default) — HEBI T8-16+. Output plane is 48 mm above the housing datum. Align local Z to the shaft and X along the zero mark.
- 1 × t8-rail-plate (default) — HEBI A-2228-01. Fit to the base actuator with four included M5×10 flat heads. Attach to a compatible rail with the four supplied ¼-20 screws and slot nuts.
- 2 × t8-output-adapter (default) — HEBI A-2218-01. Mount on the driving flange with supplied M5×10 screws. Lock the indexed tube using the supplied pin, cap and four M5×16 screws.
- 2 × t8-housing-adapter (default) — HEBI A-2219-01. Fit to the next housing with supplied M5×10 screws. Lock the tube with the supplied pin, cap and four M5×16 screws.
- 2 × t8-index-tube (150) — HEBI PM-2200-01, 150 mm aluminum tube. Engage the first and last stations with the two clamp pins. Clock the distal adapter in 90° increments.
- 1 × t8-light-elbow (default) — HEBI A-2220-01. Set the second shaft 65 mm above the first output. Use the supplied M5×10 screws and alignment pins.
