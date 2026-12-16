"""Dry chip collection. The compliant hose is specified between its two
moving/fixed service ends. Dimensions of the extractor internals illustrate
the flow path. Use the complete purchased extractor with its original filter.
"""
from cell import Cell

DARK, BLUE, STEEL, ORANGE = '#344456', '#277e98', '#96a9b8', '#d7883b'


def shop(c,key,name,blank,note,bodies,qty=1):
    slug='mill-'+key
    c.stock(slug,name,blank,note,qty,bodies=bodies,specs={'Stock':blank})
    c.machined.add(slug)


def collection_bench(c: Cell):
    # Top datum coincides with the underside of the fixed bed.
    pan='Chip pan'
    c.box(pan,(-400,-275,-106),(1230,630,4),DARK)
    for x in (-400,396):
        c.join_box(pan,(x,-275,-104),(4,630,207))
    for y in (-275,351):
        c.join_box(pan,(-400,y,-104),(800,4,91))
    for x in (-330,330):
        for y in (-200,95):
            c.hole(pan,(x,y,-107),11,6)
    shop(c,'chip-pan','Collector base and chip pan','4 mm welded aluminum',
         'Fit to a fully supported bench. Align the four Ø11 holes to the bed. Anchor through both layers with bench-specific M10 fixings. Keep the right shelf clear for the extractor.',[pan])
    c.covers.append(pan)

    # Replaceable transverse lips over the Y guide entrances. The BK/BF
    # housings reach Z−29, so both ends pass with at least 1 mm clearance.
    for side,y in [('Front',-110),('Rear',110)]:
        lip=side+' table baffle'
        c.box(lip,(-198,y-3 if y<0 else y,-28),(396,3,25),BLUE,'y')
        for x in (-175,-65,65,175):
            c.hole(lip,(x,y-4,-10),4.5,8,'Y')
            c.hole('Fixture plate',(x,y-13 if y>0 else y-1,-10),4,14,'Y')
    shop(c,'apron','Table end deflector','396 × 25 × 3 mm · aluminum',
         'Fit one strip at each Y table end. Keep the lower edges at Z−28 and check clearance above end bearings.',[lip],2)
    c.screws('m4-12',8,'Fit four to each table end deflector with 9 mm thread engagement.')

    # Support the hose between the mill and canister, outside the X drive.
    arm='Hose support'
    c.box(arm,(401,-100,-102),(50,70,6),STEEL)
    c.join_box(arm,(411,-75,-97),(20,20,603))
    c.join_cyl(arm,(406,-65,548),100,30,'X')
    c.hole(arm,(405,-65,548),76,32,'X')
    for y in (-88,-42):
        c.hole(arm,(424,y,-103),6.6,8)
        c.hole(pan,(424,y,-107),6.6,6)
    shop(c,'hose-guide','Overhead hose guide','20 mm post · Ø76 fairlead',
         'Weld to the 50 × 70 foot. Round both guide edges and line with low-friction material. Through-bolt the foot and pan to the bench on 46 mm centers using M6 bolts sized to the bench.',[arm])


def pickup(c,tip):
    """Open side scoop with a hollow vertical take-off and a bolted side web."""
    shoe='Pickup elbow'
    c.box(shoe,(-11,-84,tip+5),(38,68,38),BLUE,'z')
    c.join_cyl(shoe,(8,-65,tip+24),38,111)
    c.hole(shoe,(8,-65,tip+8),32,129)
    c.hole(shoe,(8,-81,tip+24),32,67,'Y')
    c.join_box(shoe,(25,-72,tip+61),(22,14,17))
    c.join_box(shoe,(40,-72,tip+61),(8,91,17))
    for y in (-9,9):
        c.hole(shoe,(39,y,tip+69.8),4.5,10,'X')
        c.hole('Split neck mount',(29,y,tip+69.8),4,12,'X')
    shop(c,'chip-elbow','Removable cutter pickup','Machined acetal · Ø32 clear path',
         'Bore intersecting passages. Leave a Ø38 × 32 mm hose spigot above the arm. Tap the clamp right side M4 at 18 mm centers. Remove the pickup for collet access.',[shoe])
    c.screws('m4-16',2,'Fasten the pickup to the split mount. Check clearance around the nut and all fixture positions.')
    c.covers.append(shoe)


def extractor(c: Cell):
    # The filter is sealed at the bottom. Air enters the lower collection
    # space, passes radially through the cartridge and exits via the impeller.
    x,y=630,-65
    tank='Collection drum'
    c.cyl(tank,(x,y,-102),350,46,DARK)
    c.join_cyl(tank,(x,y,-57),300,277)
    c.hole(tank,(x,y,-50),288,272)
    c.join_cyl(tank,(x,-250,124),54,39,'Y')
    c.hole(tank,(x,-251,124),32,55,'Y')
    filt='PET cartridge'
    c.cyl(filt,(x,y,80),185,140,'#e4c696')
    c.hole(filt,(x,y,86),112,136)
    lid='Extractor head'
    c.cyl(lid,(x,y,220),320,132,BLUE)
    c.hole(lid,(x,y,219),112,25)
    c.hole(lid,(x,y,240),230,55)
    c.hole(lid,(x+100,y,267),40,63,'X')
    c.join_box(lid,(x-78,y-15,350),(156,30,53))
    c.cut(lid,(x-64,y-16,359),(128,32,30))
    fan='Extraction wheel'
    c.joint('blower','Extractor impeller','Z',(x,y,270),[120*i for i in range(len(c.phases)+1)])
    c.cyl(fan,(x,y,283),202,5,ORANGE,group='blower')
    c.join_cyl(fan,(x,y,287),18,8)
    for _ in range(6):
        c.join_box(fan,(x+49,y-2,247),(48,4,37))
        c.rotate(fan,60,'Z',(x,y,270))
    slug='mill-aero-21'
    code='Nilfisk AERO 21-01 PC EU · 107406600'
    c.stock(slug,'Dry chip extractor · 20 L',code,
            'Buy the complete EU unit including D32 × 1800 hose 107405600 and PET cartridge 302000490. The drum, filter seat and wheel show the flow path, not manufacturing dimensions.',
            bodies=[tank,filt,lid,fan],specs={'Bin':'20 L','Filter':'Ø185 × 140 mm PET','Supply':'230 V'},
            seat={'Clearance':'375 × 385 × 505 mm plus lid removal','Hose':'DN32, 1.8 m'})
    c.orders[slug]=code
    c.covers.extend([tank,lid])


def install(c,tip):
    collection_bench(c)
    pickup(c,tip)
    extractor(c)
    c.specs['Chip handling']='Dry pickup · Ø32 mm · 20 L · PET cartridge'
    c.seat['Extraction']='Tool spigot Ø38 OD / Ø32 ID. Match a removable cuff to the actual hose end.'
    c.seat['Lubrication']='Ø12 access over each M6 nut port, 17.5 mm toward the floating end from the slide datum.'
    c.principle+=(' Use only for cold, dry, coarse chips from approved nonhazardous stock. Exclude liquids, combustible or explosive dust, hot chips and hazardous materials. '
                  'The impeller runs independently. Flexible hose motion, chip flow and collection efficiency are not simulated. The pan and baffles are chip deflectors. Provide separate machine guarding.')
    c.steps.extend([
        'Anchor the bed and hose guide through the pan to the bench. Seat the extractor to the right. Allow space above the lid for cartridge changes.',
        'Connect the supplied DN32 hose from the front drum port via the rounded overhead guide to the moving pickup. Match the cuff to the spigot and leave a free loop. The flexible span is omitted. Check slack and bend radius over the entire stroke.',
        'Before fitting tooling, check chip capture and ensure the deflectors clear both supports. Isolate power before removing the head to service the cartridge or empty the drum.',
        'Lubricate the nut ports before closing the slides. For service, isolate power and support Z. Remove the fixture for Y, the spindle for Z, and the head plate for X. Move the Z nut clear of the X port first. Use a removable M6 adapter and refit flush plugs.'])
