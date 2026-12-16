"""Powered linear mechanisms, using metric Zaber modular systems.

Nominal integration surfaces in mm. Keep lead screw travel independent from
the length of the motor and end supports. Internal races, controller features,
cable guides, threads and secondary hole grids are deliberately suppressed.
"""
from itertools import product
from math import tau
from cell import Cell

BED, STEEL, COVER, INK, OUTPUT = '#465970', '#bbc8d0', '#8498ab', '#293542', '#db7431'
LINK, GUIDE = '#367d9d', '#90a3b9'
DRIVE, MARK = '#c88c36', '#38bca7'
XY0 = (0, 0, 0)
LSQ_GRID = 'M6 × 1 on 12.5 mm pitch, 6.3 mm deep'
LSQ_FIX = 'M6 at 25 × 50 mm'
LC_GRID = 'M4 on 50 × 25 mm centers'
LC_FIX = '40 mm extrusion with 8 mm T-slots'
PROVISION = ('Check the actual load moments and cable sweep before fitting the tool. '
             'The external frame, tooling and wiring are project specific. Drive the input shafts in SolidCraft to move the carriages. '
             'The colored marks show rotation. Input travel follows the nominal drive ratio. Cutaways, shafts and couplings illustrate the transmission. '
             'Consult the supplier drawing for internal geometry. Thread profiles, bearings and minor hardware are simplified.')


def job(slug, name, summary, use, procedure, tags, path, mount, tool, phases):
    c = Cell(slug, name, summary, use, procedure+' '+PROVISION, ['Cartesian robot', 'лінійний модуль', *tags])
    c.covers=[]
    c.phases = phases
    c.seat.update({'Base fixing': mount, 'Output interface': tool})
    c.specs['Programmed path'] = path
    return c


def linear(c,key,label,axis,points,parent='base'):
    assert len(points)==len(c.phases)+1 and points[0]==points[-1]==0
    c.joint(key,label,axis,XY0,points,kind='slider',parent=parent)


class Rail:
    """Axial, transverse and normal coordinates for a slide in any orientation."""
    def __init__(self,c,tag,origin,order):
        self.c,self.tag,self.origin,self.order=c,tag+' ',origin,order
        self.names=[]
        self.perm=[order.index(k) for k in 'XYZ']

    def point(self,u,v,w):
        return tuple(lo+(u,v,w)[i] for lo,i in zip(self.origin,self.perm))

    def box(self,name,u,v,w,length,width,height,color,group):
        full=self.tag+name
        self.names.append(full)
        self.c.box(full,self.point(u,v,w),tuple((length,width,height)[i] for i in self.perm),color,group)
        return full

    def cyl(self,name,u,v,w,d,h,color,group,axis=0):
        full=self.tag+name
        self.names.append(full)
        self.c.cyl(full,self.point(u,v,w),d,h,color,self.order[axis],group)
        return full

    def hole(self,name,u,v,w,d,h,axis=2):
        self.c.hole(name,self.point(u,v,w),d,h,self.order[axis])

    def cut(self,name,u,v,w,length,width,height):
        self.c.cut(name,self.point(u,v,w),tuple((length,width,height)[i] for i in self.perm))

    def motor(self,group,kind,center,lead,axis=0,reverse=False,idler=False):
        """Each input shaft is fixed to the *parent* of its translating nut.
        The two motors of a gantry share a displacement, not a pivot axis.
        """
        slide=self.c.joints[group]
        prefix=('idler_' if 'idler_'+group not in self.c.joints else 'faridler_') if idler else (
            'motor_' if 'motor_'+group not in self.c.joints else 'twin_')
        key=prefix+group
        direction=[(-1 if reverse else 1)*int(a==self.order[axis]) for a in 'XYZ']
        self.c.joint(key,self.tag+kind,direction,self.point(*center),
                     [v*360/lead for v in slide['values']],parent=slide['parent'])
        if not idler:
            self.c.specs[self.tag+'per input turn']=f'{lead:g} '+('mm' if slide['kind']=='slider' else 'degrees')
        return key

    def screw(self,group,start,length,w,d,lead,v=0):
        # Right-hand screw. Looking towards the origin from the positive end,
        # a clockwise input advances the constrained nut in the positive direction.
        key=self.motor(group,'screw input',(start,v,w),lead,reverse=True)
        body=self.cyl('Leadscrew',start,v,w,d,length,DRIVE,key)
        # Inlay inside the nominal thread envelope. The screw and nut bores
        # never overlap, even at intermediate shaft angles.
        stripe=w+d*.44
        self.cut(body,start-1,v-d*.12,stripe,length+2,d*.24,d*.12)
        self.box('Rotation mark',start,v-d*.12,stripe,length,d*.24,d*.04,MARK,key)


def lsq(c,tag,origin,axis,travel,group,parent='base',*,external=False,face_mount=False, offset=0):
    """Metric carriage grid and selected fixing holes of a screw-driven LSQ."""
    s=Rail(c,tag,origin,{'X':'XYZ','Y':'YXZ','Z':'ZYX'}[axis])
    assert travel in (75,150,300)
    assert max(abs(offset+v) for v in c.joints[group]['values']) <= travel/2
    b=travel/2+35
    base=s.box('Bed',-b,-32.5,0,2*b,65,7.5,BED,parent)
    for u,v in product((-12.5,12.5),(-25,25)):
        s.hole(base,u,v,-1,6.6,10)
    # Remote mounting slots for spanning a pair of X carriages.
    if travel>=150:
        for u,v in product((-travel/2,travel/2),(-25,25)):
            s.hole(base,u,v,-1,6.6,10)
    for i,v in enumerate((-22,22)):
        s.box('Way '+str(i+1),-b,v-6,7.5,2*b,12,15,STEEL,parent)
    front=s.box('Stop',-b-12,-32.5,0,12,65,35.8,BED,parent)
    if face_mount:
        for v in (-12.5,12.5):
            s.hole(front,-b-13,v,15.6,6.6,14,0)
    support=s.box('Bearing',b,-32.5,0,6,65,35.8,BED,parent)
    s.hole(support,b-1,0,16,10.4,8,0)
    s.screw(group,-b,2*b+6,16,10,1.27 if travel==75 else 6.35)
    s.box('Motor',b+6,-21.5,1,75 if external else 92.9,43,43,INK,parent)
    if not external:
        s.cyl('Dial',b+98.9,0,22.5,20,14.6,GUIDE,parent)
    # The nut is cross-bored and tied to the back of the moving table.
    s.origin=s.point(offset,0,0)
    nut=s.box('Nut',-13,-10,10,26,20,12.5,LINK,group)
    s.hole(nut,-14,0,16,10.5,28,0)
    top=s.box('Saddle',-32,-32.5,22.5,64,65,23,OUTPUT,group)
    c.covers.extend([top,s.tag+'Way 1',s.tag+'Way 2'])
    for u,v in product((-25,25),(-25,-12.5,12.5,25)):
        s.hole(top,u,v,39.2,6,7)
    for u,v in product((-12.5,12.5),(-25,25)):
        s.hole(top,u,v,39.2,6,7)
    if not external and axis!='Z':
        for v in (-12.5,12.5):
            s.hole(top,0,v,39.2,6,7)
    return s.names


def lsq_stock(c,bodies,travel,letter,note,n=1,external=False):
    ref=f'LSQ{travel:03d}{letter}'
    sku=ref+'-E01T3A' if external else 'X-'+ref
    c.stock('stage-'+sku.lower(), f'{sku} screw axis', 'Zaber '+sku,note,qty=n,
            specs={'Stroke': f'{travel} mm','Control':'External X-MCC' if external else 'Integrated',
                   'Drive':'Fine screw' if letter=='A' else 'Medium screw',
                   'Travel per turn':'1.27 mm' if letter=='A' else '6.35 mm'},
            seat={'Fixing':LSQ_FIX,'Table':LSQ_GRID},bodies=bodies)


def bridge(z_axis):
    phases=['Collect','Lift clear','Traverse','Place','Retract','Return'] if z_axis else [
        'Find first row','Read line','Index','Read back','Park']
    c=job('screw-pick-gantry' if z_axis else 'screw-scan-gantry',
          'XYZ screw pick-and-place gantry' if z_axis else 'Twin-screw inspection bridge',
          'Two encoder-equipped X drives carry a transverse screw axis and a short vertical pick slide.' if z_axis else
          'Three encoder-equipped screw drives raster a camera above stationary parts. The two X carriages share a single commanded displacement.',
          'Transfer IC trays between nests separated by 240 mm in X and 180 mm in Y. Mount a pickup head outboard of the Y bridge.' if z_axis else
          'Inspect two rows of solder joints with a line-scan head. Keep the board fixture fixed below the bridge.',
          'Order the LSQ gantry components with matched AP200 plates. Square both X screws on coplanar risers. Use the '
          +('X-MCC4-KX15B controller kit, three MC10T3 leads and one MC10T3L300. Attach the short stage via AB151. ' if z_axis else
            'X-MCC3-KX15B controller kit with three MC10T3 leads. ')+
          'Slave and reference both X drives together before traversing. Plate outlines and motor tails are simplified. Set the final riser spacing using the supplied plates.',
          ['gantry','портал','pick and place' if z_axis else 'контроль плат'],
          '240 × 180 mm transfer with 32 mm Z approach' if z_axis else '250 mm lines at 40 mm pitch',
          LSQ_FIX+' per rail', LSQ_GRID, phases)
    linear(c,'x','Paired X screws','X',[0,0,0,240,240,240,0] if z_axis else [0,-125,125,125,-125,0])
    linear(c,'y','Bridge traverse','Y',[0,0,0,180,180,180,0] if z_axis else [0,-20,-20,20,20,0],'x')
    x0,y0=(-120,-90) if z_axis else (0,0)
    plates=[]
    for sign in [-1,1]:
        side='Near' if sign==-1 else 'Far'
        rail=lsq(c,side,(0,150*sign,0),'X',300,'x',external=True,offset=x0)
        plate=side+' adapter'
        plates.append(plate)
        ln=218.4 if sign==-1 else 287.1
        c.box(plate,(x0-36.15,150*sign-36.15 if sign>0 else -150-ln+36.15,45.5),(72.3,ln,9.5),GUIDE,'x')
        for x,y in product((-25,25),(-12.5,12.5)):
            c.hole(plate,(x+x0,150*sign+y,44.5),6.6,12)
            c.hole(plate,(x+x0,150*sign+y,48.8),11,7)
        for x in (-25,25):
            c.hole(plate,(x+x0,150*sign,44.5),6,12)
    lsq(c,'Bridge',(x0,0,55),'Y',300,'y','x',external=True,offset=y0)
    lsq_stock(c,rail,300,'B','Install two as the paired X drives and the third across their carriages.',3,True)
    c.stock('ap200-pair','LSQ gantry crossmember adapters','Zaber AP200','Use the supplied fasteners. Keep home and away plates on their respective ends.',
            specs={'Plate thickness':'9.5 mm'},seat={'Fixing':'M6 · 25 × 50 mm'},bodies=plates)
    if z_axis:
        linear(c,'z','Pick slide','Z',[0,-32,0,0,-32,0,0],'y')
        c.box('Bracket foot',(x0-43.5,y0-31,100.5),(87,62,6),LINK,'y')
        c.box('Bracket back',(x0+37.5,y0-31,106.5),(6,62,119),LINK,'y')
        for u,v in product((-25,25),(-12.5,12.5)):
            c.hole('Bracket foot',(x0+u,y0+v,99.5),6.7,8)
        for v,w in product((-25,25),(-12.5,12.5)):
            c.hole('Bracket back',(x0+36.5,y0+v,163+w),6,8,axis='X')
        c.stock('ab151-angle','Vertical slide bracket','Zaber AB151','Mount the short axis to the outside face. Hardware included.',
                specs={'Angle':'90°'},seat={'Mount':'M6 at 25 mm pitch'},bodies=['Bracket foot','Bracket back'])
        z=lsq(c,'Lift',(x0+43.5,y0,163),'Z',75,'z','y',external=True)
        lsq_stock(c,z,75,'A','Fit the 75 mm fine-pitch slide with the motor up. Reserve room below the saddle.',external=True)
    return c


def lift(c,z,parent):
    """Vertical-stage envelope, 40 mm guided elevator with an 80 mm platform."""
    assert max(c.joints['lift']['values'])<=40 and min(c.joints['lift']['values'])>=0
    c.box('Lift plinth',(-40,-40,z),(80,80,12),BED,parent)
    # Corner clearances for the base hardware and access from below.
    for u,v in product((-25,25),repeat=2):
        c.hole('Lift plinth',(u,v,z-1),6.6,14)
    c.box('Lift housing',(-40,-40,z+12),(80,80,80),COVER,parent)
    c.covers.extend(['Lift housing','Guided riser'])
    c.cut('Lift housing',(-33,-33,z+17),(66,66,76))
    c.box('Vertical drive',(-37,40,z+10),(74,80,76),INK,parent)
    c.cyl('Lift handwheel',(0,120,z+47),26,12,STEEL,'Y',parent)
    # An axial section exposes the rotating screw and translating captive nut.
    c.cut('Lift housing',(-13,-41,z+20),(26,10,73))
    c.box('Guided riser',(-32.8,-32.8,z+25),(65.6,65.6,70.6),STEEL,'lift')
    c.cut('Guided riser',(-12,-34,z+24),(24,44,73))
    s=Rail(c,'Lift',(0,0,z),'ZXY')
    s.screw('lift',17,73,0,10,1.2192)
    nut=s.box('Nut',27,-12,-10,14,24,20,LINK,'lift')
    s.hole(nut,26,0,0,10.6,16,0)
    c.box('Lift deck',(-40,-40,z+95.6),(80,80,10),LINK,'lift')
    for u,v in product((-25,0,25),repeat=2):
        c.hole('Lift deck',(u,v,z+96.6),6,10)
    c.stock('stage-x-vsr40a','Guided vertical lift','Zaber X-VSR40A',
            'Mount the complete lift by its lower plate. Include the supplied mounting set. Leave the rear motor and adjuster clear.',
            specs={'Lift':'40 mm','Platform':'80 × 80 mm','Closed height':'105.6 mm'},
            seat={'Top':'M6 on 25 mm pitch'},bodies=['Lift plinth','Lift housing','Vertical drive','Lift handwheel','Guided riser','Lift deck',*s.names])


def rotary(c,z,parent):
    """Place the worm drive to one side of the screw rail, avoiding the motor cap."""
    c.box('Worm base',(-37,-37,z),(74,82,31),BED,parent)
    c.covers.append('Worm base')
    c.hole('Worm base',(0,0,z-1),30,33)
    # The worm and gear are shown as pitch envelopes with a witness stripe.
    c.hole('Worm base',(0,0,z+12),54.4,20)
    c.ring('Worm wheel',(0,0,z+13),54,30,18,DRIVE,group='yaw')
    c.cut('Worm base',(-36.6,-16,z+14),(10.2,62,18))
    s=Rail(c,'Table',(0,0,z),'YXZ')
    rotor=s.motor('yaw','worm input',(-15,-31.5,20),3)
    worm=s.cyl('Worm shaft',-15,-31.5,20,8.8,60,DRIVE,rotor)
    s.cut(worm,-16,-32.5,23.8,62,2,2)
    s.box('Rotation mark',-15,-32.5,23.8,60,2,.4,MARK,rotor)
    for u,v in product((-25,25),repeat=2):
        c.hole('Worm base',(u,v,z-1),6.6,33)
    c.box('Worm motor',(-34,45,z),(43,89,40),INK,parent)
    c.cyl('Angle knob',(-12.5,134,z+20),19,14.6,STEEL,'Y',parent)
    c.ring('Index rim',(0,0,z+31),60,30,7.2,OUTPUT,group='yaw')
    for u,v in product((-12.5,12.5),repeat=2):
        c.hole('Index rim',(u,v,z+30),4,10)
    c.hole('Index rim',(24,0,z+36),3,3)
    c.stock('stage-x-rsw60a','Worm rotary axis with through aperture','Zaber X-RSW60A',
            'Install the indexer using the factory fixing set. Keep its motor transverse to the supporting slide. Route cables off the fixed housing.',
            specs={'Rotation':'Continuous','Turntable':'Ø60 mm','Clear bore':'30 mm'},
            seat={'Base':'50 × 50 mm','Table':'4 × M4, 25 × 25 mm'},bodies=['Worm base','Worm motor','Angle knob','Index rim','Worm wheel',*s.names])


def stacked(kind):
    """Stackable stages. Upper rail bases and all downstream axes ride their parent."""
    rsw='4 × M4 on 25 mm square, Ø60 mm rotary table'
    vsr='80 × 80 mm platform, M6 holes on 25 mm pitch'
    if kind=='xz':
        c=job('fixture-xz-inserter','XZ connector insertion slide',
            'A side-facing vertical carriage rides on a horizontal screw stage. The carrier leaves the space above the receiving fixture open.',
            'Bring a compliant test plug down onto two sockets separated by 110 mm. Attach the connector holder to the vertical carriage.',
            'Use the upright end mounting holes inside the Z stage. Set the motor uppermost. Reference the upper clearance position before translating. Provide a compliant connector holder with a travel stop.',
            ['insertion','вставляння','роз’єм'],'110 mm station pitch, 26 mm descent',LSQ_FIX,LSQ_GRID,
            ['Approach first socket','Withdraw','Transfer','Approach second socket','Withdraw','Return'])
        linear(c,'x','Socket pitch','X',[0,0,0,110,110,110,0])
        linear(c,'z','Test stroke','Z',[0,-26,0,0,-26,0,0],'x')
        start=-55
    elif kind=='xyz':
        c=job('screw-xyz-dispensing','XYZ dispensing robot',
            'Two stacked horizontal screw slides carry an upright fine-pitch Z axis with a lateral tool face.',
            'Lay four straight adhesive beads around a 90 × 60 mm electronics cover. A side-mounted dispense valve must overhang the stationary nest.',
            'Square the Y base to X with the assembly square and attach Z upright via the end block. Use a coordinated controller for uninterrupted beads or stop flow at each corner. Calibrate the tip offset and retract before returning.',
            ['dispensing','дозування','герметик'],'90 × 60 mm bead with 18 mm Z clearance',LSQ_FIX,LSQ_GRID,
            ['Lower needle','Long edge','Short edge','Long return','Close path','Lift needle'])
        linear(c,'x','Long bead','X',[0,0,90,90,0,0,0])
        linear(c,'y','Short bead','Y',[0,0,0,60,60,0,0],'x')
        linear(c,'z','Nozzle lift','Z',[0,-18,-18,-18,-18,-18,0],'y')
        start=-45
    elif kind=='xyyaw':
        c=job('xy-theta-alignment','XYθ fiducial alignment table',
            'A through-bore worm table turns above two orthogonal screw stages. The nest can translate and rotate under a fixed camera.',
            'Register a small printed circuit carrier to two fiducials before a separate robot places a connector.',
            'Square the two lower stages. Mount the rotary unit on the Y carriage with its motor across the rail. Check the restricted travel window before homing. Calibrate the camera-to-center offset using two fiducials.',
            ['XY theta','юстування','орієнтація'],'30 mm X, 24 mm Y and 12° angular correction',LSQ_FIX,rsw,
            ['Find fiducial','Correct heading','Correct position','Release correction','Park'])
        linear(c,'x','Registration X','X',[0,30,30,26,30,0])
        linear(c,'y','Registration Y','Y',[0,-24,-24,-20,-24,0],'x')
        start=0
    elif kind=='shuttle':
        c=job('lift-transfer-nest','Lift-and-transfer shuttle',
            'An enclosed vertical lift keeps the upper nest horizontal as a screw shuttle moves between stations.',
            'Raise a machined part off a conveyor pallet, carry it to an adjacent gauge and lower it onto the gauge supports.',
            'Bolt the lift to the X carriage with the motor perpendicular to the rail. Restrict X to the modeled central window. Set the deck below both handoff levels before referencing the slide.',
            ['transfer','підйомник','палета'],'180 mm transfer and 30 mm pickup',LSQ_FIX,vsr,
            ['Raise nest','Carry to gauge','Lower nest','Return empty'])
        linear(c,'x','Pallet transfer','X',[0,0,180,180,0])
        start=-90
    elif kind=='liftindex':
        c=job('lift-rotate-nest','Lift-and-turn pallet locator',
            'A short guided elevator raises the work above the locating stops before a rotary faceplate indexes it.',
            'Inspect opposite faces of a small housing without handing it to a second gripper. Bolt its nest to the rotating rim.',
            'Mount the worm table directly on the lift with the motor pointing away from the lift controller. Set the raised position high enough to clear the surrounding stops. Index only after the platform rises.',
            ['index lift','підйом поворот','індексація'],'32 mm clearance and 180° reorientation','Lift base · 50 mm square',rsw,
            ['Clear stops','Index second face','Reseat','Raise','Undo rotation','Reseat'])
        linear(c,'lift','Elevator','Z',[0,32,32,0,32,32,0])
        lift(c,0,'base')
        c.joint('yaw','Part rotation','Z',(0,0,105.6),[0,0,180,180,180,0,0],parent='lift')
        rotary(c,105.6,'lift')
        return c
    elif kind=='radial':
        c=job('radial-seam-stage','Radial seam inspection positioner',
            'A screw traverse selects an inspection radius while a worm table turns a circular workpiece under a stationary probe.',
            'Inspect two concentric sealing tracks on a valve cover. Center the cover on a jig fixed to the rotating face.',
            'Aim the worm motor across the slide. Dial in the center and run one revolution at each radius. Shift only when the probe is clear. Restrict use to the central X window.',
            ['radial scan','шов','кругове сканування'],'Two revolutions, radial step 18 mm',LSQ_FIX,rsw,
            ['Scan inner seam','Step outward','Scan outer seam','Reset radius'])
        linear(c,'x','Seam radius','X',[0,0,18,18,0])
        start=0
    else:
        raise ValueError(kind)
    grouped=kind in ('xyz','xyyaw')
    travel=300 if kind=='shuttle' else 150
    x=lsq(c,'Cross slide',XY0,'X',travel,'x',offset=start)
    lsq_stock(c,x,travel,'B','Fit two screw axes at right angles. Keep the moving X table near center while tightening the upper stage.' if grouped else
              'Reference the stage on a flat bed. Place the drive end clear of the transfer window.',2 if grouped else 1)
    parent='x'
    height=45.5
    y0=-30 if kind=='xyz' else 0
    if grouped:
        lsq(c,'Long slide',(start,0,height),'Y',150,'y','x',offset=y0)
        c.use('socket-head-cap','m6-12','Join the Y base to the X carriage on 25 × 50 mm centers. Allow for the 7.5 mm base thickness and check engagement.',qty=4)
        parent='y'
        height+=45.5
    if kind in ('xz','xyz'):
        lift_axis=lsq(c,'Vertical',(start-15.6,y0,height+84.5),'Z',75,'z',parent,face_mount=True)
        lsq_stock(c,lift_axis,75,'A','Seat the far end on the supporting carriage. Use the internal end access and factory fixing set. Check tool overhang.')
    elif kind=='shuttle':
        linear(c,'lift','Nest clearance','Z',[0,30,30,0,0],'x')
        lift(c,height,'x')
    else:
        c.joint('yaw','Rotary registration','Z',(0,0,height),
                [0,0,-12,-12,0,0] if grouped else [0,360,360,0,0],parent=parent)
        rotary(c,height,parent)
    return c


def micro():
    c=job('micro-xy-probe','Miniature XY probe table',
        'Two compact motorized stages stack directly on a 20 mm mounting grid. The axes carry a small test nest under a stationary probe.',
        'Move a six-position sensor strip beneath a fixed optical probe. The 18 mm pitch by 12 mm pattern fits inside both 50.8 mm strokes.',
        'Attach the lower stage to an M3 grid and fit the second stage across its carriage with the supplied low-profile hardware. Align the upper stage to a square before tightening. Support moving cables off the sensing area.',
        ['miniature','microscope','мікропозиціонування'],'36 × 12 mm zigzag, six measurement sites',
        'Low-profile M3, 20 × 20 mm','M3 on 10 mm pitch',['Index 2','Index 3','Change row','Index 5','Index 6','Return'])
    linear(c,'x','Probe pitch','X',[0,18,36,36,18,0,0])
    linear(c,'y','Probe row','Y',[0,0,0,12,12,12,0],'x')
    for axis,order,z,dx,shift,group,parent in [('X','XYZ',0,0,-18,'x','base'),('Y','YXZ',21,-18,-6,'y','x')]:
        s=Rail(c,axis,(dx,0,z),order)
        b=s.box('Base',-50.6,-15,0,101.2,30,3.7,BED,parent)
        for u,v in product((-10,10),repeat=2):
            s.hole(b,u,v,-1,3.4,6)
        for i,v in enumerate((-9.5,9.5)):
            s.box('Runner '+str(i+1),-50.6,v-2.5,3.7,101.2,5,7.3,STEEL,parent)
        s.box('Stop',-58.8,-15,0,8.2,30,15.4,INK,parent)
        s.box('Control',50.6,-12,0,65.5,24,20.5,INK,parent)
        s.cyl('Knob',116.1,0,10,13,13.9,COVER,parent)
        s.screw(group,-50.6,101.2,7.4,5.5,.6096)
        carriage=s.box('Table',shift-22.5,-22.5,11,45,45,10,OUTPUT,group)
        c.covers.extend([carriage,axis+' Runner 1',axis+' Runner 2'])
        for u,v in product((-15,-5,5,15),repeat=2):
            s.hole(carriage,shift+u,v,15,3,7)
        for u,v in product((-10,10),repeat=2):
            s.hole(carriage,shift+u,v,10,3,12)
        s.box('Feed block',shift-7,-5,4.1,14,10,6.9,LINK,group)
        s.hole(axis+' Feed block',shift-8,0,7.4,6,16,0)
        if axis=='X':
            c.stock('stage-x-lsm050a','Miniature fine screw axis','Zaber X-LSM050A',
                'Use one unit on the base and the other across the first carriage. Retain both removable plates.',
                qty=2,specs={'Stroke':'50.8 mm','Overall length':'188.8 mm','Stage height':'21 mm'},
                seat={'Interface':'M3 at 20 mm square'},bodies=s.names)
    return c


def designs():
    yield bridge(True)
    yield bridge(False)
    for kind in ('xyz','xyyaw','xz','liftindex','shuttle','radial'):
        yield stacked(kind)
    yield micro()
    for option in ('xyz','quad','dual'):
        yield belt_portal(option)
    yield lance()
    yield track()


BELT_LEAD = 90
PITCH_RADIUS = BELT_LEAD/tau
HALF_BELT = .9


def pulley(s,group,frame,u,w,side,*,idler=False):
    """Pulley, shaft and a recessed eccentric index on the non-drive side."""
    name='Idler' if idler else 'Pulley'
    rotor=s.motor(group,name.lower()+' rotation',(u,0,w),BELT_LEAD,axis=1,
                  reverse=s.order!='XYZ',idler=idler)
    s.cut(frame,u-16,-9,w-16,32,18,32)
    s.hole(frame,u,-41,w,8.4,82,1)
    s.cyl(name+' axle',u,-40,w,8,80,STEEL,rotor,1)
    wheel=s.cyl(name,u,-8.5,w,2*(PITCH_RADIUS-HALF_BELT-.08),17,DRIVE,rotor,1)
    s.hole(wheel,u,-9,w,8,18,1)
    cap=-40 if side>0 else 36
    s.hole(frame,u,cap-1,w,25,6,1)
    flange=s.cyl(name+' hub',u,cap,w,24,4,DRIVE,rotor,1)
    s.hole(flange,u,cap-1,w,8,6,1)
    s.hole(flange,u+8,cap-1,w,5,6,1)
    s.cyl(name+' index',u+8,cap,w,5,4,MARK,rotor,1)


def belt(c,tag,origin,order,travel,parent,group,span=0,side=1,passive=False,integrated=False):
    """LC40 profile. The nominal length already includes both 40 mm pulley ends.
    The carriage center spacing consumes part of the single-carriage stroke.
    """
    s=Rail(c,tag,origin,order)
    offset=-origin[s.perm.index(0)]
    assert max(abs(v+offset) for v in c.joints[group]['values'])<=(travel-span)/2
    b=travel/2+36
    beam=s.box('Channel',-b,-40,0,2*b,80,38,COVER,parent)
    for v in (-40,33):
        s.cut(beam,-b-1,v,16,2*b+2,7,8)
    for v in (-24,16):
        s.cut(beam,-b-1,v,-1,2*b+2,8,8)
    # The dual rail ways sit above the belt return channel. A single body
    # joins both bearing lands under the top surface of each carriage.
    for i,v in enumerate((-23,23),1):
        s.box('Way '+str(i),-b,v-5,38,2*b,10,2,STEEL,parent)
    if not passive:
        # A fixed envelope represents the flexible belt. The clamped part
        # travels with the saddle and both pulleys turn at the pitch radius.
        c.specs['Belt model']='Fixed belt path, moving clamps and indexed pulleys'
        s.cut(beam,-b-1,-9,2,2*b+2,18,37)
        c.covers.append(beam)
        radius=PITCH_RADIUS
        center=b+20
        for sign,name in ((1,'Drive'),(-1,'Return')):
            frame=s.box(name+' housing',b if sign>0 else -b-40,-40,0,40,80,40,BED,parent)
            c.covers.append(frame)
            s.cut(frame,b-1 if sign>0 else -b-21,-9,2,22,18,39)
            pulley(s,group,frame,sign*center,20,side,idler=sign<0)
            wrap=s.cyl(name+' wrap',sign*center,-7,20,2*(radius+HALF_BELT),14,INK,parent,1)
            s.hole(wrap,sign*center,-8,20,2*(radius-HALF_BELT),16,1)
            s.cut(wrap,center-16 if sign>0 else -center,-8,4,16,16,32)
            s.box(name+' strand',-center,-7,20+sign*radius-HALF_BELT,2*center,14,2*HALF_BELT,INK,parent)
        # Leave the brake / cable side outside the adjacent swept carriage.
        length=112 if integrated else 92
        y=40 if side>0 else -40-length
        motor=s.box('Motor',b+20-28.5,y,-8.5,57,length,57,INK,parent)
        s.box('Encoder',b+20-21,y+length if side>0 else y-12,-1,42,12,42,GUIDE,parent)
        for u in (-23.57,23.57):
            for w in (-23.57,23.57):
                s.hole(motor,b+20+u,y-1,20+w,4.3,length+2,1)
    for i,pos in enumerate((-span/2,span/2) if span else (0,),1):
        pos+=offset
        plate=s.box('Carriage '+str(i),pos-36,-33,40,72,66,10.7,OUTPUT,group)
        if not passive:
            clamp=20+PITCH_RADIUS+HALF_BELT
            s.box('Belt clamp '+str(i),pos-14,-8,clamp,28,16,40-clamp,LINK,group)
        for u,v in product((-25,25),(-12.5,12.5)):
            s.hole(plate,u+pos,v,42.7,4,9)
    return s.names


def ram(c,origin,order,travel,group,parent):
    """Stationary drive around a translating LC40C cantilever. The tool end
    points towards negative axial coordinates, at u = -145 when retracted."""
    r=Rail(c,'Ram',origin,order)
    assert min(c.joints[group]['values'])>=-travel and max(c.joints[group]['values'])==0
    body=r.box('Fixed head',-67.5,-40,0,135,80,96,LINK,parent)
    c.covers.append(body)
    r.cut(body,-68.5,-36.5,45.5,137,73,41)
    for u,v in product((-52.5,52.5),(-11,11)):
        r.hole(body,u,v,-1,3,7)
    for u,v in product((-25,0,25),(-12.5,12.5)):
        r.hole(body,u,v,-1,4,7)
    # Mounting face and encoder are a simplified fixed drive cartridge.
    length=190.8 if travel==100 else 134.8
    r.box('Motor',-28.5,40,0,57,length-20,57,INK,parent)
    r.box('Motor cap',-22,40+length-20,6.5,44,20,44,GUIDE,parent)
    # Travel is negative so the moving profile starts nearer its forward end.
    start=-145
    bar=r.box('Moving profile',start,-36,46,travel+250,72,40,STEEL,group)
    # On the cantilever the motor stays stationary. The underside of the
    # translating beam carries a finite toothed strip, like a flexible rack.
    pulley(r,group,body,0,46+HALF_BELT-PITCH_RADIUS,1)
    r.cut(bar,start+73,-8,45,travel+178,16,2.8)
    r.box('Rack belt',start+73,-7,46,travel+177,14,2*HALF_BELT,INK,group)
    for v in (-36,29):
        r.cut(bar,start-1,v,62,travel+252,7,8)
    r.cut(bar,start-1,-4,79,travel+252,8,8)
    foot=r.box('End flange',start,-36,41.5,72,72,4.5,OUTPUT,group)
    for u,v in product((-25,0,25),(-12.5,12.5)):
        r.hole(foot,start+36+u,v,40.5,4,7)
        r.hole(bar,start+36+u,v,45,4,4.5)
    return r.names


def belt_portal(kind):
    quad=kind!='dual'
    with_z=kind=='xyz'
    if with_z:
        c=job('belt-cartesian-palletizer','XYZ belt palletizing portal',
            'Two synchronized drives carry a crossbeam and guide. A four-carriage platform supports an inverted moving Z beam with a stationary motor and brake.',
            'Carry cartons between a pickup point and a pallet grid. Attach the vacuum array to the lower end of the moving ram.',
            'Use the LC40 XYZ gantry kit with the X-MCC4 controller. Fit the brake-equipped motor to the LC40C and square the X pair. Set raised rail supports to clear the descending ram and tool. Configure the vertical brake and interlock the lateral transfer to the raised position.',
            ['cartesian gantry','палетизатор','портальний робот'],'460 × 360 mm transfer, 80 mm descent',
            LC_FIX+' · paired rails','LC40C end · M4 on 25 mm pitch',
            ['Lower','Lift clear','Carry carton','Place','Retract','Return'])
        linear(c,'x','Paired belt drives','X',[0,0,0,460,460,460,0])
        linear(c,'y','Pallet row','Y',[0,0,0,360,360,360,0],'x')
        x0,y0=-230,-180
        linear(c,'z','Vertical ram','Z',[0,-80,0,0,-80,0,0],'y')
    elif quad:
        c=job('quad-tool-bridge','Four-carriage process gantry',
            'A belt-driven cross slide shares a wide tool deck with a parallel passive guide. Four bearing points spread a long tool’s moment across both rails.',
            'Move a wide line illuminator and camera over three tray lanes. Register the camera at the deck center and keep the illumination offset fixed.',
            'Order the LC40 dual-motor quad-carriage gantry with X-MCC3-KX14B. Fit both rails on a common plane. Bolt AP246 to the four Y carriages with its cable tab away from the working envelope. Verify parallelism over both diagonals.',
            ['quad carriage','широкий портал','камера'],'400 mm lines at 140 mm row spacing',
            LC_FIX+' · paired rails','AP246 · M6 metric grid on 190 × 220 mm deck',
            ['Scan row one','Index','Scan row two','Index','Scan row three','Park'])
        linear(c,'x','Bridge drive','X',[0,400,400,0,0,400,0])
        linear(c,'y','Crossbeam','Y',[0,0,140,140,280,280,0],'x')
        x0,y0=-200,-140
    else:
        c=job('belt-xy-router','Dual-drive XY sorting portal',
            'Two synchronized belt axes translate a single crossbeam. The third drive routes the tool between one infeed and three outfeed nests.',
            'Position a small part sorter above three parallel conveyor lanes. Attach a short lifting gripper to the cross carriage.',
            'Use the LC40 dual-motor XY kit with X-MCC3-KX14B. Supply a level extrusion frame. Install the two X drives on the outside faces, square their home positions and configure gantry lock before attaching a payload.',
            ['belt gantry','ремінний портал','сортування'],'320 mm transfer to bins on 180 mm centers',LC_FIX+' · paired rails',LC_GRID,
            ['Left bin','Feed','Center bin','Feed','Right bin','Feed'])
        linear(c,'x','Infeed traverse','X',[0,320,0,320,0,320,0])
        linear(c,'y','Bin selection','Y',[0,-180,0,0,0,180,0],'x')
        x0,y0=-160,0
    travel=750 if with_z else 650 if quad else 500
    # The lower pair supports both ends of the bridge, leaving the middle
    # unobstructed. The twin-bearing version adds a second guide, not a motor.
    side=travel/2+17
    gap=62.5 if quad else 0
    for sign in [-1,1]:
        xrail=belt(c,'Near' if sign<0 else 'Far',(-x0,side*sign-y0,0),'XYZ',travel,
                   'base','x',2*gap,sign)
    belt(c,'Bridge',(-gap,-y0,50.7),'YXZ',travel,'x','y',150 if quad else 0,-1)
    code=f'LC40B{travel:04d}'+('-N2' if quad else '')
    c.stock('belt-'+code.lower(),'Powered '+code+' belt axis','Zaber '+code+' with NMS23-E08P1T3A',
            'Each drive line requires one motor, AC183 coupling and AP187 sensor bracket. Order the matching gantry fastener set K0068'+(' twice.' if quad else '.'),
            qty=3,specs={'Rail length':f'{travel+152} mm','Carriages':'2' if quad else '1'},
            seat={'Base':LC_FIX,'Carriage':LC_GRID},bodies=xrail)
    if quad:
        ref=f'LC40G{travel+50:04d}-N2'
        second=belt(c,'Follower',(gap,-y0,50.7),'YXZ',travel,'x','y',150,passive=True)
        c.stock('guide-'+ref.lower(),ref+' passive cross guide','Zaber '+ref,
                'Install the passive side parallel to the powered crossbeam. Couple the carriages using the common AP246 plate.',
                specs={'Carriages':'2'},seat={'Base':LC_FIX},bodies=second)
        deck='Carriage bridge'
        c.box(deck,(-95,-110,101.4),(190,220,6.4),LINK,'y')
        for ux,uy in product((-62.5,62.5),(-75,75)):
            for u,v in product((-12.5,12.5),(-25,25)):
                c.hole(deck,(ux+u,uy+v,100.4),4.5,9)
        for u,v in product((-25,25),(-25,25)):
            c.hole(deck,(u,v,100.4),6,9)
        for v in (-25,25):
            c.hole(deck,(75,v,100.4),6,9)
        c.stock('ap246-plate','Quad carriage deck','Zaber AP246',
                'Use the 16 M4 deck holes over the four carriage patterns. The cable guide extension and secondary mount holes are omitted.',
                specs={'Main deck':'190 × 220 × 6.4 mm'},seat={'Guide centers':'125 mm'},bodies=[deck])
    if with_z:
        # AP266 projects beyond the deck edge to support the fixed Z head.
        c.box('Ram adapter',(-12,-48,107.8),(152,96,6),GUIDE,'y')
        for u,v in product((25,75),(-25,25)):
            c.hole('Ram adapter',(u,v,106.8),6.5,8)
        for u,v in product((109,134),(-25,25)):
            c.hole('Ram adapter',(u,v,106.8),4.5,8)
        c.stock('ap266-plate','Ram mounting plate','Zaber AP266',
                'Join the quad carriage and the stationary Z drive with the matching factory screws. The plate is shown as a mounting envelope.',
                specs={'Thickness':'6 mm'},seat={'Footprint':'152 × 96 mm'},bodies=['Ram adapter'])
        bodies=ram(c,(101,0,181.3),'ZYX',100,'z','y')
        for u,v in product((109,134),(-25,25)):
            c.hole('Ram Fixed head',(u,v,112.8),4,9)
        c.stock('lc40c-braked','Short braked vertical cantilever','Zaber LC40C0100-KM04B',
                'Use the NMS23-BE08P1T10A brake motor kit, AC183 and AP265. Keep the 350 mm moving beam clear at both ends.',
                specs={'Stroke':'100 mm','Beam length':'350 mm'},seat={'Tool':'M4 on 25 mm grid'},bodies=bodies)
    return c


def lance():
    c=job('extendable-inspection-lance','Cantilever inspection lance',
        'A fixed drive cartridge advances a slender profile through a narrow opening. Both the tip and the rear overhang translate.',
        'Insert an inspection camera into a deep tote from a service opening. Route its lead along the moving beam and provide a return loop.',
        'Bolt the fixed head to a vertical support with room for the retracted profile. Use the LC40C kit with the external stepper controller. Fit the sensor, measure the cantilever deflection and set both approach limits before imaging.',
        ['cantilever','телескопічна вісь','інспекція'],'220 mm insertion plus 50 mm close approach',
        'M4 on 25 mm grid','M4 end pad at 25 mm pitch',['Enter tote','Approach surface','Withdraw to opening','Park'])
    linear(c,'insert','Lance extension','X',[0,-220,-270,-220,0])
    ram(c,XY0,'XYZ',300,'insert','base')
    c.stock('lc40c-access','Motorized horizontal cantilever','Zaber LC40C0300-KM04',
            'Order the 300 mm unit with matching external-controller motor kit, coupling and limit switch. Supply power and a compatible controller.',
            specs={'Stroke':'300 mm','Beam length':'550 mm'})
    return c


def track():
    c=job('robot-seventh-axis','Seventh axis for a lightweight arm',
        'An encoder-equipped belt moves a pair of bearing carriages and a common adapter along the front of two workstations.',
        'Relocate a small inspection arm between fixtures 1.2 m apart. Move the arm to a folded travel pose before transferring.',
        'Support the extrusion continuously and leave clearance beneath the side motor. Set the carriage centers to 150 mm with the plate loose. Tighten only after a full hand traverse. Use the integrated drive for indexed stops, and verify arm overturning moments at maximum reach before use.',
        ['external axis','robot track','сьома вісь','рейка робота'],'1,200 mm between stations with a midway stop',
        LC_FIX,'4 × M6 on a 50 mm square',['First cell','Second cell','Midpoint'])
    linear(c,'travel','Arm translation','X',[0,-600,600,0])
    rail=belt(c,'Track',XY0,'XYZ',1500,'base','travel',150,integrated=True)
    c.stock('lc40b-long-track','Long dual-carriage belt axis','Zaber LC40B1500-N2-KM01',
            'Specify two carriages and the X-NMS23 motor kit. The common plate fixes the usable carriage spacing.',
            specs={'Rail length':'1,652 mm','Carriage pitch here':'150 mm'},seat={'Carriage':LC_GRID},bodies=rail)
    c.box('Arm base',(-110,-40,50.7),(220,80,10),LINK,'travel')
    for x,y in product((-100,-50,50,100),(-12.5,12.5)):
        c.hole('Arm base',(x,y,49.7),4.5,12)
        c.hole('Arm base',(x,y,56.2),8,5.5)
    for x,y in product((-25,25),repeat=2):
        c.hole('Arm base',(x,y,49.7),6,12)
    c.stock('lc40-carrier-blank','Aluminum arm adapter stock','EN AW-6082 T6 · 220 × 80 × 10 mm',
            'Machine the blank as shown. Drill Ø4.5 at X ±50 and ±100, Y ±12.5 mm. Counterbore Ø8 by 4.5 mm from the top. Tap four M6 through holes at X and Y ±25 mm. Coordinates refer to the plate center.',
            specs={'Stock':'Plate cut to size'},seat={'Machining':'Required, finished pattern shown'},bodies=['Arm base'])
    c.use('socket-head-cap','m4-10','Fasten the adapter through the eight counterbores. Nominal thread engagement is 4.5 mm.',qty=8)
    return c
