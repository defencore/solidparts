"""Reusable mill stages. Rotary fixtures share a centered 25 mm table grid."""
from itertools import product
from math import asin, cos, pi, sin, tau
from cell import Cell

BED, DARK, GUIDE, STEEL = '#425568', '#24303b', '#8096aa', '#bacbd7'
BLUE, ORANGE, GOLD = '#277d9c', '#dd7038', '#cc9a47'
STEPPER = 's57p3-82-47p14-38p1-1p6-4p8-5p2-8-21-15-0p5-0'


def item(c, key, name, code, note, bodies, qty=1, made=False, **seat):
    slug = 'fixture-cnc-' + key
    c.stock(slug, name, code, note, qty, bodies=bodies, seat=seat)
    if made:
        c.machined.add(slug)


def pcd(c, name, x, y, z, axis, pitch, diameter, depth, n=6, offset=0):
    for i in range(n):
        t = tau*i/n + offset
        u, v = pitch*cos(t)/2, pitch*sin(t)/2
        base = (x,y+u,z+v) if axis=='X' else (x+u,y+v,z)
        c.hole(name, base, diameter, depth, axis)


def motor(c, x, y, z, group, bracket):
    c.use('nema23-stepper', STEPPER, 'Match the 8 mm shaft, 38.1 mm register and driver current to the selected stepper.')
    c.box('Stepper case', (x-82,y-28.65,z-28.65), (77.2,57.3,57.3), DARK)
    c.box('Front bell', (x-4.8,y-28.65,z-28.65), (4.8,57.3,57.3), GUIDE)
    c.join_cyl('Front bell', (x-.5,y,z), 38.1, 2.1, 'X')
    c.cyl('Stepper shaft', (x+1.6,y,z), 8, 19.4, STEEL, 'X', group)
    c.cut('Stepper shaft', (x+6,y-5,z+3.5), (16,10,1))
    c.hole(bracket, (x-1,y,z), 38.3, 10, 'X')
    for dy,dz in product((-23.57,23.57), repeat=2):
        c.cut('Stepper case', (x-83,y+dy-5.5,z+dz-5.5), (79,11,11))
        c.hole('Front bell', (x-5,y+dy,z+dz), 5.2, 6, 'X')
        c.hole(bracket, (x-1,y+dy,z+dz), 5, 10, 'X')
    c.use('socket-head-cap','m5-10','Attach the stepper flange to the tapped motor plate.',4)


def baseplate(c, seats):
    c.box('Fixture base', (-220,-92,0), (440,184,16), BED)
    for x,y in product((-200,-100,100,200),(-75,75)):
        c.hole('Fixture base', (x,y,-1), 6.6, 18)
    for x,y,h in seats:
        c.hole('Fixture base', (x,y,-1), 6.6, 18)
        c.hole('Fixture base', (x,y,-1), 11, 8)
        c.hole(h, (x,y,15), 6, 15)
    c.seat['Base'] = '440 × 184 × 16 mm, M6 at X ±100 and ±200, Y ±75 mm'
    c.use('socket-head-cap','m6-25','Clamp the base to the 25 mm grid with 9 mm thread engagement.',8)
    c.use('socket-head-cap','m6-20','Fit the upright screws from below before fastening the base.',len(seats))


def timing_loop(c, x, z, spacing):
    # Open belt tangent points. A narrow break at the return tangent allows
    # the two contours to be sketched as one section in the YZ plane.
    r, R = 30/pi, 120/pi
    alpha = asin((R-r)/spacing)
    points = []
    for cy,radius,lo,hi,n in [(0,R,-alpha,pi+alpha,52),(-spacing,r,pi+alpha,tau-alpha,22)]:
        for i in range(n+1):
            t = lo+(hi-lo)*i/n
            points.append((cy,radius,cos(t),sin(t)))
    points.append((-.2,R-.2*sin(alpha),cos(alpha),-sin(alpha)))
    outline = [(-z+(radius+d)*u,cy+(radius+d)*v)
               for d,path in [(1.5,points),(-.20,reversed(points))]
               for cy,radius,u,v in path]
    c.profile('Timing belt', outline, x, 9, DARK)
    c.rotate('Timing belt', 90, 'Y')


def race(c, tag, x, z, inner, outer='base', size=6006):
    # Separately grouped races keep the seals stationary as the journal turns.
    d, D, B, a, b = (30,55,13,37,48) if size==6006 else (12,28,8,16,24)
    p = (x,0,z)
    c.ring(tag+' inner race',p,a,d,B,STEEL,'X',inner)
    c.ring(tag+' outer race',p,D,b,B,GUIDE,'X',outer)
    for name,offset in [(' left seal',.25),(' right seal',B-1.25)]:
        c.ring(tag+name,(x+offset,0,z),b,a+.15,1,DARK,'X',outer)


def bearing_6006(c, tag, qty, note):
    item(c,'6006-rs','Sealed spindle bearing','SKF 6006-2RS1',note,
         [tag+s for s in (' inner race',' outer race',' left seal',' right seal')],qty,
         Shaft='Ø30 mm',Housing='Ø55 mm',Width='13 mm')


def retaining_ring(c, name, x, z, d, D, t, group):
    c.ring(name,(x,0,z),D,d,t,DARK,'X',group)
    c.cut(name,(x-1,-1,z),(t+2,2,D/2+1))


def headstock(c):
    # Retain the outer stack against a housing shoulder. The shaft shoulder,
    # two ground sleeves and a bolted end plate locate the rotating stack.
    c.hole('Headstock',(-137,0,90),48,36,'X')
    c.hole('Headstock',(-137,0,90),55,33,'X')
    for tag,x in [('Rear',-136),('Nose',-117)]:
        race(c,tag,x,90,'spindle')
    bearing_6006(c,'Rear',2,'Seat two Ø30 × 55 × 13 mm sealed bearings in the common Ø55 H7 bore.')
    for key,name,x,d,D,h,group in [
        ('inner','Race spacer',-123,30.1,36,6,'spindle'),
        ('outer','Housing spacer',-123,49,54.9,6,'base'),
        ('hub','Pulley spacer',-144.2,30.1,36,8.2,'spindle')]:
        c.ring(name,(x,0,90),D,d,h,STEEL,'X',group)
        item(c,'a-'+key,name,'C45 · Ø'+str(D)+' × '+str(h)+' mm',
             'Finish both faces in parallel. Match the two 6 mm spacers to avoid unintended bearing preload.',[name],made=True)
    c.ring('Rear cover',(-139,0,90),73,48,3,GUIDE,'X')
    pcd(c,'Rear cover',-140,0,90,'X',65,4.5,5,4,pi/4)
    pcd(c,'Headstock',-137,0,90,'X',65,4,10,4,pi/4)
    item(c,'a-cover','Outer bearing retainer','C45 · Ø73 × 3 mm','Retain only the outer race. Tap four M4 holes in the housing.',['Rear cover'],made=True)
    c.cyl('Backplate',(-166,0,90),30,65,STEEL,'X','spindle')
    c.join_cyl('Backplate',(-104,0,90),36,5,'X')
    c.join_cyl('Backplate',(-100,0,90),80,10,'X')
    c.join_cyl('Backplate',(-91,0,90),55,4.4,'X')
    c.hole('Backplate',(-167,0,90),16,82,'X')
    c.ring('Spindle end cap',(-171.4,0,90),39,16,5,STEEL,'X','spindle')
    pcd(c,'Spindle end cap',-172,0,90,'X',23,4.5,7,3,-pi/2)
    pcd(c,'Backplate',-167,0,90,'X',23,4,11,3,-pi/2)
    item(c,'a-end','Spindle end cap','C45 · Ø39 × 5 mm','Seat on the pulley hub with a 0.4 mm gap to the shaft end.',['Spindle end cap'],made=True)
    c.use('socket-head-cap','m4-10','Retain the two bearing outer rings with the rear cover.',4)
    c.use('socket-head-cap','m4-12','Draw the pulley against the ground spacer with the end cap.',3)
    pcd(c,'Backplate',-101,0,90,'X',66,6.6,12,3)
    pcd(c,'Backplate',-101,0,90,'X',66,11,8,3)
    c.ring('Scroll chuck',(-90,0,90),80,16,50,GUIDE,'X','spindle')
    c.hole('Scroll chuck',(-91,0,90),55.1,4.5,'X')
    pcd(c,'Scroll chuck',-91,0,90,'X',66,6,16,3)
    jaws = []
    for i in range(3):
        name = 'Jaw '+str(i+1)
        jaws.append(name)
        c.box(name,(-40,12,84),(16,25,12),DARK,'spindle')
        c.cut(name,(-33,26,83),(10,12,14))
        c.rotate(name,i*120,'X',(-40,0,90))
        # Rotate the chuck between cuts to place its three key sockets.
        c.hole('Scroll chuck',(-70,0,120),12,11)
        c.rotate('Scroll chuck',120,'X',(-70,0,90))
    c.use('socket-head-cap','m6-16','Fasten the chuck through the counterbores in the backplate.',3)
    item(c,'a-chuck','Three-jaw scroll chuck','WIPRO 75818 · K11-80',
         'Fit the Ø55 rear register and set the jaws for Ø24 stock.',['Scroll chuck',*jaws],
         Register='Ø55 × 3.5 mm',Fixing='3 × M6 on Ø66 mm',Body='Ø80 × 50 mm')


def tailstock(c):
    c.hole('Tailstock',(144,0,90),36,62,'X')
    c.hole('Tailstock',(175,0,107),6,14)
    c.use('flat-point-set-screw','m6-12','Lock the quill from above at X175. Back the screw off before retracting.')
    c.ring('Center quill',(141,0,90),36,23,70,STEEL,'X','quill')
    c.hole('Center quill',(140,0,90),28,11,'X')
    c.hole('Center quill',(184,0,90),28,28,'X')
    c.hole('Center quill',(141.7,0,90),29.4,1.3,'X')
    retaining_ring(c,'Quill ring',141.8,90,23.6,29.4,1.2,'quill')
    c.use('internal-circlip','d28','Retain the front outer race in a Ø29.4 × 1.3 mm groove.')
    c.cone('Live point',(140,0,90),24,.91,20,GOLD,'liveTip')
    c.rotate('Live point',-90,'Y',(140,0,90))
    c.join_cyl('Live point',(139,0,90),16,4,'X')
    c.join_cyl('Live point',(142,0,90),12,52,'X')
    c.join_cyl('Live point',(193,0,90),11.5,4,'X')
    c.join_cyl('Live point',(195.1,0,90),12,3.9,'X')
    retaining_ring(c,'Point ring',194,90,11.5,15.1,1,'liveTip')
    c.use('external-circlip','d12','Retain the point shaft in the Ø11.5 × 1.1 mm groove.')
    for tag,x in [('Point',143),('Quill',186)]:
        race(c,tag,x,90,'liveTip','quill',6001)
    c.ring('Point spacer',(151,0,90),16,12.1,35,GUIDE,'X','liveTip')
    c.use('sealed-ball-bearing','60012rs','Fit sealed Ø12 × 28 × 8 mm bearings around the 35 mm spacer. Allow the rear outer ring to float.',2)
    item(c,'a-center','Sliding center quill','C45 · Ø38 × 72 mm','Turn Ø36 g6. Cut opposed Ø28 H7 seats and the front circlip groove.',['Center quill'],made=True)
    item(c,'a-point','Live center spindle','42CrMo4 · Ø25 × 80 mm','Grind the 60° nose concentric to the two Ø12 seats.',['Live point'],made=True)
    item(c,'a-sleeve','Point bearing spacer','C45 · Ø16 × 35 mm','Finish the Ø12.1 bore and grind both faces parallel.',['Point spacer'],made=True)


def index_drive(c, spacing):
    # Order the pilot-bored pulleys. The installed bores, key and set screw
    # are the secondary operations required on these two specific blanks.
    c.cyl('Input pulley',(-165.1,-spacing,90),13,20.6,GOLD,'X','indexMotor')
    c.join_cyl('Input pulley',(-157.3,-spacing,90),18.34,12.8,'X')
    for x in (-157.3,-145.5):
        c.join_cyl('Input pulley',(x,-spacing,90),23,1,'X')
    c.hole('Input pulley',(-166,-spacing,90),8,23,'X')
    c.hole('Input pulley',(-159.6,-spacing,93),3,5)
    c.use('cup-point-set-screw','m3-4','Lock the bored input hub on the motor shaft flat before mounting the plate.')
    c.cyl('Driven pulley',(-166.4,0,90),45,22.2,ORANGE,'X','spindle')
    c.join_cyl('Driven pulley',(-157.6,0,90),75.63,13.4,'X')
    c.hole('Driven pulley',(-167,0,90),30,24,'X')
    c.cut('Driven pulley',(-167,-4,104),(24,8,4.3))
    c.cut('Backplate',(-167,-4,101),(21,8,6))
    c.box('Pulley key',(-166,-4,101),(20,8,7),STEEL,'spindle')
    c.use('parallel-key-stock','s8-7-50','Cut a 20 mm square-ended key. Mill a 4 mm deep shaft seat and broach the 3.3 mm hub slot.')
    timing_loop(c,-155.4,90,spacing)
    item(c,'a-pinion','Indexer motor pulley','MÄDLER 17022000','Order the 20-tooth HTD 3M blank. Finish Ø6 to Ø8 H7 and tap M3 through the Ø13 hub.',['Input pulley'],Width='9 mm belt',Length='20.6 mm')
    item(c,'a-wheel','Indexer timing wheel','MÄDLER 17028000','Bore the 80-tooth HTD 3M blank from Ø8 to Ø30 H7 and broach the keyway.',['Driven pulley'],Hub='Ø45 mm',Length='22.2 mm')
    item(c,'a-loop','Indexer timing belt','Gates PowerGrip HTD 300-3M-09','Fit a 100-tooth loop over both pulleys.',['Timing belt'],Pitch='3 mm',Width='9 mm')


def indexer():
    c = Cell('mill-a-indexer','A-axis chuck and live center',
        'A 4 to 1 timing drive indexes an 80 mm three-jaw chuck. A sliding quill carries a live center on two sealed bearings.',
        'Set up small shafts for cross holes or flats on a mill with a 25 mm fixture grid.',
        'One motor revolution gives a 90° index. Drive the quill separately to load stock. '
        'The live center follows the supported blank. Jaws hold a fixed diameter. '
        'Belt teeth, rolling elements, lock screws and scroll internals are simplified. Check runout, backlash and holding torque before cutting.',
        ['fourth axis','indexing head','K11-80','поворотна вісь','задня бабка'])
    c.machine = dict(area='Ø24 × 160 mm blank',drive='HTD 3M · 4 to 1',application='Fourth axis')
    c.specs = {'Center height':'90 mm','Drive':'20 and 80 teeth, 300 mm pitch length','Quill retraction':'18 mm'}
    c.seat = {'Chuck':'Ø55 × 3.5 mm register, 3 × M6 on Ø66 mm','Between faces':'160 mm from chuck face to center tip',
              'Spindle':'Ø30 × 55 × 13 mm, two 6006 bearings with matched 6 mm spacers','Quill':'Ø36 H7/g6 slide and two 6001 bearings'}
    c.steps = ['Bore the Ø55 H7 spindle seat from behind and retain a 2 mm front shoulder. Align the Ø36 quill bore at Z90.',
               'Install the bearing pair and matched spacers. Fit the rear cover and insert the preassembled chuck and spindle from the front.',
               'Finish both pulley bores. Fit the 8.2 mm sleeve, key, wheel and end cap. Check freedom of rotation.',
               'Align the pulley midplanes at X−150.9. Set 68.96 mm spacing and adjust belt tension before locking the motor.',
               'Fit both quill circlips, indicate a test bar, lock the quill and verify each quarter turn unloaded.']
    c.phases = ['Quarter turn','Index opposite','Return to datum','Retract center']
    a = [0,90,180,0,0]
    spacing = 68.95895596687751
    c.joint('indexMotor','Index motor','X',(-167,-spacing,90),[4*q for q in a])
    c.joint('spindle','Chuck angle','X',(-40,0,90),a)
    c.joint('quill','Quill retraction','X',(145,0,90),[0,0,0,0,18],kind='slider')
    c.joint('liveTip','Live center','X',(120,0,90),a,parent='quill')
    c.couplings = {'spindle':'indexMotor','liveTip':'indexMotor'}
    c.orders = {'nema23-stepper':'StepperOnline 23HS32-4004S',
                ('sealed-ball-bearing','60012rs'):'SKF 6001-2RSH',
                'parallel-key-stock':'DIN 6880 · 8 × 7 × 50 mm'}
    c.covers = ['Headstock','Timing belt','Tailstock','Center quill','Driven pulley']
    c.box('Headstock',(-136,-38,16),(34,76,111),BLUE)
    c.box('Tailstock',(145,-31,16),(60,62,104),BLUE)
    c.box('Motor plate',(-167,-99,16),(8,60,106),GUIDE)
    motor(c,-167,-spacing,90,'indexMotor','Motor plate')
    seats = [(x,y,'Headstock') for x,y in product((-127,-111),(-28,28))]
    seats += [(x,y,'Tailstock') for x,y in product((157,193),(-21,21))]
    seats += [(-163,y,'Motor plate') for y in (-84,-53)]
    baseplate(c,seats)
    headstock(c)
    tailstock(c)
    index_drive(c, spacing)
    item(c,'a-base','Indexer fixture plate','6082 · 440 × 184 × 16 mm','Counterbore the upright fasteners from below.',['Fixture base'],made=True)
    for key,name,code,note in [('a-head','Headstock','34 × 76 × 111 mm','Bore Ø55 H7 to 32 mm depth and Ø48 through.'),
                               ('a-tail','Tailstock','60 × 62 × 104 mm','Finish the Ø36 sliding bore and tap the M6 quill lock.'),
                               ('a-motor','Motor plate','8 × 60 × 106 mm','Register the motor on the Ø38.3 pilot bore.')]:
        item(c,key,'Indexer '+name.lower(),'6082 · '+code,note,[name],made=True)
    item(c,'a-arbor','Hollow chuck spindle','C45 · Ø85 × 85 mm','Turn the Ø30 seats, chuck register and bearing shoulder concentrically. Cut a square-ended 8 mm keyway.',['Backplate'],made=True)
    return c


def cartridge(c, label, axis, start, parent, rotor, out, mount, plate):
    """FHA mounting surfaces, a visible rotor and the driven output envelope."""
    def at(offset):
        return (start+offset,0,138) if axis=='X' else (0,0,start+offset)

    shell, flange, motor, hub = [label+' '+s for s in ('servo','rim','rotor','output')]
    c.cyl(shell,at(0),106,57,DARK,axis,parent)
    c.join_cyl(shell,at(8),108,43,axis)
    c.join_cyl(shell,at(51),107,6,axis)
    c.hole(shell,at(-1),64,59,axis)
    c.ring(flange,at(57),128,64,6.6,GUIDE,axis,parent)
    c.join_cyl(flange,at(63),105,9.5,axis)
    c.hole(flange,at(62.9),64,11,axis)
    c.hole(flange,at(68),70.5,6,axis)
    c.ring(motor,at(.3),61,18,67.7,GOLD,axis,rotor)
    c.ring(hub,at(68),70,18,10,ORANGE,axis,out)
    c.hole(hub,at(72.5),25,6,axis)
    if axis=='X':
        c.cut(motor,(start,-2,165),(69,4,5))
    else:
        c.cut(motor,(27,-2,start),(5,4,69))
    pcd(c,flange,*at(56),axis,118,5.6,9,offset=pi/6)
    c.hole(mount,at(43),108.4,15,axis)
    pcd(c,mount,*at(43),axis,118,5,15,offset=pi/6)
    pcd(c,hub,*at(70),axis,60,5,9,offset=pi/6)
    # Leave 9 mm of material below the cap, allowing 7 mm insertion into
    # the 8 mm deep output threads. The turned pilot locates the plate.
    c.join_cyl(plate,at(75),24.98,4,axis)
    c.hole(plate,at(74),18,38,axis)
    pcd(c,plate,*at(77),axis,60,5.5,35,offset=pi/6)
    pcd(c,plate,*at(87),axis,60,9.2,25,offset=pi/6)


def trunnion():
    c = Cell('mill-ac-trunnion','A/C tilting rotary table',
        'A hollow servo tilts a cradle supported at both ends. The second servo turns the fixture plate about its own tilted axis.',
        'Locate small parts for multi-face milling or evaluate the clearance of a compact five-axis machine.',
        'Drive each rotor independently. Each output turns in the opposite direction by one hundredth of the input angle. '
        'C moves with A, so the work normal follows the cradle. The example models rigid drive ratios and installation envelopes. '
        'The selected servos have no brake. Provide independent support for the tilt load and protect both servos from chips and coolant. '
        'Check stiffness, cable sweep, work offsets and tool clearance on the actual setup.',
        ['trunnion','5 axis','3+2','harmonic drive','поворотно-похилий стіл'])
    c.machine = dict(area='Ø126 mm face',drive='2 × 100 to 1',application='A/C trunnion')
    c.specs = {'A travel':'−45° to +45°','C example':'0° to 180°','A pivot':'Z138 mm','Table face':'Z150 mm at home'}
    c.seat = {'Workholding':'M6 on a 40 mm square, Ø18 mm center passage','Output pattern':'6 × M5, 8 mm deep on Ø60 mm',
              'Output pilot':'Ø25 H7, 3 mm projection on the mating face','Actuator support':'6 × Ø5.6 mm on Ø118 mm',
              'Outboard support':'Ø30 × 55 × 13 mm, sliding outer ring'}
    c.steps = ['Align the two uprights on a common datum. Set the A centerline 138 mm above the machine table.',
               'Bore the cradle for the C servo. Route its harness with slack for both tilt limits.',
               'Fit the right bearing against the journal shoulder and install its Ø30 circlip. Let the outer race float in the Ø55 H7 bore.',
               'Center the left cheek on the Ø25 A pilot. Fit the six output screws before installing the C plate.',
               'Indicate the C axis, calibrate both pivot offsets and test the angular limits with the tool clear.']
    c.phases = ['Tilt forward','Index on tilt','Reverse tilt','Return to zero']
    a, b = [0,45,45,-45,0], [0,0,90,180,0]
    c.joint('aRotor','A servo rotor','X',(-176,0,138),[-100*q for q in a])
    c.joint('cradle','Cradle tilt','X',(0,0,138),a)
    c.joint('cRotor','C servo rotor','Z',(0,0,40),[-100*q for q in b],parent='cradle')
    c.joint('turntable','Work rotation','Z',(0,0,150),b,parent='cradle')
    c.couplings = {'cradle':'aRotor','turntable':'cRotor'}
    c.orders = {'fha-17c-100':'Harmonic Drive FHA-17C-100-US250'}
    c.covers = ['A servo','C servo','Trunnion plate','Support upright']
    c.box('Drive upright',(-132,-72,16),(13,144,193),BLUE)
    c.box('Support upright',(119,-48,16),(16,96,170),BLUE)
    baseplate(c,[(-125.5,y,'Drive upright') for y in (-58,-22,22,58)]+
                [(127,y,'Support upright') for y in (-35,0,35)])
    c.box('Cradle',(-98,-70,84),(196,140,13),GUIDE,'cradle')
    for x in (-98,84):
        c.join_box('Cradle',(x,-45,96),(14,90,85))
    c.cyl('Trunnion plate',(0,0,118),126,32,STEEL,group='turntable')
    for x,y in product((-20,20),repeat=2):
        c.hole('Trunnion plate',(x,y,134),6,17)
    c.cut('Trunnion plate',(55,-1,148),(10,2,4))
    cartridge(c,'A','X',-176,'base','aRotor','cradle','Drive upright','Cradle')
    cartridge(c,'C','Z',40,'cradle','cRotor','turntable','Cradle','Trunnion plate')
    c.hole('Support upright',(118,0,138),48,18,'X')
    c.hole('Support upright',(120,0,138),55,16,'X')
    race(c,'Outboard',120.5,138,'cradle')
    c.cyl('Cradle journal',(98,0,138),70,10,ORANGE,'X','cradle')
    c.join_cyl('Cradle journal',(107,0,138),36,13.5,'X')
    c.join_cyl('Cradle journal',(120,0,138),30,13.5,'X')
    c.join_cyl('Cradle journal',(133,0,138),28.6,3,'X')
    c.join_cyl('Cradle journal',(135.1,0,138),30,2.9,'X')
    retaining_ring(c,'Journal ring',133.5,138,28.6,35.6,1.5,'cradle')
    pcd(c,'Cradle journal',97,0,138,'X',52,6.6,12,4)
    pcd(c,'Cradle',86,0,138,'X',52,6,13,4)
    c.use('fha-17c-100','default','Fit the US250 version and specify a matching HA-800 series 3C-200 drive separately for each axis.',2)
    bearing_6006(c,'Outboard',1,'Seat the sealed bearing on the Ø30 trunnion journal with the seal clear of the shoulder.')
    c.use('external-circlip','d30','Locate the inner race in the Ø28.6 × 1.6 mm shaft groove.')
    c.use('socket-head-cap','m5-16','Attach the two output faces with 7 mm engagement.',12)
    c.use('socket-head-cap','m5-20','Fasten each support flange on a 118 mm bolt circle.',12)
    c.use('socket-head-cap','m6-16','Bolt the journal to the right cheek on a 52 mm pitch circle.',4)
    for key,name,blank,note in [
        ('base','Fixture base','440 × 184 × 16','Drill the grid and recess the upright screws from below.'),
        ('support','Support upright','16 × 96 × 170','Bore Ø55 H7 to 15 mm and Ø48 through at 122 mm from the lower edge.'),
        ('drive','Drive upright','13 × 144 × 193','Bore Ø108.4 for the actuator body and tap six M5 holes.'),
        ('cradle','Cradle','200 × 140 × 97','Mill the two cheeks and 13 mm floor from one blank. Leave a 3 mm projection for the left pilot.'),
        ('face','Trunnion plate','Ø130 × 36','Turn the locating pilot, counterbore the servo screws to 23 mm and tap four M6 fixture holes 16 mm deep.')]:
        item(c,'ac-'+key,'A/C '+name.lower(),'6082 · '+blank+' mm',note,[name],made=True)
    item(c,'ac-journal','Outboard trunnion journal','C45 · Ø75 × 42 mm','Turn the Ø30 bearing journal concentric to its flange.',['Cradle journal'],made=True)
    return c


def guides(c):
    # HGR20R / HGH20CA, 30 mm installed height. The return passage and
    # race shape are simplified. Seating lands and screw positions are nominal.
    for side,y in [('Front',-60),('Rear',60)]:
        rail=side+' rail'
        c.box(rail,(-210,y-10,44),(420,20,17.5),STEEL)
        c.cut(rail,(-211,y-6,43),(422,12,1.5))
        for sign in (-1,1):
            c.cut(rail,(-211,y+sign*9-1.9,48),(422,3.8,5.5))
            for z in (53.5,59.3):
                c.hole(rail,(-211,y+sign*10.3,z),4,422,'X')
        for x in range(-180,181,60):
            c.hole('Stage bed',(x,y,30),5,15)
            c.hole(rail,(x,y,43),6,20)
            c.hole(rail,(x,y,53),9.5,10)
        for x in (-48,48):
            block=side+(' west' if x<0 else ' east')+' carriage'
            c.box(block,(x-25.25,y-22,48.6),(50.5,44,25.4),STEEL,'saddle')
            c.cut(block,(x-26,y-10.1,53),(52,20.2,8.65))
            c.cut(block,(x-26,y-7.25,48),(52,14.5,5.2))
            c.cut(block,(x-26,y-7,73.6),(52,14,1))
            parts=[block]
            for name,x0 in [(' A',x-38.75),(' B',x+25.25)]:
                cap=block+name
                c.box(cap,(x0,y-21.8,48.8),(13.5,43.6,24),BLUE,'saddle')
                c.cut(cap,(x0-1,y-10.2,48),(15.5,20.4,13.7))
                c.hole(cap,(x0-1,y,67),5,15.5,'X')
                parts.append(cap)
            for dx,dy in product((-18,18),(-16,16)):
                c.hole('Saddle',(x+dx,y+dy,73),5.5,20)
                c.hole('Saddle',(x+dx,y+dy,85),9.5,8)
                c.hole(block,(x+dx,y+dy,68),5,7)
    item(c,'hgr20','HGR20R profile rail · 420 mm','HIWIN HGR20R · H · 420 mm',
         'Specify two cut rails with centered hole pattern.',[rail],2,
         Pattern='7 × Ø6 at 60 mm pitch, E1/E2 30 mm',Section='20 × 17.5 mm',Counterbore='Ø9.5 × 8.5 mm')
    item(c,'hgh20ca','HGH20CA square carriage','HIWIN HGH20CAZAH',
         'Use a matched pair of high-accuracy blocks on each rail.',parts,4,
         Pattern='4 × M5 on 36 × 32 mm, 6 mm deep',Height='30 mm with rail',Envelope='77.5 × 44 mm')
    c.orders['fixture-cnc-hgr20']='HIWIN HGR20R4000H (5-001922), cut to 420 mm, E1/E2 30 mm'
    c.orders['fixture-cnc-hgh20ca']='HIWIN HGH20CAZAH (5-001634)'


def stage():
    from cell_axis import Rail
    from machine_feed import install
    c=Cell('mill-sfu1605-stage','16×5 ball screw feed table',
        'A direct-drive stepper turns a TBI 16×5 screw. Four HIWIN carriages carry the removable saddle.',
        'Use as an X or Y stage for a small fixture. The support pair and nut carrier are shared with the bridge mills.',
        'The SFNU01605-4 nut travels 5 mm per turn. Positive feed moves the carriage toward the motor. '
        'The fixed DF pair takes axial load. The BF-12 allows thermal expansion along X. '
        'Balls orbit with each cage at its nominal rolling speed. Individual ball spin and the helical screw race are omitted. '
        'Verify preload, lubrication and end stops before commissioning.',
        ['SFU1605','SFNU01605-4','BK12','BF12','HGR20','HGH20CA','кулькогвинтова передача','координатний стіл','ШВП'])
    c.machine=dict(area='220 mm travel',drive='TBI SFNU01605-4',application='Linear feed')
    c.specs={'Lead':'5 mm per turn','Stroke':'±110 mm','Rail spacing':'120 mm','Saddle':'180 × 170 mm at Z92'}
    c.seat={'Base':'520 × 200 mm, 4 × Ø9 on 470 × 170 mm','Workholding':'8 × M6 on a 50 mm grid, 14 mm deep',
            'Guide stack':'Rail seats at Z44, carriage faces at Z74','Motor':'23HS32-4004S, MH2530-8-10 jaw coupling'}
    c.steps=['Face the guide lands together. Seat the master rail and align the other at 120 mm centers.',
             'Fit two carriages per rail with the shipping retainers. Bolt the saddle loosely to the four blocks.',
             'Align the ball nut carrier, fixed and floating ends. Check the complete stroke before tightening.',
             'Fit the jaw coupling with the motor on the positive end. Check the 6 mm shaft gap and set stops within ±110 mm.']
    c.phases=['Feed toward motor','Return to center','Feed toward free end','Return to datum']
    travel=[0,110,0,-110,0]
    c.joint('feed','Ball screw input',[-1,0,0],(215,0,47),[72*q for q in travel])
    c.joint('saddle','Table feed','X',(0,0,47),travel,kind='slider')
    c.couplings={'saddle':'feed'}
    c.covers=['Saddle']
    c.box('Stage bed',(-260,-100,0),(520,200,44),BED)
    c.cut('Stage bed',(-261,-38,22),(522,76,23))
    c.cut('Stage bed',(217,-38,16),(44,76,7))
    c.box('Saddle',(-90,-85,74),(180,170,18),STEEL,'saddle')
    for x,y in product((-235,235),(-85,85)):
        c.hole('Stage bed',(x,y,-1),9,46)
    for x,y in product((-75,-25,25,75),(-25,25)):
        c.hole('Saddle',(x,y,78),6,15)
    guides(c)
    s=Rail(c,'Table',(0,0,46),'XYZ')
    s.group,s.parent,s.drill='saddle','base',s.hole
    s.base,s.plate,s.depth='Stage bed','Saddle',46
    install(s,'feed',430,1,stage=True)
    c.hole('Saddle',(-17.5,0,73),12,20)
    c.seat['Lubrication']='Ø12 through saddle above the M6 nut port. Remove tooling to reach the service point.'
    item(c,'stage-bed','Recessed rail bed','6082 · 520 × 200 × 44 mm',
         'Mill the 76 mm center pocket down to Z22 and relieve the motor end to Z16.',['Stage bed'],made=True)
    item(c,'stage-saddle','Feed table saddle','6082 · 180 × 170 × 18 mm',
         'Counterbore the sixteen block bolts to 7 mm and four nut carrier bolts to 6 mm.',['Saddle'],made=True)
    c.screws('m8-35',4,'Clamp the base through the four outer feet. Counterbore each foot to leave 20 mm grip.')
    for x,y in product((-235,235),(-85,85)):
        c.hole('Stage bed',(x,y,20),15,25)
    c.screws('m5-20',14,'Use seven screws per rail with 11 mm engagement in the bed.')
    c.screws('m5-16',16,'Four per HGH20CA carriage with 5 mm engagement.')
    return c


def designs():
    yield stage()
    yield indexer()
    yield trunnion()
