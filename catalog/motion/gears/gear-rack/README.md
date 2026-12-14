# Straight gear rack

The pitch line runs along X at Y = 0. The center of a tooth space lies at the origin. The tips face +Y and the face width extends from Z = 0 toward +Z. Place the mating pinion at Y = half its pitch diameter with its axis along Z.

The 20° flanks give a pitch of π × module. Each tooth has an addendum of one module, a dedendum of 1.25 modules and a pitch-line thickness of half the pitch less 0.02 modules. The model has sharp roots. Choose a suitable cutter radius and check clearances before machining.

## Editing

Change `Module` to resize the tooth profile, `ToothPairs` to add teeth symmetrically, and `FaceWidth`, `BackHeight` or `MountBore` to adjust the bar and its four through holes. Use a positive whole number of tooth pairs and leave room for all mounting holes. The end holes sit two pitches from each end. The two remaining holes divide the span into thirds.

Run `python3 tools/cad/racks.py --item gear-rack` from the project root to regenerate the models, check the teeth and holes and rebuild at edited dimensions.
