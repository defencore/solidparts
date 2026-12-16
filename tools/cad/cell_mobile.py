"""Powered mobile-robot drive and handling subsystems.

The wheel axle is parallel to Y, the nominal forward direction is +X, and
Z is up. Wheel rotation is relative to the vehicle. Internal pitch surfaces,
motor sections and screw leads illustrate transmission principles.
"""
from math import cos, sin, radians, pi
from cell import Cell

AL = '#aebfce'
STEEL = '#728597'
DARK = '#384559'
BLACK = '#242c39'
RED = '#be423a'
OCHRE = '#e59a31'
BLUE = '#317490'
COPPER = '#ca7342'
PALE = '#dde2e7'


def pattern(c, part, pitch, z, d, depth, n=4, x=0, y=0):
    for i in range(n):
        a = radians(360*i/n + 180/n)
        c.hole(part, (x+.5*pitch*cos(a), y+.5*pitch*sin(a), z), d, depth)


def corners(c, part, x, y, z, d, depth):
    for u in (-x,x):
        for v in (-y,y):
            c.hole(part,(u,v,z),d,depth)


# On the MPW52 the Ø53 rear motor has to pass through the chassis.
# The seventh M4 station leaves space above the motor for its leads.
def mpw(c, label, group, mount, x, y, s, t, parent, values):
    names = []
    def named(suffix):
        name = label+' '+suffix
        names.append(name)
        return name
    def ax(offset,length):
        return y+s*offset-(length if s<0 else 0)
    c.hole(mount, (x,ax(-t-1,t+2),0),54,t+2,axis='Y')
    c.cut(mount, (x-10,ax(-t-1,t+2),23),(20,t+2,17))
    # Fixed ring, rotor driving the sun, carrier running at 1/9 input speed.
    # Equivalent pitch diameters 5, 17.5 and 40 mm. Each planet's angular
    # coordinate is measured RELATIVE to the moving carrier, not the frame.
    motor='motor_'+group
    c.joint(motor,label+' motor input','Y',[x,y,0],[9*v for v in values],parent=parent)
    c.joint(group,label+' wheel carrier','Y',[x,y,0],values,parent=parent)
    c.couplings[group]=motor
    c.ring(named('motor housing'),(x,ax(-50.7,32.7),0),53,34,32.7,BLACK,axis='Y',group=parent)
    c.ring(named('fixed annulus'),(x,ax(-18,18),0),53,40.1,18,DARK,axis='Y',group=parent)
    c.covers.extend(names)
    c.cyl(named('encoder'),(x,ax(-55.7,5),0),45,5,DARK,axis='Y',group=parent)
    rotor=named('rotor and sun')
    c.cyl(rotor,(x,ax(-49,29),0),32,29,COPPER,axis='Y',group=motor)
    c.cut(rotor,(x+13,ax(-50,31),-1.5),(4,31,3))
    c.join_cyl(rotor,(x,ax(-21,15.5),0),4.94,15.5,axis='Y')
    carrier=named('carrier')
    c.cyl(carrier,(x,ax(-5.3,5),0),36,5,BLUE,axis='Y',group=group)
    c.join_cyl(carrier,(x,ax(-1,6),0),30,6,axis='Y')
    for i in range(3):
        a=radians(i*120)
        u,v=x+11.25*cos(a),11.25*sin(a)
        planet=named('planet '+str(i+1))
        key=group+'_planet'+str(i+1)
        c.joint(key,planet+' spin','Y',[u,y,v],[-40/17.5*w for w in values],parent=group)
        c.couplings[key]=motor
        c.ring(planet,(u,ax(-17,11.5),v),17.44,4.1,11.5,OCHRE,axis='Y',group=key)
        c.hole(planet,(u+5.5,ax(-18,14),v),3,14,axis='Y')
        c.join_cyl(carrier,(u,ax(-17,12),v),4,12,axis='Y')
    flange = named('flange')
    c.ring(flange,(x,ax(0,5),0),69.2,31,5,AL,axis='Y',group=parent)
    for i in range(1,8):
        a=radians(i*45)
        u,v=x+31*sin(a),31*cos(a)
        c.hole(flange,(u,ax(-1,7),v),4,7,axis='Y')
        c.hole(mount,(u,ax(-t-1,t+2),v),4.5,t+2,axis='Y')
    rim = named('wheel')
    c.cyl(rim,(x,ax(6,34.5),0),119,34.5,AL,axis='Y',group=group)
    c.join_cyl(rim,(x,ax(5,2),0),32,2,axis='Y')
    for i in range(3):
        a=radians(i*120)
        c.hole(rim,(x+33*sin(a),ax(35,7),33*cos(a)),9,7,axis='Y')
    c.ring(named('tread'),(x,ax(6,34.5),0),150,119,34.5,RED,axis='Y',group=group)
    c.cyl(named('cap'),(x,ax(40.5,1.5),0),38,1.5,STEEL,axis='Y',group=group)
    return names


def wheel_drive(mode):
    rocker = mode=='rocker'
    data = {
        'side': ('amr-wheel-hanger','Bolt-on AMR traction wheel',
                 'A planetary wheel motor passes through the upright of a steel angle. The top leg bolts under a robot frame.',
                 'Retrofit a driven side wheel under a line-following material cart. Mirror the hanger on the opposite rail and provide caster support.',
                 'Keep the tread outside the frame rail. Reserve 56 mm behind the mounting face plus cable bend space.'),
        'axle': ('amr-differential-axle','Differential AMR drive axle',
                 'Two independently commanded wheel motors face outwards on one inverted channel. The axle can pivot the robot about its midpoint.',
                 'Place the axle across the centre of a warehouse AMR with a spring-loaded caster at each end.',
                 'The first quarter turn drives straight. Reversing the left wheel while the right continues pivots the chassis. Reverse the motor polarity convention on the mirrored side.'),
        'skid': ('amr-skid-cradle','Four-motor skid-steer cradle',
                 'Front and rear wheel drives share a side command on a rigid folded tray with a central service opening.',
                 'Fit a low-speed inspection rover with four powered contacts and a removable battery tray over the central window.',
                 'Match both wheels on each side. The cycle rolls forward then commands unequal speeds for a skid turn. Actual turn radius depends on tyre scrub and floor grip.'),
        'rocker': ('amr-rocker-bogie','Powered walking-beam bogie',
                   'Two driven wheels move on a common equalising beam around a bronze journal. One axle rises while the other drops.',
                   'Carry both wheels on one side of an indoor mobile platform over a low threshold. Use a matching bogie opposite.',
                   'Fix the inboard end of the shaft in a rigid chassis socket. Fit a collar on either side of the bushed beam with 0.2 mm end clearance. The imposed rocker angle represents terrain contact. Add travel stops at the chassis.')
    }[mode]
    c=Cell(*data[:4], data[4]+' Mount the drives through the Ø54 holes with the cable openings upwards. Match the unoccupied bolt position to the leads. '
           'Hide the motor housing and fixed annulus. Drive each motor input by 90° for 10° of wheel rotation. The indexed planets roll between the sun and stationary ring. '
           'The 9:1 stage uses simplified pitch cylinders with display clearance. Internal geometry illustrates the ratio, not the supplier gear design. '
           'The formed blank needs drilling and milling. Bolt heads, corner radii and fasteners are omitted. Verify the flange clocking before machining. Supply compatible motor controllers, wiring, host attachment and load support.',
           tags=['AMR','AGV','ElectroCraft','MPW52','мотор-колесо','тяговий привід','шасі','мобільний робот'])
    c.couplings={}
    c.covers=[]
    t=20 if rocker else 6
    parent='beam' if rocker else 'base'
    mount='Wheel carrier'
    if rocker:
        c.phases=['Climb','Level','Descend','Recover']
        c.joint('beam','Bogie pitch','Y',[0,0,0],[0,-6,0,6,0])
        stations=[('Front',110,0,-1),('Rear',-110,0,-1)]
        c.box(mount,(-160,0,-46),(320,20,92),BLUE,group='beam')
        c.hole(mount,(0,-1,0),16,22,axis='Y')
        c.ring('Pivot sleeve',(0,0,0),16,12.1,20,COPPER,axis='Y',group='beam')
        c.cyl('Dead axle',(0,-14,0),12,100,STEEL,axis='Y')
        for j,y in enumerate((-12.2,20.2)):
            c.ring('Retainer '+str(j+1),(0,y,0),32,12,12,DARK,axis='Y')
        blank=('amr-rocker-plate','Bogie plate blank','6061-T6 flat bar 320 × 92 × 20 mm',
               'Bore the centre for a Ø16 bush. Cut motor centres 110 mm either side, then drill both bolt patterns.')
        c.seat.update({'Pivot': 'Ø12 × 100 mm shaft, 53.8 mm free inboard','Motor spacing':'220 mm','Bush pocket':'Ø16 through 20 mm','Running fit':'Ø12.10 finished bush over Ø12 shaft'})
        c.specs.update({'Suspension':'±6° around Y','Axle displacement':'±11.5 mm at each wheel'})
    else:
        c.phases=['Advance','Turn','Undo turn','Reverse'] if mode!='side' else ['Roll','Coast','Return','Home']
        length,width={'side':(110,80),'axle':(130,260),'skid':(390,310)}[mode]
        edge=-width/2
        xs=[-135,135] if mode=='skid' else [0]
        sides=(-1,) if mode=='side' else (-1,1)
        stations=[((('Front' if x>0 else 'Rear') if x else 'Drive')+(' L' if s>0 else ' R'),x,s*width/2,s) for x in xs for s in sides]
        c.box(mount,(-length/2,edge,60),(length,width,6),BLUE)
        for s in sides:
            c.join_box(mount,(-length/2,edge if s<0 else width/2-6,-44),(length,6,106))
        if mode=='skid':
            c.cut(mount,(-83,-100,59),(166,200,8))
            c.specs['Wheelbase']='270 mm'
            c.seat['Battery window']='166 × 200 mm'
        corners(c,mount,length/2-17,width/2-22,59,9,8)
        c.seat.update({'Chassis holes':f'4 × Ø9 on {length-34} × {width-44} mm','Deck above floor':'141 mm','Wheel clearance':'Reserve outboard space to 150 mm above the floor'})
        if mode!='side':
            c.specs['Track']=f'{width+46.5:g} mm'
        section='angle' if mode=='side' else 'channel'
        blank=('amr-'+mode+'-plate', 'AMR '+section+' blank '+str(length)+' mm',
               f'Formed steel {section}, {length} × {width} × 110 mm outside, 6 mm wall',
               'Order formed to the outer dimensions. Machine the cable and bolt clearances after bending using the wheel centre 66 mm below the upper face.')
    for i,(label,x,y,s) in enumerate(stations):
        values=[0,90,180,90,0]
        if s>0 and mode=='axle': values=[0,90,0,90,0]
        if s>0 and mode=='skid': values=[0,90,135,90,0]
        key='wheel'+str(i+1)
        names=mpw(c,label,key,mount,x,y,s,t,parent,values)
        if not i:
            c.stock('amr-mpw52','Integrated AMR wheel motor','ElectroCraft MPW52-300, Ø150, face mount, 9:1',
                    'Select wheel 0 with differential encoder, no brake. Provide a motor drive per wheel.',
                    qty=len(stations),bodies=names,specs={'Wheel':'Ø150 × 34.5 mm','Reduction':'9:1'},
                    seat={'Motor clearance':'Ø54 mm minimum in carrier','Flange':'7 × M4 on Ø62 mm, 45° pitch'})
    c.stock(*blank,bodies=[mount],specs={'Stock thickness':str(t)+' mm'},seat={'Motor aperture':'Ø54 and 20 mm cable relief'})
    c.use('socket-head-cap','m4-25' if rocker else 'm4-10','Drive flange, seven per motor. Maximum engagement 5 mm.',qty=7*len(stations))
    if rocker:
        c.use('round-shaft','d12-100','Stationary rocker pivot with chassis end projecting inboard.')
        c.use('bronze-sleeve-bearing','d12-20','Fit at the centre of the rocker. Select a finished 12.10 mm bore after installation for 0.10 mm diametral clearance.')
        c.use('two-piece-shaft-collar','s12-32-12-1','Retain the rocker axially. Clamp each ring to the dead axle.',qty=2)
    c.specs.update({'Drive':'MPW52 geared brushless wheel','Tread':'Ø150 × 34.5 mm','Roll per turn':'471.2 mm nominal','Motor to wheel':'9:1 · fixed annulus'})
    c.seat.update({'Motor face':'7 × M4 on Ø62 mm','Cable relief':'20 mm wide, top at 40 mm above centre'})
    return c


def designs():
    for mode in ('side','axle','skid','rocker'):
        yield wheel_drive(mode)
    for mode in ('single','twin','bridge'):
        yield steering(mode)
    yield pickup()
    yield mobile_conveyor(False)
    yield mobile_conveyor(True)
    yield latch()
    yield mast()


def steering(mode):
    twin=mode=='twin'
    bridge=mode=='bridge'
    data={
        'single':('agv-steer-pod','Steerable AGV traction pod',
                  'A horizontal traction servo and slewing stage steer a single drive tyre about the contact centre.',
                  'Use one pod at the steering end of a three-wheel tug with two passive rear wheels.',
                  'The example aligns the pod at rest, rolls along an arc, backs out and straightens. Compute chassis curvature from the actual wheelbase.'),
        'twin':('agv-dual-steer','Split-tread steering carriage',
                'Two driven tyres share the load across a central slewing yoke. Differential wheel speed reduces scrub during steering.',
                'Package a low-profile twin-wheel steering drive below a pallet shuttle with passive support wheels.',
                'The animation includes equal and opposite roll during a stationary steering change, using wheel offsets of ±100 mm. The internal differential is enclosed.'),
        'bridge':('agv-crab-bridge','Crab-steering drive bridge',
                  'Two coordinated steering pods on one subframe change the direction of travel without rotating the load.',
                  'Shift a long cart sideways into a conveyor lane using the same module at both ends of the load and compliant support casters.',
                  'Centre the steering encoders together. Command both pods to +90° before driving the traverse. The return stroke brings the load back with unchanged heading.')
    }[mode]
    drive=('Drive the differential carrier for equal-wheel travel. Turning the steering pinion counter-rotates the wheels relative to the carrier under the no-slip assumption. ' if twin else
           'Drive the traction rotor through 270° for 10° at the tyre. Hide the motor and gearhead to see the input and output shafts. ')
    c=Cell(*data[:4],data[4]+' '+drive+
           'The steering pinion walks around the fixed crown, carrying the yoke with it. The pitch surfaces and transmission internals are illustrative. '
           'Mount the fixed crown under the chassis with the zero mark toward +X. '
           'Allow a cable loop for steering and provide traction and steering controllers. The ring pitch circle, motor cases and wheel hubs are layout approximations. Transfer the actual hole positions from the ordered drawing before drilling.',
           tags=['AGV','AMR','steer drive','swerve','Tongyi','кермове колесо','візок','поворотний привід'])
    c.couplings={}
    c.covers=[]
    c.phases=['Steer','Traverse','Back out','Straighten']
    h,od,pcd,n,d=(260,200,172,12,10) if twin else (275,228,198,8,8)
    heading=90 if bridge else 36
    pitch=600
    # The contact point on the fixed crown has zero velocity. In the
    # rotating yoke, pinion spin / yaw = crown radius / pinion radius.
    pinion_radius=140-od/2
    spin=heading*od/(2*pinion_radius)
    for side,x in enumerate((-pitch/2,pitch/2) if bridge else (0,)):
        tag='Pod '+str(side+1)+' '
        yaw='yaw'+str(side+1)
        c.joint(yaw,tag+'steering','Z',[x,0,h],[0,heading,heading,heading,0])
        steering_input='pinion'+str(side+1)
        c.couplings[yaw]=steering_input
        prior=set(c.parts)
        c.ring(tag+'crown',(x,0,h-26),od,52,26,AL)
        pattern(c,tag+'crown',pcd,h-27,d,28,n,x)
        c.ring(tag+'slew bearing',(x,0,h-35),od+12,56,9,BLACK,group=yaw)
        c.ring(tag+'yoke deck',(x,0,h-47),od+8,56,12,BLUE,group=yaw)
        c.box(tag+'steering flange',(x-168,-31,h-47),(85,62,12),STEEL,group=yaw)
        # Mill the flange to the circular yoke seat.
        c.hole(tag+'steering flange',(x,0,h-48),od+8,14)
        c.hole(tag+'steering flange',(x-140,0,h-48),18,14)
        c.cyl(tag+'steering reducer',(x-140,0,h-98),54,51,AL,group=yaw)
        pinion=tag+'pinion'
        c.cyl(pinion,(x-140,0,h-25),2*pinion_radius-.2,23,OCHRE,group=steering_input)
        c.join_cyl(pinion,(x-140,0,h-47),16,24)
        c.hole(pinion,(x-140+.63*pinion_radius,0,h-26),10,25)
        c.cyl(tag+'steering servo',(x-140,0,h-180),48,82,DARK,group=yaw)
        c.cyl(tag+'steering encoder',(x-140,0,h-193),42,13,BLACK,group=yaw)
        if twin:
            c.joint('differential',tag+'differential carrier','Y',[x,0,105],[0,0,150,0,0],parent=yaw)
            c.box(tag+'differential',(x-64,-61,50),(128,122,h-97),STEEL,group=yaw)
            c.hole(tag+'differential',(x,-62,105),90,124,axis='Y')
            c.covers.append(tag+'differential')
            carrier=tag+'carrier'
            c.cyl(carrier,(x,-43,105),86,86,COPPER,axis='Y',group='differential')
            c.cut(carrier,(x-5,-44,144),(10,88,6))
            c.cyl(tag+'motor',(x+64,0,111),95,84,BLACK,axis='X',group=yaw)
            c.cyl(tag+'feedback',(x+148,0,111),77,16,DARK,axis='X',group=yaw)
        else:
            c.box(tag+'gearhead',(x-54,39,53),(108,60,h-100),STEEL,group=yaw)
            c.hole(tag+'gearhead',(x,38,105),81,62,axis='Y')
            c.ring(tag+'motor',(x,99,105),98,65,91,BLACK,axis='Y',group=yaw)
            c.cyl(tag+'feedback',(x,190,105),84,14,DARK,axis='Y',group=yaw)
            c.covers.extend([tag+'motor',tag+'gearhead'])
            motor='traction'+str(side+1)
            c.joint(motor,tag+'traction rotor','Y',[x,0,105],[0,0,27*150,0,0],parent=yaw)
            rotor=tag+'rotor'
            c.cyl(rotor,(x,103,105),62,82,COPPER,axis='Y',group=motor)
            c.cut(rotor,(x-4,102,132),(8,84,6))
            c.join_cyl(rotor,(x,79,105),22,26,axis='Y')
            c.ring(tag+'reduction stage',(x,67,105),78,24,31,DARK,axis='Y',group=yaw)
        c.joint(steering_input,tag+'steering pinion','Z',[x-140,0,h],[0,spin,spin,spin,0],parent=yaw)
        for k,wheel_y in enumerate((-100,100) if twin else (0,)):
            width=65 if twin else 75
            delta=-heading*wheel_y/105
            roll='roll'+str(side)+str(k)
            label=tag+('inner ' if k else 'outer ')
            if twin:
                c.joint(roll,label+'steering correction','Y',[x,wheel_y,105],[0,delta,delta,delta,0],parent='differential')
                c.couplings[roll]=steering_input
                c.cyl(label+'drive',(x,43 if k else -67.5,105),80,24.5,AL,axis='Y',group=roll)
            else:
                c.joint(roll,label+'traction','Y',[x,wheel_y,105],[0,0,150,0,0],parent=yaw)
                c.couplings[roll]=motor
                c.cyl(tag+'wheel spindle',(x,37.5,105),80,29.5,AL,axis='Y',group=roll)
            face=wheel_y-width/2
            rim=label+'rim'
            c.cyl(rim,(x,face,105),162,width,AL,axis='Y',group=roll)
            for j in range(6):
                a=radians(60*j)
                c.hole(rim,(x+55*cos(a),face-1,105+55*sin(a)),12,width+2,axis='Y')
            c.ring(label+'tyre',(x,face,105),210,162,width,BLACK,axis='Y',group=roll)
            c.cyl(label+'hub',(x,face+width if k else face-5,105),90,5,OCHRE,axis='Y',group=roll)
        if side==0:
            names=[k for k in c.parts if k not in prior]
            c.stock('agv-tysd210' if twin else 'agv-tyd210',
                    'Twin differential steering unit' if twin else 'Horizontal servo steering drive',
                    'Tongyi TYSD210-SM15030BA-24' if twin else 'Tongyi TYD210, 48 V, 0.75 kW, 27:1',
                    'Complete unit with steering motor, traction motor, encoder and tyre set. Check controller and connector options at order.',
                    qty=2 if bridge else 1,bodies=names,
                    specs={'Rolling diameter':'210 mm','Height over floor':f'{h} mm'},
                    seat={'Upper pilot':f'Ø{od} mm','Crown':f'{n} × M{d}, verify clocking and circle'})
    if bridge:
        c.box('Bridge plate',(-445,-136,h),(890,272,12),STEEL)
        for x in (-pitch/2,pitch/2):
            pattern(c,'Bridge plate',pcd,h-1,9,14,n,x)
            c.hole('Bridge plate',(x,0,h-1),66,14)
        corners(c,'Bridge plate',145,104,h-1,13,14)
        c.stock('agv-bridge-stock','Crab drive plate blank','Steel plate 890 × 272 × 12 mm',
                'Machine two cable holes and transfer the eight-hole pattern per drive. Keep both zero marks parallel.',
                bodies=['Bridge plate'],seat={'Chassis attachment':'4 × Ø13 on 290 × 208 mm'})
        c.use('socket-head-cap','m8-30','Eight screws per crown through 12 mm plate. Confirm usable thread depth on the supplied drives.',qty=16)
        c.seat.update({'Centres':'600 mm along X','Deck attachment':'4 × Ø13 on 290 × 208 mm'})
    c.specs.update({'Tread':'2 × Ø210 mm' if twin else 'Ø210 mm per pod','Example steering':f'0 to +{heading}°',
                    'Steering input':f'{spin:g}° pinion travel relative to yoke',
                    'Traction input':'Differential carrier · 1:1 average' if twin else 'Rotor · 27:1',
                    'Roll per traverse':'150° or 274.9 mm nominal'})
    c.seat.update({'Top datum':f'{h} mm over floor','Pilot':f'Ø{od} mm',
                   'Planning circle':f'{n} × M{d} on Ø{pcd} mm, confirm before cutting'})
    return c


def pickup():
    c=Cell('amr-rack-exchange','Under-run rack pickup',
           'A low-profile electric top lifter takes a returnable tray off two fixed ledges. Contact occurs halfway through the stroke.',
           'Collect an 800 mm wide tray from a stationary rack using a MiR250. Lift the base above the ledges before driving out.',
           'Mount the complete TML200 kit on the MiR250. Align two freestanding steel supports about the travel centreline and anchor them. '
           'Set the ledges 385 mm above the floor. The first 20 mm take up clearance, then the tray rises 20 mm. '
           'Use the cargo sensor before leaving the stand. The host robot, anchors, sensor wiring and internal lift linkage are omitted. The telescoping supports show travel only.',
           tags=['AMR','MiR250','ROEQ','lift','pallet exchange','підйомник','стелаж'])
    c.phases=['Approach tray','Lift clear','Set down','Withdraw']
    c.joint('carrier','Lift with tray','Z',[0,0,385],[0,0,20,0,0],kind='slider')
    c.joint('plinth','Take up gap','Z',[0,0,295],[0,20,20,20,0],kind='slider',parent='carrier')
    c.box('Host interface',(-410,-280,295),(820,560,10),DARK)
    c.box('Lift panel',(-327.5,-247.5,357),(655,495,8),STEEL,group='plinth')
    corners(c,'Lift panel',235,145,356,6,10)
    c.hole('Lift panel',(0,0,355),22,12)
    c.cyl('Presence sensor',(0,0,357),21,7,BLACK,group='plinth')
    for i,x in enumerate((-369,369)):
        c.box('End housing '+str(i+1),(x-40,-278,305),(80,556,47),BLACK)
        for j,y in enumerate((-178,178)):
            tag=str(2*i+j+1)
            c.ring('Lift sleeve '+tag,(x*.69,y,305),80,58,51,BLUE)
            c.cyl('Lift stem '+tag,(x*.69,y,306),57.5,51,AL,group='plinth')
    c.stock('amr-tml200','Low-profile mobile lifter','ROEQ TML200 · 277a1000',
            'Order the MiR250 version with integration hardware, controller and cargo detection.',
            specs={'Lift':'40 mm','Lifting surface':'655 × 495 mm'},seat={'Robot':'MiR250','Base':'820 × 560 mm'},bodies=list(c.parts))
    for i,y in enumerate((-368,368)):
        side='Rack '+str(i+1)
        c.box(side,(-320,y-38,375),(640,76,10),BLUE)
        for j,x in enumerate((-225,225)):
            c.join_box(side,(x-25,y-25,9),(50,50,367))
            c.join_box(side,(x-66,y-55,0),(132,110,10))
            for dx in (-49,49):
                c.hole(side,(x+dx,y,-1),13,12)
    c.stock('amr-rack-rail','Tray support stand','Steel conveyor stand with 640 × 76 mm ledge at 385 mm',
            'Order a pair of fixed stands or height-adjustable conveyor rails set to the same level. Anchor to the floor.',
            qty=2,bodies=['Rack 1'],seat={'Anchor holes':'Four Ø13 holes per stand, centres at ±176 and ±274 mm'})
    c.box('Exchange tray',(-300,-400,385),(600,800,112),OCHRE,group='carrier')
    c.cut('Exchange tray',(-293,-393,398),(586,786,102))
    for x in (-301,292):
        c.cut('Exchange tray',(x,-59,449),(10,118,27))
    c.stock('amr-rack-tray','Rack exchange tray','Flat-bottom industrial tray 800 × 600 × 112 mm',
            'Select a rigid tray rated for support both along the outer ledges and under the centre.',
            bodies=['Exchange tray'],seat={'Orientation':'800 mm across travel'})
    c.specs.update({'Lift range':'365–405 mm from floor','Usable clearance':'20 mm above and below stand plane'})
    c.seat.update({'Host':'MiR250 · deck at 295 mm','Lift pad':'655 × 495 mm','Stand spacing':'736 mm centres, 660 mm clear at tray','Tray bearing':'70 mm per side with the tray centred'})
    return c


def mobile_conveyor(auto):
    if auto:
        c=Cell('amr-elevating-roller','Variable-height pallet conveyor',
               'A telescoping deck raises a pallet to a second transfer height. The rollers are held during the lift and run together at the upper station.',
               'Exchange a rigid 1000 × 800 mm pallet between conveyors at 563 mm and 803 mm using a MiR1350 or MiR600.',
               'Mount the complete ROEQ TR1000 Auto on the robot. Check station docking and cargo handshakes before triggering the roller drive. '
               'The model shows a short centring move at the upper height, assuming no slip. The cylinders represent the lift envelope. Internal lift hardware, roller diameters, pitch and frame details are illustrative. Add a compatible station interface and the host robot.',
               tags=['MiR1350','MiR600','ROEQ','TR1000','pallet','роликовий конвеєр','палетний підйомник'])
        c.phases=['Raise','Advance pallet','Centre','Lower']
        c.joint('lift','Deck rise','Z',[0,0,322],[0,240,240,240,0],kind='slider')
        c.joint('mid','Mid sleeve','Z',[0,0,322],[0,80,80,80,0],kind='slider')
        c.joint('high','High sleeve','Z',[0,0,322],[0,160,160,160,0],kind='slider')
        c.box('Drive frame',(-580,-405,322),(1160,810,16),BLACK)
        c.box('Deck frame',(-710,-545,452),(1420,1090,14),STEEL,group='lift')
        for x in (-455,455):
            for y in (-294,294):
                k=str(int(x>0)*2+int(y>0)+1)
                c.ring('Outer post '+k,(x,y,338),156,132,108,BLUE)
                c.ring('Lower post '+k,(x,y,340),131,106,108,DARK,group='mid')
                c.ring('Upper post '+k,(x,y,342),105,80,108,STEEL,group='high')
                c.cyl('Top post '+k,(x,y,344),79,108,AL,group='lift')
        for i,y in enumerate((-548.5,480)):
            c.box('Guard '+str(i+1),(-717.5,y,466),(1435,68.5,88),DARK,group='lift')
        count,pitch,diameter,span,z,parent=10,136,90,960,518,'lift'
        dist=[0,0,175,0,0]
        width,length=800,1000
    else:
        c=Cell('amr-tote-roller','Reversible tote transfer bed',
               'A bank of independently driven cylindrical rollers moves a flat tote along the top of a small mobile robot.',
               'Centre a 400 × 300 mm returnable bin before carrying it between two same-height packing stations.',
               'Fit all rollers cable ends to the same bent sidewall. Broach 11.2 mm across flats there and use the M8 screw ends opposite. '
               'Mount the tray to the robot with clear access for the cables. Run the motor controllers at equal surface speed. The bin motion assumes no slip. '
               'The model uses round seat envelopes. Keep the actual cable seat hexagonal. Nuts, cables and controllers are omitted. Verify bin retention before travelling.',
               tags=['AMR','Interroll','EC5000','conveyor','ролик','переміщення контейнерів'])
        c.phases=['Feed in','Centre','Reverse','Home']
        count,pitch,diameter,span,z,parent=7,76,50,440,58,'base'
        dist=[0,60,120,60,0]
        width,length=300,400
        c.box('Tote cradle',(-270,-230,0),(540,460,5),BLUE)
        for y in (-230,225):
            c.join_box('Tote cradle',(-270,y,4),(540,5,71))
        corners(c,'Tote cradle',195,180,-1,9,7)
    for i in range(count):
        x=(i-(count-1)/2)*pitch
        key='roll'+str(i+1)
        shell='Roller '+str(i+1)
        drive='Spindle '+str(i+1)
        # Surface displacement equals travel in X, measured at the upper tangent.
        values=[v*360/(pi*diameter) for v in dist]
        c.joint(key,'Roller '+str(i+1),'Y',[x,0,z],values,parent=parent)
        if auto:
            c.cyl(shell,(x,-span/2,z),diameter,span,AL,axis='Y',group=key)
        else:
            c.hole('Tote cradle',(x,-231,z),13,7,axis='Y')
            c.hole('Tote cradle',(x,224,z),8.5,7,axis='Y')
            c.cyl(drive,(x,-238.1,z),11.8,463.1,BLACK,axis='Y')
            c.hole(drive,(x,210,z),8,16,axis='Y')
            c.ring(shell,(x,-span/2,z),diameter,12.5,span,AL,axis='Y',group=key)
    if auto:
        c.stock('amr-tr1000','Lift and transfer top module','ROEQ TR1000 Auto · 200s3000',
                'Order the automatic-height conveyor for MiR600 or MiR1350 with its robot mounting kit.',
                specs={'Lift':'240 mm','Transfer bed':'1320 × 1066 mm'},seat={'Envelope':'1435 × 1097 mm'},bodies=list(c.parts))
        c.seat.update({'Host':'MiR600 or MiR1350','Height to roller crown':'563–803 mm from floor','Bed':'1320 × 1066 mm','Roller span':'960 mm'})
    else:
        c.stock('amr-ec5000','Motor-driven conveyor roller','Interroll RollerDrive EC5000 · Ø50 · 24 V · EL 450',
                'Specify plain tube, RL 440 mm, installation length 450 mm, M8 female end. Include the cable-end fastener kit.',
                qty=count,bodies=['Roller 1','Spindle 1'],specs={'Tube':'Ø50 × 440 mm'},seat={'Frame opening':'450 mm'})
        c.stock('amr-tote-cradle','Conveyor tray blank','Folded aluminium U channel 540 × 460 × 75 mm, 5 mm wall',
                'Machine roller seats at 76 mm pitch, at Z58 from the underside. Broach cable-side seats to retain the motor shafts.',
                bodies=['Tote cradle'],seat={'Chassis':'4 × Ø9 on 390 × 360 mm'})
        c.use('socket-head-cap','m8-12','One opposite the cable side of each roller through a 5 mm wall. Confirm thread engagement.',qty=count)
        c.seat.update({'Roller pitch':'76 mm, seven positions','Frame bore':'11.2 mm AF hex opposite Ø8.5','Chassis':'4 × Ø9 on 390 × 360 mm','Transfer height':'83 mm over chassis'})
    c.joint('load','Cargo travel','X',[0,0,z+diameter/2],dist,kind='slider',parent=parent)
    if auto:
        # Full deck plate with longitudinal foot rails parallel to travel.
        c.box('Pallet',(-587.5,-400,diameter/2+z+66),(1000,800,24),OCHRE,group='load')
        for offset in (-330,0,330):
            c.join_box('Pallet',(-587.5,offset-55,diameter/2+z),(1000,110,70))
        c.stock('amr-transit-pallet','Closed-runner pallet','Industrial 1000 × 800 mm pallet with longitudinal skids',
                'Use uninterrupted runners parallel to X so that the load bridges multiple rollers.',
                bodies=['Pallet'],seat={'Runner pitch':'330 mm'})
    else:
        c.box('Bin',(-260,-150,83),(400,300,138),OCHRE,group='load')
        c.cut('Bin',(-254,-144,91),(388,288,135))
        for x in (-261,133):
            c.cut('Bin',(x,-55,171),(8,110,24))
        c.stock('amr-tote-bin','Flat runner tote','Industrial 400 × 300 mm tote, flat bottom',
                'Use a stiff, continuous base. Select height for the payload and travel envelope.',bodies=['Bin'],seat={'Footprint':'400 × 300 mm'})
    c.specs.update({'Example index':f'{max(dist)} mm','Cargo footprint':f'{length} × {width} mm','Transfer direction':'+X'})
    return c


def latch():
    c=Cell('agv-cart-latch','Retractable cart coupling pin',
           'An electric micro-actuator lowers a guided pin through a drawbar eye. The two cheeks carry side load while the rod moves the pin axially.',
           'Engage a light parts cart at a fixed-height docking point behind a small indoor towing robot.',
           'Machine both guide bores in one setup. Install the actuator between the upper ears and connect its rod eye to the forked pin using the transverse screws. '
           'Stop with the drawbar centred before extending. Remove drawbar tension before retracting. The cart supplies the approach motion. '
           'Hide the geared actuator and rod guide to inspect the screw and travelling nut through the sectioned ram. Each turn of the actuator screw lowers the pin 2 mm in this example. '
           'The cutaway, internal screw lead and nut clearance illustrate the mechanism. They are not supplier dimensions. Add independent engaged and released sensing, positive retention and a suitable controller. Validate the hitch loads before towing.',
           tags=['AGV','tugger','tow pin','Actuonix','drawbar','тягач','зчіпний механізм','буксирування'])
    c.phases=['Dock eye','Drop pin','Confirm engagement','Raise pin','Depart']
    c.covers=['Geared actuator','Rod guide']
    c.couplings={'pin':'spindle'}
    c.joint('spindle','Actuator screw','Z',[0,0,140],[0,0,5400,5400,0,0])
    c.joint('pin','Latch stroke','Z',[0,0,90],[0,0,-30,-30,0,0],kind='slider')
    c.joint('cart','Cart approach','Y',[0,-82,15],[0,82,82,82,82,0],kind='slider')
    c.box('Spine',(-25,25,-10),(50,10,191),BLUE)
    c.join_box('Spine',(-25,-20,-10),(50,46,16))
    c.join_box('Spine',(-25,-20,24),(50,46,20))
    c.join_box('Spine',(-10,-9,165),(20,35,16))
    c.cut('Spine',(-4.3,-10,164),(8.6,35,18))
    c.hole('Spine',(0,0,-11),16.4,56)
    c.hole('Spine',(-11,0,172),4.5,22,axis='X')
    for x in (-17,17):
        for z in (62,150):
            c.hole('Spine',(x,24,z),6.6,12,axis='Y')
    c.cyl('Locking pin',(0,0,24),16,73,AL,group='pin')
    c.cut('Locking pin',(-4.8,-9,83),(9.6,18,15))
    c.hole('Locking pin',(-9,0,90),4.5,18,axis='X')
    c.cyl('Rear eye',(-4,0,172),12,8,BLACK,axis='X')
    c.join_box('Rear eye',(-4,-5,163),(8,10,8))
    c.hole('Rear eye',(-5,0,172),4.25,10,axis='X')
    c.box('Geared actuator',(-7.5,-9,140),(15,18,23),DARK)
    c.hole('Geared actuator',(0,0,139),10,12)
    c.cyl('Output drum',(0,0,141),9,9,COPPER,group='spindle')
    c.cut('Output drum',(-.8,-5,140),(1.6,2,11))
    c.cyl('Actuator screw',(0,0,100),3.6,41,STEEL,group='spindle')
    c._edit('Actuator screw','coil',diameter=3.9,section='square',section_size=.7,
            base=(0,0,101),revolutions=19,pitch=2,operation='join')
    c.ring('Rod guide',(0,0,104),15,9.4,36,STEEL)
    c.cyl('Ram',(0,0,95),9,42,AL,group='pin')
    c.hole('Ram',(0,0,99),6,39)
    c.cut('Ram',(-5,-5,100),(10,5,38))
    c.ring('Travel nut',(0,0,130),6,4.8,7,OCHRE,group='pin')
    c.cyl('Front eye',(-4,0,90),10,8,BLACK,axis='X',group='pin')
    c.hole('Front eye',(-5,0,90),4.25,10,axis='X')
    c.join_box('Front eye',(-3,-3,92),(6,6,3))
    for i,(z,half,stage) in enumerate(((90,8,'pin'),(172,10,'base'))):
        name='Pivot screw '+str(i+1)
        c.cyl(name,(-half-.5,0,z),4,25.5 if not i else 30.5,STEEL,axis='X',group=stage)
        c.join_cyl(name,(-half-4,0,z),7,4,axis='X')
        c.ring('Pivot nut '+str(i+1),(half,0,z),8,4,6.5,DARK,axis='X',group=stage)
    c.cyl('Drawbar',(0,-82,9),40,12,OCHRE,group='cart')
    c.join_box('Drawbar',(-15,-154,9),(30,61,12))
    c.hole('Drawbar',(0,-82,8),20,14)
    for y in (-123,-143):
        c.hole('Drawbar',(0,y,8),8.5,14)
    c.stock('amr-l12','Switched electric latch actuator','Actuonix L12-30-50-12-S',
            'Select the rod eye. Align the rear and front eyes on the guide centreline.',
            bodies=['Rear eye','Geared actuator','Rod guide','Ram','Front eye','Output drum','Actuator screw','Travel nut'],
            specs={'Stroke':'30 mm','Supply':'12 V DC'},seat={'Eye centres':'82–112 mm','Pivot':'Ø4.25 mm'})
    c.stock('amr-coupling-blank','Coupler frame billet','Steel 50 × 55 × 191 mm',
            'Machine the cheeks, actuator lugs and four mounting holes. Match the eye width to the supplied actuator.',
            bodies=['Spine'],seat={'Attachment':'4 × Ø6.6 on 34 × 88 mm','Pin bores':'Ø16.4 coaxial, cheeks 18 mm apart'})
    c.stock('amr-coupler-pin','Draw pin stock','Ground Ø16 × 73 mm steel pin',
            'Slot the upper 14 mm to 9.6 mm and cross-drill Ø4.5 at 7 mm below the top. Deburr the guide end.',
            bodies=['Locking pin'],seat={'Guide':'Ø16.4 through both cheeks'})
    c.stock('amr-draw-eye','Flat tow eye blank','Steel flat 40 × 92 × 12 mm',
            'Machine the Ø40 head, Ø20 eye and 30 mm wide tongue. Fit the tongue to the cart at the specified height.',
            bodies=['Drawbar'],seat={'Cart holes':'2 × Ø8.5 at 41 and 61 mm from eye'})
    c.use('socket-head-cap','m4-25','Rod eye pivot through the forked pin.')
    c.use('socket-head-cap','m4-30','Rear actuator pivot through the two ears.')
    c.use('nylon-lock-nut','m4','Retain the two pivots with running clearance.',qty=2)
    c.specs.update({'Pin travel':'30 mm','Example lead':'2 mm/rev · 15 turns','Entry clearance':'3 mm above and below eye','Lower engagement':'12 mm'})
    c.seat.update({'Chassis':'4 × Ø6.6 on 34 × 88 mm','Eye height':'25 mm above bracket bottom','Eye centre':'35 mm from mounting face'})
    return c


def mast():
    c=Cell('amr-inventory-mast','Telescoping inventory camera mast',
           'A screw-driven column changes the height of a stereo camera at a shelf station. The two scan stops share the same optical heading.',
           'Inspect barcodes or bin occupancy in two shelf rows 450 mm apart from a stationary indoor inventory robot.',
           'Fit the eight-millimetre end plates and match the mounting holes to the actual column drawing. '
           'The bracket places the camera facing −Y. Secure the camera from behind without exceeding its thread depth. '
           'Supply a compatible column control box, USB cable loop and host attachment. Check stability and overhead clearance before extending. '
           'Hide the outer guide and inner slide. The rotating screw advances the captive nut and its crosshead, raising the entire camera carrier. '
           'Set the screw to −360° for 20 mm of travel. The drive uses an illustrative lead and a clearance bore for the nut. '
           'Internal drive geometry, shell profiles, mounting patterns and optics are schematic.',
           tags=['AMR','camera mast','stereo vision','LINAK','RealSense','камера','сканер','щогла'])
    c.phases=['Lower row','Raise','Upper row','Stow']
    c.covers=['Outer guide','Inner slide']
    c.couplings={'height':'spindle'}
    c.joint('spindle','Elevation screw','Z',[0,0,8],[0,-360,-8460,-8460,0])
    c.joint('height','Camera elevation','Z',[0,0,0],[0,20,470,470,0],kind='slider')
    c.box('Foot plate',(-110,-68,0),(220,136,8),BLACK)
    corners(c,'Foot plate',102,51,-1,6.6,10)
    c.box('Outer guide',(-97,-73.5,8),(194,147,620),STEEL)
    c.cut('Outer guide',(-91,-67,7),(182,134,622))
    for x in (-62,55):
        c.cut('Outer guide',(x,-75,7),(7,4,622))
    c.box('Inner slide',(-90.05,-66,30),(180.1,132,617),AL,group='height')
    c.cut('Inner slide',(-84,-60,29),(168,120,612))
    c.ring('Output bearing',(0,0,8),70,50,21,DARK)
    c.cyl('Indexed coupling',(0,0,8),49,20,COPPER,group='spindle')
    c.hole('Indexed coupling',(18,0,7),7,22)
    c.cyl('Elevation screw',(0,0,28),22,572,STEEL,group='spindle')
    c._edit('Elevation screw','coil',diameter=23,section='square',section_size=3,
            base=(0,0,32),revolutions=28,pitch=20,operation='join')
    c.box('Crosshead',(-84,-60,30),(168,120,32),BLUE,group='height')
    c.hole('Crosshead',(0,0,29),50,34)
    c.ring('Elevation nut',(0,0,30),50,27,45,OCHRE,group='height')
    c.box('Top plate',(-110,-68,647),(220,136,8),DARK,group='height')
    corners(c,'Top plate',102,51,646,6,10)
    c.box('Camera carrier',(-110,-68,655),(220,136,4),BLUE,group='height')
    corners(c,'Camera carrier',102,51,654,6.6,6)
    c.join_box('Camera carrier',(-52,0,658),(104,4,42))
    c.box('Stereo camera',(-45,-25,667.5),(90,25,25),PALE,group='height')
    for x in (-25,25):
        c.hole('Camera carrier',(x,-1,680),3.4,6,axis='Y')
        c.hole('Stereo camera',(x,-3,680),3,4,axis='Y')
    c.box('Front mask',(-42,-25.05,670),(84,.05,20),BLACK,group='height')
    for i,x in enumerate((-25,-8,12,25)):
        c.cyl('Optic '+str(i+1),(x,-26,680),10,.95,STEEL,axis='Y',group='height')
        c.cyl('Window '+str(i+1),(x,-26.6,680),7,.6,BLUE,axis='Y',group='height')
    c.stock('amr-dl2','Electric rectangular lifting column','LINAK DL2, 500 mm stroke, 8 mm end plates',
            'Select the 655 mm installation length and compatible column drive. Verify power supply for mobile service.',
            bodies=['Outer guide','Inner slide','Foot plate','Top plate','Output bearing',
                    'Indexed coupling','Elevation screw','Crosshead','Elevation nut'],
            specs={'Nominal stroke':'500 mm','Profile':'194 × 147 mm'},seat={'End plates':'220 × 136 × 8 mm'})
    c.stock('amr-d435i','Stereo depth camera','RealSense D435i',
            'Centre the camera on the vertical face. Keep USB connector and lens windows clear.',
            bodies=['Stereo camera','Front mask',*[k for k in c.parts if k.startswith(('Optic ','Window '))]],
            specs={'Nominal envelope':'90 × 25 × 25 mm'},seat={'Rear mount':'2 × M3 at 50 mm centres, maximum 3 mm insertion'})
    c.stock('amr-camera-bracket','Mast camera bracket blank','Aluminium 220 × 136 × 45 mm',
            'Mill a 4 mm base with a 104 mm wide upright. Transfer the column drilling and add the two camera holes.',
            bodies=['Camera carrier'],seat={'Optical axis':'21 mm above base top','Back plate':'4 mm thick'})
    c.use('socket-head-cap','m3-6','Camera rear mounting through the 4 mm flange. Nominal engagement 2 mm.',qty=2)
    c.use('socket-head-cap','m6-10','For the modelled M6 tapped upper plate option. Match to the actual end plate specification.',qty=4)
    c.specs.update({'Scan positions':'700 and 1150 mm above base','Stowed optical axis':'680 mm','Working extension':'470 mm','Example lead':'20 mm/rev · 23.5 turns'})
    c.seat.update({'Column footprint':'220 × 147 mm','Mounting allowance':'204 × 102 mm layout, verify corner holes','Camera mount':'2 × Ø3.4 on 50 mm centres'})
    return c
