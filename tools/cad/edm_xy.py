"""Wire drive module and moving-table wire EDM layout. Wire lies at Y = 0."""
from cell import Cell
from cell_axis import linear, lsq


FRAME, BED, RUBBER = '#536b86', '#36485c', '#253847'
STEEL, ALLOY, CERAMIC = '#a3b4c4', '#d4dfe4', '#eaece3'
BRASS, WIRE, COPPER = '#dfad56', '#ffc14c', '#bd784b'
DRIVE, LINK = '#1ba89f', '#ec8b3c'
WEB = 'Slotted spine'


def motion(c):
    # The draw nip sets line speed. Angular ratios describe a no-slip pass
    # with both reel packs at their 40 mm witness radius, not a rigid gearbox.
    angle = [0, 60, 120, 180, 240, 300, 360]
    c.joint('feed', 'Capstan drive', (0,-1,0), (16,0,115), angle)
    c.couplings = {}
    for key, name, x, z, radius in [
        ('nip', 'Pressure wheel', -12, 115, 12),
        ('collect', 'Take-up spindle', -40, 58, 40),
        ('crown', 'Head return pulley', -25, 478, 25),
        ('supply', 'Braked pay-off spindle', -140, 478, 40),
        ('dancer', 'Load measuring roller', -75, 346, -25),
    ]:
        c.joint(key, name, 'Y', (x,0,z), [a*16/radius for a in angle])
        c.couplings[key] = 'feed'


def lock_screw(c,name,tip,axis='Z',direction=1,group='base'):
    # The same point, bevel and socket as the ISO 4026 M4 × 6 stock model.
    # Form the thread before installing the screw in the coincident bore.
    z=-60
    c.cyl(name,(0,0,z+.75),4,4.83,BED,group=group)
    c.parts[name]['material']='Steel'
    c._edit(name,'cone',operation='join',base=(0,0,z+5.58),diameter=4,top_diameter=3.16,height=.42)
    c._edit(name,'cone',operation='join',base=(0,0,z),diameter=2.5,top_diameter=4,height=.75)
    c.hex_socket(name,(0,0,z+6),2.04,2.5)
    c.cut_cone(name,(0,0,z+6),2.4072,1.9992,-.204)
    c._edit(name,'thread',face=[2,0,z+3],length=4.83,modeled=True,tip='none',ease_out='short',**{'from':[0,0,z]})
    c._edit(name,'move',translate=[0,0,-z])
    if axis!='Z':c.rotate(name,90*direction if axis=='X' else -90*direction,'Y' if axis=='X' else 'X')
    c._edit(name,'move',translate=tip)


def frame(c):
    c.box(WEB, (-210,50,3), (270,16,545), FRAME)
    c.cut(WEB, (-165,49,145), (226,18,140))
    for x in (-185, -90, 35):
        c.hole(WEB, (x,58,2), 6, 16)
    c.hole(WEB, (-25,49,478), 9, 18, 'Y')
    c.hole(WEB, (-11.5,49,115), 12, 18, 'Y')
    c.cyl('Nip eccentric',(-11.5,50,115),12,16,LINK,'Y')
    c.hole('Nip eccentric',(-12,49,115),8,18,'Y')
    c.stock('edm-nip-eccentric','Nip pressure eccentric','Ø12 × 16 bronze blank',
            'Set the Ø8 stud at the leftmost eccentric position for zero squeeze. Rotate to bring the compliant roller towards the capstan. Check traction and wire roundness before locking.',
            seat={'Eccentricity':'0.50 mm','Stud':'Ø8 mm'},bodies=['Nip eccentric'])
    c.machined.add('edm-nip-eccentric')
    for side, low, start in [('Upper',285,258), ('Lower',133,133)]:
        arm, guide = side+' die arm', side+' guide cartridge'
        c.box(arm, (-25,-14,low), (50,64,12), STEEL)
        c.hole(arm, (0,0,low-1), 16.4, 14)
        c.hole(arm, (-26,0,low+6), 4, 52, 'X')
        c.hole(arm, (0,-15,low+6), 4, 66, 'Y')
        for axis in ('X','Y'):
            for end,t in [('in',-8),('out',8)]:
                lock_screw(c,f'{side} {axis} trim {end}',(t,0,low+6) if axis=='X' else (0,t,low+6),
                           axis,1 if t>0 else -1)
        for x in (-17,17):
            c.hole(WEB, (x,49,low+6), 5.5, 18, 'Y')
            c.hole(arm, (x,36,low+6), 5, 15, 'Y')
        # A matched die and backing sleeve slide out through the jet end.
        # Both pressure faces are supported outside the relieved bore.
        upper = side=='Upper'
        c.ring(guide, (0,0,start), 16, 5, 40, ALLOY)
        c.hole(guide,(0,0,start+(-1 if upper else 28)),10,13)
        c.hole(guide,(0,0,start+(-1 if upper else 38)),12,3)
        seat,die,cap=side+' guide sleeve',side+' diamond guide',side+' die retainer'
        z=start+(2 if upper else 36)
        c.ring(seat,(0,0,start+(2 if upper else 28)),10,3,10,STEEL)
        c.hole(seat,(0,0,z-(1 if upper else 0)),6,3)
        c.ring(die,(0,0,z),6,.255,2,CERAMIC)
        # Ø1.5 mouths, 0.8 taper each side, 0.4 mm polished bearing land.
        c.cut_cone(die,(0,0,z-.2),1.81125,.255,1)
        c.cut_cone(die,(0,0,z+1.2),.255,1.81125,1)
        face=start+(0 if upper else 38)
        c.ring(cap,(0,0,face),12,4,2,DRIVE)
        for x in [-4,4]:
            c.hole(cap,(x,0,face+(-1 if upper else .8)),1.5,2.2)
        c.covers.extend([seat,cap])
        if c.slug!='wire-edm-xy':c.covers.append(guide)
    c.stock('edm-spine', 'Wire drive C-frame', '270 × 545 × 16 plate',
            'Mill the 225 × 140 open throat and line-bore the spindle seats.',
            specs={'Clear throat':'225 × 140 mm'}, seat={'Foot':'Three M6 taps at X −185, −90 and 35 on Y 58 mm'},
            bodies=[WEB])
    wet=c.slug=='wire-edm-xy'
    c.stock('edm-die-arm', 'Wire guide cantilever', '50 × 64 × 12 stainless blank',
            'Machine as a matched pair. Align the cartridge bores to the nip tangent.', 1 if wet else 2,
            seat={'Rear face':'Two M5 taps on 34 mm centres', 'Guide':'Ø16.4 mm with four radial M4 taps'},
            bodies=['Upper die arm'])
    if wet:
        c.stock('edm-pan-arm','Lower wire guide and pan support','50 × 64 × 12 stainless blank',
                'Keep the guide datum aligned with the upper arm. Add two M4 pan fixing holes on top.',
                seat={'Rear face':'Two M5 taps on 34 mm centres','Pan':'M4 on 36 mm centers, Y29 mm from wire'},
                bodies=['Lower die arm'])
        c.machined.add('edm-pan-arm')
    c.stock('edm-guide', 'Double-entry diamond wire die', 'PCD · Ø6 × 2 · Ø0.255 land',
            'Request a matched pair of polished dies. Agree bore tolerance, edge radii and runout with the die supplier against measured wire diameter before machining the sleeves.',2,
            specs={'Wire':'Ø0.25 mm','Guide aperture':'Ø0.255 mm','Bearing length':'0.4 mm',
                   'Entry and exit':'Ø1.5 mouths, 0.8 mm axial relief per side'},
            seat={'Body':'Ø6 × 2 mm, flat annular faces','Datum':'Concentric with X0 Y0'},
            bodies=['Upper diamond guide'])
    c.quoted.add('edm-guide')
    c.quote_notes['edm-guide']='The polished centre land locates the wire. Both mouths open out to reduce edge contact. Supply the sleeve drawing and actual wire tolerance when requesting the two dies.'
    c.stock('edm-guide-sleeve','Stepped diamond die sleeve','Stainless blank · Ø10 × 10',
            'Finish the die recess and outer pilot in one setup. Lap the face to the measured insert thickness. Check seating and free wire passage after tightening.',2,
            seat={'Pilot':'Ø10 × 10 mm','Die seat':'Ø6 × 2 mm on the jet end','Through bore':'Ø3 mm'},
            bodies=['Upper guide sleeve'])
    c.machined.add('edm-guide-sleeve')
    adapter='edm-contact-adapter' if wet else 'edm-guide-adapter'
    c.stock(adapter,'Cross-drilled guide adapter' if wet else 'Diamond guide adapter','Ø16 × 40 stainless blank',
            'Bore the pilot to the matched sleeve and tap for the flush retainer. Reverse the lower adapter.'+
            (' Cross-drill Ø8.2 parallel to X, offset 3.625 mm from the wire and 17 mm from the die face.' if wet else ''),2,
            seat={'Shank':'Ø16 × 40 mm','Seat':'Ø10 × 10 recess behind M12 × 0.5 ring'}, bodies=['Upper guide cartridge'])
    c.stock('edm-die-retainer','Guide retaining ring','M12 × 0.5 brass blank',
            'Fit the flat face toward the die and the two blind pin holes toward the jet. Check that the die sits flat.',2,
            seat={'Clear opening':'Ø4 mm','Thickness':'2 mm','Pin holes':'2 × Ø1.5 × 1.2 deep on Ø8 PCD'},bodies=['Upper die retainer'])
    c.stock('edm-guide-trim','Flat point centring and lock screw','ISO 4026 M4 × 6',
            'Use eight opposed adjusters at the dies, four radial locks at the spool collars and one on the capstan shaft flat.',13,
            seat={'Die travel':'±0.20 mm nominal radial adjustment'}, bodies=['Upper X trim in'])
    c.hole(WEB,(0,49,291),5,18,'Y')
    c.hole(WEB,(0,49,139),5,18,'Y')
    c.machined.update(['edm-spine','edm-die-arm',adapter,'edm-die-retainer'])
    c.use('socket-head-cap', 'm5-25', 'Attach both matched guide arms and the load pin support through the spine.', 8)


def bearing_pair(c, housing, tag, x, y, z, width, group='base'):
    """Two shielded 688ZZs seated from opposite ends against a central web."""
    c.hole(housing,(x,y-1,z),13,width+2,'Y')
    for i, offset in enumerate((0,width-5)):
        c.hole(housing,(x,y+offset-(1-i),z),16,6,'Y')
        c.place_turned('edm','edm-shielded-bearing',f'{tag} bearing {i+1}',(x,y+offset,z),group=group)


def motors(c):
    # Each Ø8 journal is carried by the spine. The flexible coupling sees
    # torque, while the cantilevered reel load stays off the motor shaft.
    for tag,x,z,group in [('Supply',-140,478,'supply'),('Return',-40,58,'collect'),('Pull',16,115,'feed')]:
        bearing_pair(c,WEB,tag,x,50,z,16)
        motor, coupling = tag+' motor', tag+' coupling'
        c.box(motor,(x-21.15,106,z-21.15),(42.3,40,42.3),BED)
        c.join_cyl(motor,(x,104,z),22,2,'Y')
        c.hole(motor,(x,103,z),5.2,4,'Y')
        c.cyl(tag+' motor shaft',(x,82,z),5,24,STEEL,'Y',group)
        c.place_turned('edm','edm-disc-coupling',coupling,(x,67,z),group=group)
        for n,(dx,dz) in enumerate([(-15.5,-15.5),(15.5,-15.5),(-15.5,15.5),(15.5,15.5)],1):
            u,v = x+dx,z+dz
            c.hole(WEB,(u,49,v),3.4,18,'Y')
            c.hole(WEB,(u,49,v),6.4,6,'Y')
            c.hole(motor,(u,105,v),3,5.5,'Y')
            c.place_turned('edm','edm-drive-spacer',f'{tag} spacer {n}',(u,66,v))
            c.place_turned('edm','edm-drive-screw',f'{tag} motor screw {n}',(u,55,v))
    c.use('nema17-stepper','s42p3-40-31-22-2-4p5-5-24-15-0p5-0',
          'One pull motor and two controlled reel drives. Allow the 40 mm maximum housing length and check both reel torques.',3)
    c.stock('edm-disc-coupling','Double-disc shaft coupling','STEPPERONLINE MP1926-5-8',
            'Connect each Ø5 motor shaft to the Ø8 bearing journal. Confirm hub insertion before tightening.',3,
            specs={'Envelope':'Ø19 × 26 mm','Rated torque':'1 N·m'},seat={'Bores':'Ø5 and Ø8 mm'})
    c.stock('edm-drive-spacer','Motor stand-off tube','Ø8 aluminium round bar',
            'Face twelve spacers to matching lengths for three four-post mounts.',12,
            seat={'Tube':'Ø8 × 40 mm with a Ø3.4 through hole'})
    c.machined.add('edm-drive-spacer')
    c.stock('edm-drive-screw','M3 long motor mounting screw','DIN 912 M3×55 12.9 · EAN 8056689088350',
            'Seat in the 5 mm deep front counterbores and pass through the stand-offs into the motor face.',12,
            seat={'Stack':'11 mm web + 40 mm spacer + 4 mm engagement'})
    c.stock('edm-shielded-bearing','688ZZ miniature bearing','EZO S688ZZ',
            'Use a pair in each free roller and a pair in each of three drive seats. The open 688 has a different width.',12,
            specs={'Dimensions':'8 × 16 × 5 mm','Closure':'Two shields'},
            seat={'Housing':'Two opposing Ø16 × 5 mm seats with a Ø13 relief','Journal':'Ø8 mm'})


def reels(c):
    for tag, x, z, group in [('Supply',-140,478,'supply'),('Return',-40,58,'collect')]:
        def ring(suffix, y, od, bore, width, color):
            name = tag+' '+suffix
            c.ring(name, (x,y,z), od, bore, width, color, 'Y', group)
            return name
        arbor = tag+' arbor'
        c.cyl(arbor, (x,-72,z), 15.98, 121, STEEL, 'Y', group)
        c.join_cyl(arbor, (x,49,z), 10, 1, 'Y')
        c.join_cyl(arbor, (x,50,z), 8, 28, 'Y')
        rear_clamp = ring('collar', 39, 28, 16, 10, DRIVE)
        clamp = ring('face clamp',-71,28,16,10,DRIVE)
        for name,y in [(clamp,-66),(rear_clamp,44)]:
            c.hole(name,(x,y,z+7),4,8)
            lock_screw(c,name+' screw',(x,y,z+7.99),group=group)
        core = ring('core', -51, 63, 16, 80, BED)
        winding = ring('winding', -6, 79.75, 63, 12, BRASS if group=='supply' else COPPER)
        # The standard 80 mm winding barrel is far too wide for the short
        # approach to the first guide. Removable cheeks confine the pack to
        # +/-6 mm either side of the pass plane on this short-run system.
        front_spacer = ring('front pack spacer',-51,69,63.2,41,ALLOY)
        back_spacer = ring('rear pack spacer',10,69,63.2,19,ALLOY)
        cheek = ring('front pack cheek',-10,92,63.2,4,ALLOY)
        ring('rear pack cheek',6,92,63.2,4,ALLOY)
        rear = ring('rear flange', 29, 100, 16, 10, BED)
        front = ring('front flange', -61, 100, 16, 10, BED)
        for dx,dz in [(34,0),(-34,0),(0,-34),(0,34)]:
            c.hole(front, (x+dx,-62,z+dz), 20, 12, 'Y')
        c.covers.append(front)
        if group=='supply':
            for slug,part,length,od,qty in [('front',front_spacer,41,69,2),('rear',back_spacer,19,69,2),('cheek',cheek,4,92,4)]:
                key='edm-pack-'+slug
                c.stock(key,'K100 removable winding '+('cheek' if slug=='cheek' else slug+' spacer'),
                        f'POM · Ø{od} × {length} mm',
                        'Fit over a removable-flange Ø63 barrel. Stack 41, 4, 12 clear, 4 and 19 mm front to back. Break sharp edges toward wire.',qty,
                        seat={'Bore':'Ø63.2 mm','Width':f'{length} mm'},bodies=[part])
                c.machined.add(key)
            c.stock('edm-wire-k100', 'AC Brass 900 wire on transfer reel', 'GF AC Brass 900 · 950-302-120',
                    'Order Ø0.25 mm brass wire on a 5 kg P5 delivery spool. Transfer a partial winding onto the K100 before installation.',
                    specs={'Installed reel':'K100','Wire':'Ø0.25 mm'},seat={'Delivery':'P5 does not fit the K100 spindle'},
                    bodies=[winding])
            c.stock('edm-reel-arbor', 'K100 reel spindle', 'Ø16 × 150 steel blank',
                    'Turn the bearing journal and fit removable end stops to retain each spool.', 2,
                    seat={'Reel':'Ø15.98 mm nominal','Bearing and coupling':'Ø8 × 28 mm'}, bodies=[arbor])
            c.machined.add('edm-reel-arbor')
            c.stock('edm-reel-clamp','K100 face clamp','Ø28 × 10 steel blank',
                    'Square both faces to the Ø16 bore. Locate the spool between paired collars and secure with radial M4 screws.',4,
                    seat={'Clamp span':'100 mm','Bore':'Ø16 mm'},bodies=[clamp])
            c.machined.add('edm-reel-clamp')
        else:
            c.stock('edm-empty-k100', 'K100 transfer and collection spool', 'bedra K100 · DIN 100',
                    'Specify removable-flange K100 reels for supply and collection. Confirm disassembly and barrel diameter before ordering the spacer set.',2,
                    specs={'Overall':'Ø100 × 100 mm','Winding width':'80 mm bare, 12 mm with inserts'},
                    seat={'Bore':'Ø16 mm', 'Core':'Ø63 mm'}, bodies=[core,rear,front])


def tensioner(c):
    # A stationary instrumented pin senses the sum of the two vertical
    # strand forces. No sliding seals, transfer spring or changing wire gap.
    block='Load pin support'
    c.box(block,(-99,16,328),(48,34,36),LINK)
    c.hole(block,(-75,15,346),16,36,'Y')
    c.hole(WEB,(-75,49,346),5,18,'Y')
    for x in (-92,-58):
        for z in (335,357):
            c.hole(block,(x,36,z),5,15,'Y')
            c.hole(WEB,(x,49,z),5.5,18,'Y')
            screw=f'Load support bolt {x} {z}'
            c.cyl(screw,(x,41,z),5,25,STEEL,'Y')
            c.join_cyl(screw,(x,66,z),8.5,5,'Y')
    pin='Load roller transducer'
    c.cyl(pin,(-75,-7,346),8,14,STEEL,'Y')
    c.join_cyl(pin,(-75,7,346),11,5,'Y')
    c.join_cyl(pin,(-75,12,346),30,4,'Y')
    c.join_cyl(pin,(-75,16,346),16,34,'Y')
    c.hole(pin,(-75,-8,346),5,12,'Y')
    c.hole(pin,(-75,43,346),3,8,'Y')
    c.cyl('Load pin lead',(-75,43,346),3,31,BED,'Y')
    for x in (-87,-63):
        c.hole(pin,(x,11,346),3.4,6,'Y')
        c.hole(block,(x,15,346),3,12,'Y')
        bolt=f'Load pin screw {x}'
        c.cyl(bolt,(x,12,346),3,12,STEEL,'Y')
        c.join_cyl(bolt,(x,9,346),5.5,3,'Y')
    c.cyl('Load bearing retainer',(-75,-8,346),5,10,STEEL,'Y')
    c.join_cyl('Load bearing retainer',(-75,-13,346),8.5,5,'Y')
    c.ring('Load end washer',(-75,-8,346),10,5.3,1,ALLOY,'Y')
    # Shoulder, washer and inner race spacer form a stack independent of
    # the spinning outer races. Clamp only the stationary races.
    c.ring('Load journal spacer',(-75,-2,346),10.8,8.1,4,ALLOY,'Y')
    c.stock('edm-dancer','Fixed tension transducer mount','48 × 34 × 36 mm aluminium blank',
            'Register the pin with its measuring direction vertical. Clamp the mount to the spine and route the signal through the rear clearance.',
            seat={'Pin':'Ø16 through on X−75 Z346 mm','Flange':'M3 on 24 mm centres','Frame':'Four M5 on 34 × 22 mm centres'},bodies=[block])
    c.stock('edm-dancer-axle','Instrumented tension roller pin','Cantilever load pin · 0–50 N radial',
            'Request a calibrated cantilever load pin and matched bridge amplifier. Confirm bending span, deflection, thermal drift and mechanical overload limit.',
            specs={'Measured direction':'+Z at Y0','Requested range':'0 to 50 N radial'},
            seat={'Shoulder':'Ø11 at Y7','Journal':'Ø8 × 14 mm','Mount':'Ø30 flange and Ø16 pilot, axial lead'},bodies=[pin,'Load pin lead'])
    c.quoted.add('edm-dancer-axle')
    c.quote_notes['edm-dancer-axle']='The measuring direction is keyed by two flange screws. Tare the supported pulley before applying tension. Request the supplier calibration for this load plane.'
    c.stock('edm-pin-spacer','Load roller inner race spacer','Ø11 × 4 stainless blank',
            'Match the axial separation of the two inner races and confirm free rotation after tightening.',
            seat={'Bore':'Ø8.1 mm','Outside':'Ø10.8 mm'},bodies=['Load journal spacer'])
    c.machined.update(['edm-dancer','edm-pin-spacer'])
    c.screws('m3-12',2,'Secure the sensor flange on the 24 mm pitch.')
    c.screws('m5-10',1,'Retain the measuring roller by the inner rings only.')
    c.stock('edm-pin-washer','Load pin end washer','Ø10 × 1 mm stainless',
            'Seat against the front inner race without touching the roller hub.',
            seat={'Bore':'Ø5.3 mm'},bodies=['Load end washer'])
    c.machined.add('edm-pin-washer')


def rollers(c):
    # Radius at the wire centre equals tread radius plus 0.125 mm.
    for tag,x,z,d,group in [('Guide',-25,478,49.75,'crown'),('Dancer',-75,346,49.75,'dancer'),
                             ('Capstan',16,115,31.75,'feed'),('Pinch',-12,115,23.75,'nip')]:
        drum = tag+' roller'
        axle = tag+' axle'
        driver = group=='feed'
        mobile = group=='dancer'
        if not mobile:
            c.cyl(axle, (x,-13,z), 8, 91 if driver else 88, STEEL, 'Y', 'feed' if driver else 'base')
        c.cyl(drum, (x,-7,z), d, 14, RUBBER if group=='nip' else DRIVE, 'Y', group)
        if d>40:
            for y in (-7,.225):
                c.join_cyl(drum,(x,y,z),50.75,6.775,'Y')
        if driver:
            c.hole(drum,(x,-8,z),8,16,'Y')
            c.hole(drum,(x,4,z+3),4,14)
            c.cut(axle,(x-3,1,z+3.5),(6,6,1))
            lock_screw(c,'Capstan lock screw',(x,4,z+3.5),group='feed')
        else:
            bearing_pair(c,drum,tag,x,-7,z,14,group)
            if not mobile:
                c.join_cyl(axle,(x,45,z),14,5,'Y')
                c.ring(tag+' retaining nut',(x,66,z),14,8.1,6.5,STEEL,'Y')
        if group!='nip':
            c.hole(drum, (x+d*.32,-8,z), d*.16, 16, 'Y')
        if d>40:
            c.ring(tag+' hub', (x,-11,z), 20, 12, 4, ALLOY, 'Y',group)
            for side,y in [('outer',-7),('inner',7)]:
                c.ring(tag+' '+side+' cheek', (x,y if y>0 else y-1,z), 53, 22, 1, DRIVE, 'Y', group)
            continue
        c.stock('edm-'+group+'-roller', tag+' wire roller',
                'Ø32 capstan' if driver else 'Ø24 pressure wheel',
                ('Secure the roller to the drive journal.' if driver else
                 'Fit a pair of 688ZZ bearings and adjust the stud position for nip preload.'),
                specs={'Wire centre radius':f'{16 if driver else 12} mm','Face width':'14 mm'},
                seat={'Shaft':'Ø8 mm through' if driver else 'Two Ø16 × 5 bearing seats', 'Running OD':f'{d} mm'}, bodies=[drum])
        c.machined.add('edm-'+group+'-roller')
    c.stock('edm-return-pulley','Wire return pulley','Ø50 pitch pulley',
            'Match the guide and dancer wheels. Seat two shielded bearings in each pulley.', 2,
            specs={'Pitch':'Ø50 mm at the wire', 'Face width':'14 mm','Groove':'Ø49.75 root × 0.45 mm wide on Y0'}, seat={'Axle':'Ø8 mm','Bearing pockets':'Two Ø16 × 5 mm'},
            bodies=['Guide roller','Guide hub','Guide outer cheek','Guide inner cheek'])
    c.machined.add('edm-return-pulley')
    c.stock('edm-axle','Capstan spindle','Ø8 × 91 steel blank',
            'Align the milled flat to the capstan lock screw and leave 11 mm inside the coupling.',
            seat={'Diameter':'8 mm','Flat':'0.5 mm deep × 6 mm long, centred 17 mm from the roller end'},bodies=['Capstan axle'])
    c.stock('edm-stud','Return and pinch roller stud','Ø14 × 88 steel blank',
            'Turn two stepped idler pins. Thread the rear 9 mm M8 to locate each stud through the clearance hole.',2,
            seat={'Shoulder':'Ø14 × 5 mm','Shaft':'Ø8 mm'},bodies=['Guide axle'])
    c.use('hex-nut','m8','Lock each adjustable stud against the spine.',2)
    c.machined.update(['edm-axle','edm-stud'])


def straightener(c):
    """Pass-line setting of two orthogonal staggered five-roll cassettes."""
    for axis,top,corner,size,fix in [
        ('Y',435,(-17,5,377),(34,45,67),[(-11,382),(11,439)]),
        ('X',363,(5,-17,306),(12,67,67),[(11,314),(11,365)]),
    ]:
        mount = axis+' straightener carrier'
        c.box(mount,corner,size,FRAME)
        for x,z in fix:
            c.hole(mount,(x,37,z),4,14,'Y')
            c.hole(WEB,(x,49,z),4.5,18,'Y')
        slug = 'edm-roll-block-'+axis.lower()
        c.stock(slug,axis+'-axis straightener carrier',' × '.join(map(str,size))+' aluminium blank',
                'Drill the staggered eccentric seats. Start with each journal outboard of its socket. Clock inward for the required bend and retain after proving the setting.',
                seat={'Roll pitch':'12 mm vertically, 12 mm across','Rear fixing':'Two M4 taps'},bodies=[mount])
        c.machined.add(slug)
        for i in range(5):
            sign = 1 if i%2 else -1
            z = top-12*i
            def point(u,offset=0):
                v = sign*6+offset
                return (v,u,z) if axis=='Y' else (u,v,z)
            key = 'roll'+axis+str(i+1)
            tag = axis+' roll '+str(i+1)
            # The tangent velocities at the wire point down in both banks.
            ratio = sign*(1 if axis=='X' else -1)*16/6
            c.joint(key,tag+' spin',axis,point(0),[a*ratio for a in c.joints['feed']['values']])
            c.couplings[key] = 'feed'
            c.hole(mount,point(4,-sign*.25),6,12,axis)
            c.cyl(tag+' stud',point(-3),3,8,ALLOY,axis)
            c.join_cyl(tag+' stud',point(-3),4.2,1,axis)
            c.join_cyl(tag+' stud',point(2),4.2,3,axis)
            c.join_cyl(tag+' stud',point(5,-sign*.25),6,10,axis)
            c.place_turned('edm','edm-roll-bearing',tag+' bearing',point(-2),axis,key)
            c.cyl(tag,point(-2),11.75,4,DRIVE,axis,key)
            for u in (-2,.20):
                c.join_cyl(tag,point(u),13,1.8,axis)
            c.hole(tag,point(-3),8,6,axis)
            c.hole(tag,point(-3,sign*5),1,6,axis)
    c.stock('edm-straightening-roll','Grooved wire straightener roll','Ø13 polished tool steel blank',
            'Grind and polish the groove and round both entry edges. Install one 693ZZ in each roll.',10,
            specs={'Groove':'Ø11.75 root, 0.40 mm wide','Pitch radius':'6 mm for Ø0.25 wire'},
            seat={'Bearing':'Ø8 × 4 mm through seat'},bodies=['Y roll 1'])
    c.stock('edm-roll-stud','Offset straightener pin','Ø6 × 18 steel blank',
            'Turn the Ø3 journal 0.25 mm off the shank axis. Fit the bearing and swage the exposed end to form the retaining head.',10,
            seat={'Stem':'Ø6 × 10 mm','Journal':'Ø3 × 4 mm'},bodies=['Y roll 1 stud'])
    c.stock('edm-roll-bearing','Straightener miniature bearing','EZO 693ZZ',
            'Fit one shielded bearing to each grooved wheel. Clamp the inner ring only.',10,
            seat={'Size':'3 × 8 × 4 mm'})
    c.machined.update(['edm-straightening-roll','edm-roll-stud'])
    c.use('socket-head-cap','m4-25','Bolt the two straightener blocks through the spine.',4)


def reel_sensing(c):
    # Both heads look along +X at the wire pack, well inside the flanges.
    for tag,x,z in [('Supply',-202,478),('Return',-102,58)]:
        arm = tag+' sensor rail'
        c.box(arm,(x-7,-10,z-12),(4,60,24),STEEL)
        for h in (-7,7):
            c.hole(arm,(x-5,38,z+h),2.5,13,'Y')
            c.hole(WEB,(x-5,49,z+h),2.8,18,'Y')
            c.cyl(f'{tag} rail screw {h}',(x-5,41,z+h),2.5,25,BED,'Y')
            c.join_cyl(f'{tag} rail screw {h}',(x-5,66,z+h),4.5,2.5,'Y')
        c.box(tag+' range board',(x-3,-6.35,z-8.89),(1.6,12.7,17.78),DRIVE)
        c.box(tag+' range head',(x-1.4,-2.2,z-1.2),(1.4,4.4,2.4),RUBBER)
        c.hole(WEB,(x-1,49,z+6),3.2,18,'Y')
        c.cyl(tag+' signal cable',(x-1,6.35,z+6),2.4,66,BED,'Y')
    c.stock('edm-pack-sensor','Reel winding radius sensor','Pololu 3692 · VL53L4CD',
            'Use separate sensor channels. Calibrate each optical origin against an empty core and check return quality on the actual wire.',2,
            specs={'Carrier':'12.7 × 17.78 mm','Resolution':'1 mm, coarse radius tracking only'},
            seat={'Optical origin':'62 mm from the reel axis, aimed radially at Y0'},bodies=['Supply range board','Supply range head'])
    c.stock('edm-range-rail','Reel sensor bracket','4 × 60 × 24 aluminium blank',
            'Mount the insulated board on the inner face. Route the sensor lead behind the web and leave the winding path clear.',2,
            seat={'Rear fixing':'Two M2.5 holes on 14 mm centres'},bodies=['Supply sensor rail'])
    c.stock('edm-range-screw','Reel sensor bracket screw','ISO 4762 M2.5 × 25',
            'Secure each sensor support with two screws through the rear web.',4,
            seat={'Thread engagement':'9 mm'},bodies=['Supply rail screw 7'])
    c.machined.add('edm-range-rail')


def wire(c):
    # Both fixed vertical runs are tangent from centre-height to centre-height.
    for tag,x in [('Down',-100), ('Up',-50)]:
        c.cyl(tag+' fixed strand', (x,0,346), .25, 132, WIRE)
        eye=tag+' fairlead'
        c.ring(eye,(x,0,418),12,.8,10,CERAMIC)
        c.cut_cone(eye,(x,0,423.5),.8,10.8,5)
        c.cut_cone(eye,(x,0,417.5),10.8,.8,5)
    c.box('Fairlead bridge', (-112,-9,420), (74,59,6), FRAME)
    for x in (-100,-50):
        c.hole('Fairlead bridge', (x,0,419), 12, 8)
    for x in (-105,-45):
        c.hole('Fairlead bridge',(x,38,423),3,13,'Y')
        c.hole(WEB,(x,49,423),3.4,18,'Y')
        bolt=f'Fairlead screw {x}'
        c.cyl(bolt,(x,41,423),3,25,STEEL,'Y')
        c.join_cyl(bolt,(x,66,423),5.5,3,'Y')
    c.screws('m3-25',2,'Fix the wire fairlead plate through the spine.')
    c.stock('edm-fairlead','Bell-mouth wire fairlead','Ø12 × 10 polished ceramic',
            'Polish both flares through the throat. Secure at the measured pitch without edge loading.',2,
            seat={'Bore':'Ø0.8 mm','Entry and exit':'90° cones with 1 mm straight throat'},bodies=['Down fairlead'])
    c.machined.add('edm-fairlead')
    c.stock('edm-fairlead-plate','Wire fairlead plate','74 × 59 × 6 plate',
            'Bore at the two wire tangents and secure the rear edge to the spine.',
            seat={'Eyes':'Ø12 seats on 50 mm centres','Mount':'M3 on 60 mm centres'}, bodies=['Fairlead bridge'])
    c.machined.add('edm-fairlead-plate')
    for name,x,z,bottom in [('Dancer wrap',-75,346,True), ('Return wrap',-25,478,False)]:
        c._new(name, WIRE, 'base', 'torus', major=25, minor=.125, center=(x,0,z))
        c.rotate(name, 90, 'X', (x,0,z))
        c.cut(name, (x-26,-1,z if bottom else z-26), (52,2,26))
    c.cyl('Cutting strand', (0,0,58), .25, 420, WIRE)


def table(c):
    # Keep both stages to the right of the wire path. Even at the nearest
    # X setting the fixture post stays beyond the edge of the C-frame.
    linear(c,'y','Table cross feed','Y',[0,18,-18,-18,18,18,0])
    linear(c,'x','Table traverse','X',[0,25,25,-25,-25,25,0],'y')
    lsq(c, 'Y', (150,0,3), 'Y', 75, 'y')
    lsq(c, 'X', (150,0,48.5), 'X', 75, 'x','y')
    base,post,deck = 'Base plate','Fixture riser','Window fixture'
    c.box(base, (-230,-105,-22), (585,310,25), BED)
    for x in (-185,-90,35):
        c.hole(base, (x,58,-23), 6.6, 27)
        c.hole(base, (x,58,-23), 11, 8)
    for x in (-215,340):
        for y in (-90,190):
            c.hole(base, (x,y,-23), 9, 27)
    c.box(post, (118,-32,94), (64,64,84), FRAME, 'x')
    c.box(deck, (-63,-57,178), (245,114,16), STEEL, 'x')
    c.cut(deck, (-46,-40,177), (92,80,18))
    for i in (-1,1):
        for j in (-1,1):
            c.hole(base, (150+25*i,12.5*j,-11), 6, 15)
            c.hole(post, (150+25*i,25*j,93), 6.6, 86)
            c.hole(post, (150+25*i,25*j,101), 11, 78)
            c.hole(post, (150+12.5*i,25*j,165), 6, 14)
            c.hole(deck, (150+12.5*i,25*j,177), 6.6, 18)
            c.hole(deck, (54*i,48*j,177), 6, 18)
            c.hole(deck, (54*i,16*j,177), 6, 18)
    c.stock('edm-bed', 'Wire EDM ground base', '585 × 310 × 25 tooling plate',
            'Grind the locating face. Drill the spine row and tap the Y stage pattern from the same datum.',
            seat={'Axis':'M6 on 50 × 25 mm centred at X150 Y0','Spine':'Three Ø6.6 holes on Y58'},
            bodies=[base])
    c.use('stage-x-lsq075a','default','Buy two complete 75 mm stages with integrated recirculating ball guides and precision lead screws. Stack at 90°.',2)
    c.orders['stage-x-lsq075a']='Zaber X-LSQ075A'
    c.stock('edm-riser','Wire table fixture riser','64 × 64 × 84 aluminium blank',
            'Counterbore through the riser to leave a 7 mm web. Tap the separate top pattern M6.',
            seat={'Foot':'50 × 50 mm','Top':'25 × 50 mm'}, bodies=[post])
    c.stock('edm-fixture','Open wire-cut fixture','245 × 114 × 16 aluminium plate',
            'Mill the clear window and tap both clamping rails for light test coupons.',
            specs={'Clear window':'92 × 80 mm','Work plane':'194 mm above Z datum'},
            seat={'Clamp holes':'M6 on X ±54 mm with 32 mm spacing','Riser':'Four Ø6.6 holes on 25 × 50 mm'},
            bodies=[deck])
    c.machined.update(['edm-bed','edm-riser','edm-fixture'])
    c.use('socket-head-cap','m6-12','Fasten both slide beds and the counterbored riser foot. Check the supplier thread depth.',12)
    c.use('socket-head-cap','m6-25','Attach the window fixture to the riser.',4)
    c.use('socket-head-cap','m6-30','Bolt the spine from the counterbores beneath the tooling plate.',3)
    c.specs.update({'Sample path':'50 × 36 mm rectangle with lead-in and return',
                    'XY stage travel':'75 mm per axis, motion limited here to X ±25 and Y ±18 mm',
                    'Window':'92 × 80 mm, lower guide ends 5 mm beneath fixture',
                    'Screw lead':'1.27 mm per revolution on each stage'})
    c.seat.update({'Mount':'Four Ø9 holes on a 555 × 280 mm rectangle',
                   'Stack':'Y at X150 Y0, Z3 mm. X stage starts at Z48.5 mm.',
                   'Workholding':'Check overhung load, fixture deflection and clamp clearance before sizing the axes.',
                   'Process equipment':'Reserve a separate certified EDM process package, dielectric return and guarded wet zone. Dry stages require isolation.'})


def assembly(machine):
    c = Cell('wire-edm-xy' if machine else 'edm-dancer-feed',
             'XY wire EDM with measured pay-off tension' if machine else 'Wire EDM feed with a load roller',
             ('A pair of screw slides moves an open fixture around a stationary vertical wire. ' if machine else '')+
             'A torque-controlled supply spindle feeds a grooved measuring roller, two perpendicular banks of five straightening rolls and paired diamond guides. A powered nip draws the wire into a separate take-up reel.',
             'Check travel and workholding for small conductive coupons.' if machine else
             'Integrate the short-run wire path and tension sensor with a separate work stage.',
             'Turn the capstan to drive the entire wire path. The passive lower U-turn transfers the upward force of both wire legs to a fixed measuring pin. A separate controller must trim the braking torque on the supply motor from this reading.',
             ['EDM','WEDM','wire cut','K100','wire straightener','load cell','load pin','tension','електроерозійна різка','подача дроту','натяг дроту','рихтування дроту','випрямляч дроту','проволока'])
    c.covers = []
    c.orders = {'nema17-stepper':'STEPPERONLINE 17HS15-1504S-X1','hex-nut':'ISO 4032 M8'}
    c.machine = dict(area='50 × 36 mm' if machine else 'Ø0.25 mm · K100',
                     drive='XY screws + capstan' if machine else 'Capstan + tension sensor',
                     application='Wire EDM' if machine else 'Wire transport')
    c.phases = (['Lead in','Right edge','Lower edge','Left edge','Close rectangle','Return'] if machine else
                [f'Draw to {i*60}°' for i in range(1,7)])
    c.specs = {'Transport':'100.53 mm per capstan turn at 16 mm wire centre radius',
               'Wire':'Ø0.25 mm brass, 91 mm between diamond land centres',
               'Load roller':'180° wrap on Ø50 pitch. Two 132 mm wire spans, centred at X−100 and X−50 mm.',
               'Straightener':'5 + 5 grooved rolls, 12 mm pitch, 0.25 mm eccentric adjustment',
               'Nip':'Ø31.75 drive wheel and Ø23.75 compliant wheel on 28 mm centres at first contact',
               'Reels':'K100 with a 12 mm winding channel at Y0 and a 40 mm nominal radius'}
    c.seat = {'Wire datum':'X0 Y0, land centres at Z170 and Z261 mm. Retainer faces at Z173 and Z258 mm.',
              'Spine':'Three M6 holes at X −185, −90 and 35 mm on Y58, bottom face Z3',
              'Wire model':'Steady transport at centred take-off, 40 mm pack radii and neutral straightening rolls. The two U-turns have full half-circle contact and no variable spans.',
              'Force calibration':'Tare the unloaded measuring roller. With vertical legs and low bearing drag the mean line tension is half the net upward force. Check the actual tension at the dies independently because the rolls add drag.',
              'Reel correction':'For each reel subtract the filtered range in mm from the calibrated 62 mm standoff. Average over a revolution and check both sensor beams clear the inserted cheeks.',
              'Feed law':'Set line speed with the draw wheel. The nominal speed of each reel in rad/s is line speed in mm/s divided by its measured pack radius in mm.',
              'Tension loop':'Use a torque-capable spindle drive. At steady speed initial resisting torque in N·m equals measured radius in metres times the target tension in N. Reduce braking on high tension. Limit take-up torque independently to avoid pulling through the nip.',
              'Limits':'The linked CAD ratios represent one operating point. External controls, regenerative braking, tension feedback and winding distribution require physical validation. Monitor the narrow take-up pack and stop before piling or flange contact.'}
    c.steps = (['Locate the spine and Y axis on the base. Stack X at right angles and centre both saddles.',
                'Bolt the riser to X through its deep counterbores and align the window centre to the wire.'] if machine else
               ['Secure the spine to a flat base with space behind for the reel and capstan units.'])
    c.steps.extend(['Fit two 688ZZ bearings per drive and per free roller. Mount each motor on four spacers and align the couplings.',
                    'Fit the removable K100 winding cheeks. Check face runout and calibrate both radius heads before transferring a short winding onto the supply core.',
                    'Mount the load pin with its sensitivity axis vertical. Route the shielded lead out the rear. Measure unloaded zero and calibrate the roller against a known radial load.',
                    'Insert the stepped sleeves with their recesses facing the cut. Seat the matched dies, fit the two-pin retainers and centre both apertures with the opposed screw pairs.',
                    'Route wire down the left eye, under the measuring roller, up the right eye and over the return wheel. Confirm both runs seat in the centre grooves.',
                    'Thread both roll banks at neutral. On a sample adjust the alternating offsets in each plane, reducing the bend toward the exit. Check residual curvature before locking.',
                    'Pass the wire through both dies and the nip. Set eccentric pressure for traction without flattening. Check 100.53 mm travel per turn and inspect the strand for marks.',
                    'Compare half the tared load signal with a strand gauge near the cutting guides. Check the radius correction, torque limits and wire break response before commissioning.'])
    motion(c)
    frame(c)
    motors(c)
    reels(c)
    reel_sensing(c)
    tensioner(c)
    rollers(c)
    straightener(c)
    wire(c)
    if machine:
        table(c)
        from machine_water import install
        install(c)
        c.principle=c.principle.replace('feed and dancer controls','capstan control')
    return c


def designs():
    yield assembly(True)
    yield assembly(False)
