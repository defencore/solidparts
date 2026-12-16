"""Four-axis immersion EDM and a bench fixture for its two removable heads.

Dimensions in mm. Feed is upward. The cutting span joins the two die lands,
while the pad brake and the inlet wheel move with the lower carriage.
"""
from math import pi, cos, sin
from cell import Cell
from edm_xy import designs as table_designs

DARK, PLATE, STEEL = '#314253', '#496583', '#b0bec8'
LEVER, ORANGE, WIRE = '#16a696', '#e77a32', '#efa72b'
WHITE, PAD, BRASS = '#f4f2dd', '#735352', '#c49249'


def stock(c,slug,title,ref,note,bodies,qty=1,*,make=True,quote=False,**seat):
    slug='edm-tool-'+slug
    c.stock(slug,title,ref,note,qty,bodies=bodies,seat=seat)
    if make:c.machined.add(slug)
    if quote:c.quoted.add(slug)


def update(c,name,**kwargs):
    p=c.parts[name]
    p.setdefault('cycle_geometry',{})[len(p['steps'])-1]=kwargs


def travel(c,name,dx=0,dy=0,dz=0):
    c._edit(name,'move',translate=[dx,dy,dz])


def pivot(c,name):
    # The unloaded pressure pad is withdrawn by turning the lever toward −X.
    travel(c,name,12,0,-56)
    c.rotate(name,5,'Y')
    c.rotate(name,-5,'Y')
    update(c,name,angle='-5 deg-ReleaseAngle')
    travel(c,name,-12,0,56)
    # The stock part is supplied unrotated in its own local layout.
    c.parts[name]['stock_skip']=4


def brake(c,parent):
    c.params.extend([
        ('BrakeTurns','2','','0 to 5 turns of the M5 × 0.8 adjuster, measured from the reference shoulder. Measure running drag on the wetted wire.'),
        ('Threading','0','','Stop the feed. 1 opens the brake for threading, 0 seats both pads for cutting.'),
        ('Advance','0.8 mm * max(0,min(5,BrakeTurns))','mm'),
        ('ReleaseAngle','2.86 deg * max(0,min(1,Threading))','deg'),
        ('LiftOff','(7 mm + 40 mm*sin(ReleaseAngle))/cos(ReleaseAngle)-7 mm','mm'),
        ('SpringLength','18 mm-Advance-LiftOff','mm'),
    ])
    # Carrier for M5 pressure screw, lever pivot and replaceable fixed pad.
    plate='Lower tool plate'
    post='Brake threaded block'
    c.box(post,(-52,-7,89),(6,19,14),PLATE,parent)
    c.hole(post,(-53,0,96),5,8,'X')
    for z in (92,100):
        c.hole(post,(-49,5,z),3,8,'Y')
        c.hole(plate,(-49,11,z),3.4,12,'Y')
        c.hole(plate,(-49,18.6,z),5.6,4,'Y')
    stock(c,'block','Brake screw support','316L · 6 × 19 × 14',
          'Tap M5 × 0.8 through the nose and two rear M3 seats. Mount from the back of the plate.',[post],Centres='8 mm vertically')
    c.screws('m3-12',2,'Secure the brake block in the rear counterbores before attaching the plate.')
    pin='Brake pivot'
    c.cyl(pin,(-12,-8,56),5,20,STEEL,'Y',parent)
    c.join_cyl(pin,(-12,-10,56),9,2,'Y')
    c.join_cyl(pin,(-12,12,56),4,7,'Y')
    c.hole(plate,(-12,11,56),4,9,'Y')
    stock(c,'pin','Brake lever shoulder pin','316L · Ø9 × 29',
          'Polish the journal and cut an M4 end. Seat the shoulder on the plate without clamping the lever.',
          [pin],Journal='Ø5 × 20 mm',Thread='M4 × 7')
    lever='Brake lever'
    c.box(lever,(-16,-7.8,50),(8,15.6,57),LEVER,parent)
    c.hole(lever,(-12,-9,56),5.05,18,'Y')
    c.join_box(lever,(-8,-4,71),(5.85,8,10))
    c.join_box(lever,(-16,-20,100),(8,12.2,7))
    pivot(c,lever)
    c.ring('Brake pivot spacer',(-12,7.9,56),9,5.1,4.1,BRASS,'Y',parent)
    stock(c,'lever','Brake release lever','PEEK · 14 × 28 × 57',
          'Ream the pivot. Press the exposed tab away from the wire to thread the brake. Keep the pad face parallel to the wire.',
          [lever],Pivot='Ø5.05 mm',Arms='20 mm at the pad, 40 mm at the plunger')
    stock(c,'pivot-spacer','Lever thrust spacer','Bronze · Ø9 × 4.1',
          'Place between the lever and plate. Verify the lever swings freely after seating the shoulder.',
          ['Brake pivot spacer'],Bore='Ø5.1 mm')
    stop='Brake fixed anvil'
    c.box(stop,(2.15,-4,71),(14.85,16,10),STEEL,parent)
    for x in (6,13):
        c.hole(stop,(x,5,76),3,8,'Y')
        c.hole(plate,(x,11,76),3.4,12,'Y')
        c.hole(plate,(x,18.6,76),5.6,4,'Y')
    stock(c,'anvil','Wire brake anvil','316L · 14.85 × 16 × 10',
          'Grind the pad land parallel to the through wire. Align with the inlet wheel at neutral.',[stop],Fasteners='Two rear M3 taps at 7 mm pitch')
    c.screws('m3-12',2,'Locate the wire anvil from the rear of the lower tool plate.')
    for name,x in [('Brake fixed pad',.15),('Brake pressure pad',-2.15)]:
        c.box(name,(x,-4,72),(2,8,8),PAD,parent)
        if x<0:pivot(c,name)
    stock(c,'pads','Replaceable friction pad','Wet friction lining · 2 × 8 × 8',
          'Bond one pad per jaw. Condition the pair in the working fluid, then measure pulling force and inspect the wire for scoring.',
          ['Brake fixed pad'],2,make=False,quote=True,Gap='0.30 mm at the seated position',Face='8 × 8 mm')
    # Reference shoulder is 2 mm in from the free-length datum. Keep the
    # point on the spherical follower tangent to the tilted lever at release.
    screw='Brake screw'
    c.cyl(screw,(-58,0,96),5,15,STEEL,'X',parent)
    c.join_cyl(screw,(-60,0,96),12,3,'X')
    c.join_cyl(screw,(-43,0,96),10,1,'X')
    c.join_cyl(screw,(-42,0,96),4,5,'X')
    c.hole(screw,(-61,0,99),1.5,2,'X')
    travel(c,screw,1.6)
    update(c,screw,translate=['Advance',0,0])
    # Index the knob about its own centre, independently of feed.
    travel(c,screw,0,0,-96)
    c.rotate(screw,720,'X')
    update(c,screw,angle='90 deg+360 deg*max(0,min(5,BrakeTurns))')
    travel(c,screw,0,0,96)
    stock(c,'adjuster','Brake preload thumbscrew','M5 × 0.8 · Ø12 head',
          'Knurl the rim and mark one reference dot. Turn inward to compress the spring. The stop collar is fitted after threading the screw through the block.',
          [screw],Lead='0.8 mm per turn',Travel='4 mm over five turns')
    follower='Brake follower'
    c.cyl(follower,(-24,0,96),10,1,STEEL,'X',parent)
    c.join_cyl(follower,(-23,0,96),4,4,'X')
    c.join_cyl(follower,(-29,0,96),4,5,'X')
    c._edit(follower,'sphere',operation='join',center=(-19,0,96),radius=3)
    travel(c,follower,1)
    travel(c,follower,-1)
    update(c,follower,translate=['-1 mm-LiftOff',0,0])
    c.parts[follower]['stock_skip']=2
    stock(c,'follower','Spherical spring follower','316L · Ø10 × 13',
          'Polish the spherical nose and assemble the pilot into the spring. Check central contact throughout lever travel.',
          [follower],Pilot='Ø4 × 5 mm',Nose='R3 mm')
    spring='Brake spring'
    c._new(spring,ORANGE,parent,'coil',diameter=7.2,section_size=.8,axis='X',turns=8,pitch=2.4)
    update(c,spring,pitch='(SpringLength-0.8 mm)/8')
    travel(c,spring,-41.6,0,96)
    update(c,spring,translate=['-41.6 mm+Advance',0,96])
    stock(c,'spring','Wire brake compression spring','Stainless spring · 0.8 × 8 × 20 mm',
          'Request a spring with matched end seats and a measured rate. Measure solid height and verify reserve at full release.',
          [spring],make=False,quote=True,Free='20 mm',Outside='8 mm',Turns='8 turns',Wire='Ø0.8 mm')
    for name in (screw,follower,spring,pin,stop,post):c.parts[name]['material']='Steel'

def tables(c):
    for key,dimension,values,parent in (
        ('y','Y',[0,20,-20,-20,20,20,0],'base'),
        ('x','X',[0,32,32,-32,-32,32,0],'y'),
        ('v','Y',[0,21,-21,-19,19,21,0],'base'),
        ('u','X',[0,34,30,-34,-30,34,0],'v')):
        c.joint(key,('Lower ' if key in 'xy' else 'Upper ')+key.upper(),dimension,(0,0,0),values,'slider',parent)
    c.params.extend([
        ('SlopeX','(Pose4-Pose2)/(72 mm)',''),
        ('SlopeY','(Pose3-Pose1)/(72 mm)',''),
        ('WireScale','sqrt(1+SlopeX*SlopeX+SlopeY*SlopeY)',''),
    ])
    # Trim the oblique section at both guide planes to meet the vertical tails.
    name='Cutting strand'
    c.covers.append(name)  # Manual joint drags do not rebuild Cycle-driven geometry.
    c.cyl(name,['Pose2-SlopeX*1 mm','Pose1-SlopeY*1 mm',128],.3,'74 mm * WireScale',WIRE,
          ['SlopeX/WireScale','SlopeY/WireScale','1/WireScale'])
    for z in (127,201):c.cut(name,(-120,-70,z),(240,140,2))


def plates(c,lower,upper):
    from edm_takeup import bolt
    if lower=='base':
        spine='Alignment spine'
        c.box(spine,(-55,22,16),(110,12,305),DARK)
        c.cut(spine,(-40,21,126),(80,14,80))
        stock(c,'jig','Head alignment jig','Tool plate · 110 × 12 × 305',
              'Tap eight M4 seats from one datum. Check the die centres with the plate vertical.',[spine],Window='80 × 80 mm')
        c.covers.append(spine)
    for title,parent,z,h,mount in [('Lower',lower,16,114,70),('Upper',upper,200,121,260)]:
        plate=title+' tool plate'
        c.box(plate,(-55,12,z),(110,10,h),PLATE,parent)
        for i,(x,dz) in enumerate(((-25,-16),(25,-16),(-25,16),(25,16)),1):
            seat=mount+dz
            c.hole(plate,(x,11,seat),4.5,12,'Y')
            c.hole(plate,(x,11,seat),7.6,5.25,'Y')
            bolt(c,title+' saddle screw '+str(i),x,16.25,seat,4,12,parent)
            if lower=='base':c.hole(spine,(x,21,seat),4,11,'Y')
        stock(c,title.lower()+'-plate',title+' wire tool plate',f'316L · 110 × 10 × {h}',
              'Face the rear datum, drill and counterbore the four saddle holes, then fit the locating hardware.',
              [plate],Fixing='50 × 32 mm, four M4 through seats',Counterbore='Ø7.6 × 4.25 mm')
        c.covers.append(plate)
    c.screws('m4-12',8,'Seat both tools flush on the carriages before fitting the reel drive.')


def payoff(c,lower):
    # A short-run cartridge travels with XY. A stationary reel would add X
    # travel to the paid-out length, potentially unloading the brake on return.
    x,z=-46,47
    c.joint('payoff','Supply reel',(0,-1,0),(x,0,z),
            [q*24/25 for q in c.joints['takeup']['values']],parent=lower)
    c.couplings['payoff']='takeup'
    reel='Supply bobbin'
    c.cyl(reel,(x,-6,z),42,12,PLATE,'Y','payoff')
    for y in (-6,3):c.join_cyl(reel,(x,y,z),55,3,'Y')
    c.hole(reel,(x,-7,z),13,14,'Y')
    for y in (-7,1):c.hole(reel,(x,y,z),16,6,'Y')
    for i in range(6):
        a=2*pi*i/6
        c.hole(reel,(x+15*cos(a),-7,z+15*sin(a)),7,14,'Y')
    c.hole(reel,(x+23,-7,z),1.2,5,'Y')
    c.ring('Supply wire pack',(x,-3,z),49.7,42,6,WIRE,'Y','payoff')
    stock(c,'bobbin','Short-run wire supply bobbin','POM-C · Ø55 × 12',
          'Machine the 625 seats from the two faces. Deburr the threading eye. Install after tightening the lower saddle screws.',
          [reel],Channel='6 mm wide, Ø42 barrel',Pocket='Two Ø16 × 5 mm')
    stock(c,'wire','Brass EDM wire, 0.30 mm','CuZn · Ø0.30 mm',
          'Transfer a short, evenly wound length to the lower bobbin. Confirm residual curl, wet sliding drag and usable take-up capacity before cutting.',
          ['Supply wire pack'],make=False,quote=True,Section='Ø0.30 mm',Winding='Ø49.7 pack on a Ø42 core, 6 mm channel')
    for side,y in [('front',-6),('rear',1)]:
        c.ring('Supply '+side+' inner race',(x,y,z),7.5,5,5,STEEL,'Y',lower)
        c.ring('Supply '+side+' sealed race',(x,y,z),16,7.6,5,DARK,'Y','payoff')
    for name,y,h in [('centre',-1,2),('rear',6,6)]:
        spacer='Supply '+name+' spacer'
        c.ring(spacer,(x,y,z),7,5.05,h,BRASS,'Y',lower)
        stock(c,'reel-'+name,'Supply reel '+name+' spacer',f'316L · Ø7 × {h}',
              'Face square and check that the clamp acts on the inner races only.',[spacer],Bore='Ø5.05 mm')
    pin='Supply spindle'
    c.cyl(pin,(0,0,-18),5,18,STEEL,group=lower)
    c.join_cyl(pin,(0,0,-25),4,7)
    c.join_cyl(pin,(0,0,0),7,4)
    c.hex_socket(pin,(0,0,4),3,2)
    c._edit(pin,'move',axis=(1,0,0),angle=90,translate=(x,-6,z))
    c.hole('Lower tool plate',(x,11,z),4,9,'Y')
    stock(c,'spindle','Removable supply spindle','316L · Ø7 × 29',
          'Turn the journal, thread the end M4 and broach the 3 mm hex. Confirm the spool coasts without binding.',
          [pin],Shoulder='Ø5 × 18 mm',Thread='M4 × 7')
    c.seat['Supply']='The short-run spool travels with the lower guide. Verify spindle drag and pad tension at both ends of the fill range. Change the take-up before it reaches the flanges.'


def inlet(c,lower):
    # The centreline is a continuous tangent at both ends of this quarter turn.
    c.cyl('Inlet wire',(-46,0,22),.3,36,WIRE,'X',lower)
    arc='Entry wire bend'
    c._new(arc,WIRE,lower,'torus',major=10,minor=.15,center=(-10,0,32))
    c.rotate(arc,90,'X',(-10,0,32))
    c.cut(arc,(-22,-1,20),(12,2,24))
    c.cut(arc,(-11,-1,32),(13,2,12))
    c.cyl('Rising strand',(0,0,32),.3,97,WIRE,group=lower)
    tube='Entry liner'
    c.ring(tube,(0,0,0),4,1.6,8,WHITE,group=lower)
    c.cut_cone(tube,(0,0,-.25),3.8,1.6,3.5)
    c.cut_cone(tube,(0,0,4.75),1.6,3.8,3.5)
    c._edit(tube,'move',axis=(0,1,0),angle=90,translate=(-28,0,22))
    block='Entry clamp'
    c.box(block,(-28,-4,19),(8,16,6),STEEL,lower)
    c.hole(block,(-29,0,22),4,10,'X')
    c.hole(block,(-24,5,22),3,8,'Y')
    c.hole('Lower tool plate',(-24,11,22),3.4,12,'Y')
    c.hole('Lower tool plate',(-24,18.6,22),5.6,4,'Y')
    from edm_takeup import bolt
    bolt(c,'Entry fixing',-24,18.6,22,3,12,lower,True)
    stock(c,'tube','Bell-mouth inlet liner','PTFE · Ø4 × 8 mm',
          'Polish both entry tapers. Check wire travel at both edges of the supply pack.',
          [tube],Throat='Ø1.6 mm × 1.5 mm')
    stock(c,'inlet','Inlet tube holder','PEEK · 8 × 16 × 6',
          'Locate the liner on the lower tangent before tightening the rear screw.',[block],Bore='Ø4 mm')
    c.screws('m3-12',1,'Secure the inlet guide from behind the lower plate.')
    c.joint('entry','Wire turn',(0,-1,0),(-10,0,32),[v*24/10 for v in c.joints['takeup']['values']],parent=lower)
    c.couplings['entry']='takeup'
    wheel='Entry sheave'
    c.cyl(wheel,(-10,-2.5,32),19.7,5,LEVER,'Y','entry')
    for y in (-2.5,.25):c.join_cyl(wheel,(-10,y,32),21.5,2.25,'Y')
    c.hole(wheel,(-10,-3,32),16,6,'Y')
    stock(c,'sheave','Wire entry sheave','PEEK · Ø21.5 × 5',
          'Polish edges of the 0.50 mm groove. Indicate the root concentric to the bearing seat.',[wheel],
          Root='Ø19.7 mm',Pitch='Ø20 mm for 0.30 mm wire',Bearing='625-2RS')
    c.ring('Entry outer race',(-10,-2.5,32),16,13.5,5,STEEL,'Y','entry')
    c.ring('Entry inner race',(-10,-2.5,32),7.5,5,5,STEEL,'Y',lower)
    for label,y in [('front',-2.4),('rear',2)]:
        c.ring('Entry seal '+label,(-10,y,32),13.5,7.6,.4,DARK,'Y','entry')
    c.use('sealed-ball-bearing','6252rs','Select a corrosion-resistant 5 × 16 × 5 bearing qualified for the working fluid. Verify starting torque when wet. Two support the spool, one carries the inlet sheave.',3)
    pin='Entry shoulder pin'
    c.cyl(pin,(-10,-2.5,32),5,14.5,STEEL,'Y',lower)
    c.join_cyl(pin,(-10,-5.5,32),7,3,'Y')
    c.join_cyl(pin,(-10,12,32),4,7,'Y')
    c.hole('Lower tool plate',(-10,11,32),4,9,'Y')
    c.ring('Entry thrust spacer',(-10,2.5,32),7,5.05,9.5,BRASS,'Y',lower)
    stock(c,'sheave-pin','Inlet sheave pin','316L · Ø7 × 24.5','Tap the plate M4 and seat the journal on the plate.',
          [pin],Shoulder='Ø5 × 14.5 mm')
    stock(c,'sheave-spacer','Inlet bearing spacer','316L · Ø7 × 9.5','Clamp only the inner ring with the turned spacer.',
          ['Entry thrust spacer'],Bore='Ø5.05 mm')


def guides(c,lower,upper):
    from edm_takeup import bolt
    for tag,parent,z,d in [('Lower',lower,129,-1),('Upper',upper,201,1)]:
        holder=tag+' guide block'
        die=tag+' wire die'
        shoe=tag+' carbide pickup'
        c.box(holder,(-8,-5,z-1 if d>0 else z-19),(23,17,20),DARK,parent)
        c.hole(holder,(0,0,z-2 if d>0 else z-20),2,22)
        c.hole(holder,(0,0,z-2),6,4)
        c.ring(die,(0,0,z-1),6,.33,2,WHITE,'Z',parent)
        # 0.25 mm bearing land. Relieve both edges for the UV offset.
        c.cut_cone(die,(0,0,z-1.125),1.7,.33,1)
        c.cut_cone(die,(0,0,z+.125),.33,1.7,1)
        for x in (-5,12):
            centre=z+d*4
            c.hole(holder,(x,5,centre),3,8,'Y')
            c.hole(tag+' tool plate',(x,11,centre),3.4,12,'Y')
            c.hole(tag+' tool plate',(x,18.6,centre),5.6,4,'Y')
            bolt(c,tag+' guide fixing '+str(x),x,18.6,centre,3,12,parent,True)
        pickup=z+d*12
        c.cut(holder,(-2,-6,pickup-3.6),(14,11,7.2))
        c.hole(holder,(7,4,pickup),3,9,'Y')
        c.box(shoe,(.15,-4,pickup-3.5),(11.35,9,7),BRASS,parent)
        c.hole(shoe,(7,-5,pickup),3.4,11,'Y')
        bolt(c,tag+' contact screw',7,-4,pickup,3,16,parent)
    stock(c,'guide','Insulated wire guide block','PEEK · 23 × 17 × 20',
          'Machine upper and lower pockets as a mirrored pair. Bond the die on the outer shoulder. Keep adhesive away from its bore.',
          ['Lower guide block','Upper guide block'],Die='Ø6 × 2 mm',Contact='14 × 10 × 7.2 mm')
    stock(c,'diamond','Wire guide die','Diamond · 0.33 mm bore · 6 × 2',
          'Match the guide pair to the measured wire diameter and runout. Check both entry radii and the short bearing lands.',
          ['Lower wire die'],2,make=False,quote=True,Land='Ø0.33 × 0.25 mm',Wire='Ø0.30 mm')
    stock(c,'contact','Wire contact shoe','Conductive carbide · 11.35 × 9 × 7',
          'Lap the contact face. Fit an insulated lead with a tag under the front screw, then check sliding contact through the entire stroke.',
          ['Lower carbide pickup'],2,make=False,quote=True,Fixing='Ø3.4 mm',Surface='Tangent to Ø0.30 mm')
    c.screws('m3-12',4,'Mount the insulated blocks from behind before fitting the plates.')
    c.screws('m3-16',2,'Secure the contact shoes and lead tags.')


def assembly(machine):
    import edm_bath, edm_gantries, edm_takeup
    c=Cell('wire-edm' if machine else 'edm-wire-feed',
           'Four-axis immersion wire EDM' if machine else 'Wire brake and take-up fixture',
           ('Two stacked CoreXY stages steer the lower and upper wire guides around a stationary workpiece in a recirculating bath.'
            if machine else 'A slotted alignment jig holds the lower friction brake and upper powered take-up head at the machine spacing.'),
           ('Straight and tapered wire paths through conductive stock. Check generator, gap control and flushing separately.'
            if machine else 'Bench setup for threading, contact alignment and measuring the drag of a matched pad pair.'),
           'The upper reel draws wire upwards. A spring lever presses two wet friction pads against the incoming wire below the cut. A grooved wheel turns the inlet through 90°.',
           ['EDM','wire tension','wire feed','натяг дроту','подача дроту','гальмо','електроерозійна різка','електроерозійний'])
    c.machine=dict(area='200 × 100 mm' if machine else '72 mm between guides',
                   application='Taper cutting' if machine else 'Wire setup',
                   drive='XY + UV CoreXY, geared take-up' if machine else '24 V gearmotor and spring brake')
    c.couplings={}
    c.covers=[]
    c.steps=[]
    c.phases=(['Approach','Tilt to the right','Cross the work','Reverse taper','Close the contour','Return to centre']
              if machine else [f'Draw {i*6*pi:.1f} mm' for i in range(1,7)])
    lower,upper=('x','u') if machine else ('base','base')
    if machine:
        tables(c)
        edm_gantries.install(c)
        edm_bath.install(c)
    else:
        c.cyl('Cutting strand',(0,0,129),.3,72,WIRE)
    plates(c,lower,upper)
    brake(c,lower)
    guides(c,lower,upper)
    edm_takeup.install(c,upper)
    payoff(c,lower)
    inlet(c,lower)
    c.cyl('Winding strand',(0,0,201),.3,79,WIRE,group=upper)
    c.specs.update({'Wire':'Ø0.30 mm, upwards from the lower cartridge',
                    'Brake':'M5 × 0.8, five turns of adjustment, 2:1 lever',
                    'Die spacing':'72 mm, Ø0.33 mm lands',
                    'Wire advance':'150.8 mm per revolution at the illustrated radius'})
    c.seat.update({'Threading':'Stop the feed. Set Threading to 1 to lift the pad and 0 to close it. Never run with the lever open.',
                   'Preload':'BrakeTurns 0–5. Each turn compresses the spring 0.8 mm. Measure wet drag with a tension gauge. Turns are not a force calibration.',
                   'Interface':'The process generator and feedback electronics are external. The two reel ratios represent the illustrated fill radii. Check line speed and tension as the packs change.'})
    if machine:
        c.seat['Motion']='Use Cycle 0–100 to update the wire and belt lengths. Cycle = −1 allows independent rigid joint tests. The example uses ±32 mm X, ±20 mm Y and up to 2.24 mm relative offset.'
    c.steps.extend(['Align both guide lands with a straight gauge wire. Fit the inlet tube tangent to the wheel. Confirm both pads seat parallel.',
                    'Isolate power, open the brake and feed wire from the supply reel through the liner, around the wheel, between the pads and up through both guides. Secure it to the reel and close the brake.',
                    'Start at minimum preload. Pull at working speed with a gauge in the span. Adjust the screw, then check for marking, stick-slip and drift through the reel fill range.',
                    'Qualify the wire supply, motor current limit and loss-of-tension stop on a separate test rig before using process power.'])
    return c


def designs():
    yield assembly(True)
    yield assembly(False)
    yield from table_designs()
