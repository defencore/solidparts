"""Open Cartesian FFF machines. Coordinates in mm, Z up, nozzle over front left at home."""
from itertools import product
from math import cos, pi, sin, tau

from cell import Cell
from cell_axis import Rail
from cell_tools import printhead, AL, DARK, BLACK, STEEL, BLUE, TEAL, ORANGE, GOLD

PITCH = 20 / pi    # GT2 20-tooth pitch radius
TIP_GAP = .25


def made(c, slug, name, stock, note, body, qty=1):
    key = 'open3d-' + slug
    c.machined.add(key)
    c.stock(key, name, stock, note, qty, bodies=[body])


def guide(c, s, length, center, group, v=10, w=20):
    """HIWIN MGN12H. Normal is reversed on the front of both Z uprights."""
    parent = c.joints[group]['parent']
    # The vertical guides stand on the front face of a rear upright.
    def face(offset, depth):
        return w-offset-depth if group=='z' else w+offset
    way = s.box('Rail', -length/2, v-6, face(0,8), length, 12, 8, AL, parent)
    count = 1+(length-20)//25
    offset = (length-25*(count-1))/2
    for i in range(count):
        u = -length/2+offset+i*25
        s.hole(way, u,v,face(-1,10),3.4,10)
        s.hole(way, u,v,face(3.5,5),6,5)
    for edge in (-6.5,5.4):
        s.cut(way,-length/2-1,v+edge,face(4,1.4),length+2,1.1,1.4)
    block = s.box('MGN12H', center-16.2, v-13.5, face(3,10), 32.4, 27, 10, STEEL, group)
    s.cut(block, center-17, v-6.1, face(2,6.02), 34, 12.2, 6.02)
    for a, b in product((-10, 10), repeat=2):
        s.hole(block, center+a, v+b, face(9.5,4), 3, 4)
    ends = []
    for i, left in enumerate((-22.7,16.2), 1):
        cap = s.box('Return cap '+str(i),center+left,v-13,face(3,9.5),6.5,26,9.5,TEAL,group)
        s.cut(cap, center+left-1,v-6.1,face(2,6.02),8.5,12.2,6.02)
        ends.append(cap)
    if length != 300:
        code = f'open3d-mgn12h-{length}'
        if code not in c.stock_items:
            c.stock(code, f'HIWIN MGN12H guide · {length} mm', f'HIWIN MGN12H1R{length}Z0CM',
                    f'One long carriage on a {length} mm stainless rail. Request symmetric {offset:g} mm end distances.',
                    3 if length == 500 else 2, specs={'Length':f'{length} mm', 'Height':'13 mm','Carriage':'45.4 × 27 mm'},
                    seat={'Carriage':'4 × M3, 3.5 mm deep on 20 mm square',
                          'Rail':f'{count} × M3, pitch 25 mm, first hole {offset:g} mm from end'}, bodies=[way, block,*ends])


def pulley(c,s,u,rotor,parent,drive,n):
    """20T drive or twin bearing return. Pitch circles govern motion, not flange OD."""
    label = 'Driver' if drive else 'Idler'
    drum = s.cyl(label+' drum', u,-12,21.25,2*(PITCH-.55),7.5,GOLD,rotor,2)
    for w in (20.5,28.5):
        c.join_cyl(drum,s.point(u,-12,w),16,1,'Z')
    if drive:
        c.join_cyl(drum,s.point(u,-12,12),13.5,9,'Z')
        s.hole(drum,u,-12,11,5.04,20)
        s.hole(drum,u,-20,15.5,3,8,1)
        s.hole(drum,u,-12,15.5,3,8,0)
        if 'open3d-drive-20t' not in c.stock_items:
            c.stock('open3d-drive-20t','Gates PowerGrip 20T drive pulley','Gates G2GT-20-5-6',
                    'Fit the included set screws to the 5 mm motor shaft. Align the belt center 5 mm above the beam.',
                    n, specs={'Teeth':'20','Pitch':'2 mm'},seat={'Motor shaft':'5 mm','Belt':'6 mm'},bodies=[drum])
        return
    s.hole(drum,u,-12,19,10,12)
    bearings = []
    for i,w in enumerate((20.5,25.5),1):
        outer=s.cyl('Bearing shell '+str(i),u,-12,w,9.98,4,STEEL,rotor,2)
        s.hole(outer,u,-12,w-1,7.1,6)
        inner=s.cyl('Bearing bore '+str(i),u,-12,w,7,4,AL,parent,2)
        s.hole(inner,u,-12,w-1,5.02,6)
        bearings.extend([outer,inner])
    for i,w in enumerate((20,29.5),1):
        shim=s.cyl('Idler shim '+str(i),u,-12,w,7,.5,AL,parent,2)
        s.hole(shim,u,-12,w-1,5.05,2)
    screw=s.cyl('Idler axle',u,-12,-5,5,35.1,AL,parent,2)
    c.join_cyl(screw,s.point(u,-12,30),8.5,5,'Z')
    s.hole(screw,u,-12,32,4,4)
    if 'open3d-idler-20t' not in c.stock_items:
        c.stock('open3d-idler-20t','Gates PowerGrip 20T bearing idler','Gates G2GT-I-20-6',
                'The toothed idler includes two bearings. Check the supplied bearing stack width and shim the inner races only.',
                n,specs={'Teeth':'20','Bearings':'2 included, simplified races'},seat={'Axle':'5 mm','Belt':'6 mm'},bodies=[drum,*bearings])
        c.stock('open3d-idler-shim','Idler inner race shim','Team Saxo TS-912-S-0.5',
                'Seat one shim against each idler inner race. Match the final stack to the actual idler.',
                2*n,specs={'Dimensions':'5 × 7 × 0.5 mm'},bodies=[shim])


def gantry(c, tag, origin, group, size, center, side=0):
    """2040 beam, motor under the beam, offset rail above a pair of belt strands."""
    length = 500 if size == 'large' else 300
    axis = 'XYZ' if group == 'x' else 'YXZ'
    parent = c.joints[group]['parent']
    s = Rail(c, tag, origin, axis)
    beam = s.box('Beam', -length/2, -20, 0, length, 40, 20, DARK, parent)
    s.cut(beam,-length/2-1,7,18,length+2,6,3)
    s.cut(beam,-length/2-1,4.5,14,length+2,11,4)
    guide(c, s, length, center, group)
    span = length/2 - 25
    count = 3 if size=='large' else 2
    if 'open3d-rail-nut' not in c.stock_items:
        # Capture the first nut at its installed position. Repeated fasteners
        # are counted in the BOM and the machined holes repeat on a 25 mm pitch.
        pos = -length/2+12.5
        nut = s.box('Rail nut',pos-5,5,14.5,10,10,3.5,STEEL,parent)
        c.join_box(nut,s.point(pos-5,7.2,17.5),tuple((10,5.6,1.5)[i] for i in s.perm))
        s.hole(nut,pos,10,14,3,6)
        c.stock('open3d-rail-nut','M3 rail nut · 6 mm slot','MISUMI HNTT5-3',
                'Slide one nut into the top slot for each horizontal guide hole before closing the frame. The assembly shows the first one.',
                count*(length//25),seat={'Thread':'M3','Slot':'6 mm'},bodies=[nut])
    loop = []
    for sign, label in ((-1,'Drive'), (1,'Return')):
        u = sign*span
        rotor = s.motor(group, label.lower()+' pulley', (u,-12,24), 40, axis=2,
                        reverse=group == 'y', idler=sign > 0)
        if sign < 0:
            motor = s.box('Stepper', u-21.15, -33.15, -45, 42.3, 42.3, 40, BLACK, parent)
            c.join_cyl(motor,s.point(u,-12,-6),22,3,'Z')
            s.hole(motor,u,-12,-6,5.4,4)
            foot = s.box('Motor bracket', u-24, -36, -5, 48, 56, 5, BLUE, parent)
            s.hole(foot, u, -12, -6, 22.3, 7)
            s.hole(beam, u, -12, -1, 14, 22)
            for a, b in product((-15.5, 15.5), repeat=2):
                s.hole(foot, u+a, -12+b, -6, 3.3, 7)
                s.hole(motor, u+a, -12+b, -10, 3, 6)
                if b > 0:
                    s.hole(beam, u+a, -12+b, -1, 6.5, 22)
            for a in (-16,16):
                s.hole(foot, u+a, 10, -6, 5.4, 7)
            shaft=s.cyl('Motor shaft', u, -12, -5, 5, 24, AL, rotor, 2)
            s.cut(shaft,u-3,-15,4,6,1,16)
            if 'open3d-motor-foot' not in c.stock_items:
                made(c,'motor-foot','XY motor plate','48 × 56 × 5 mm aluminum',
                     'Drill 31 mm square and a 22.3 mm register. Bolt to the underside slot with two M5 screws.',
                     foot, 3 if size=='large' else 2)
        else:
            s.hole(beam, u, -12, -1, 5.2, 22)
        pulley(c,s,u,rotor,parent,sign<0,count)
        arc = s.cyl(label+' wrap', u, -12, 22, 2*(PITCH+.5), 6, BLACK, parent, 2)
        s.hole(arc, u, -12, 21, 2*(PITCH-.5), 8)
        s.cut(arc, u-8 if sign>0 else u, -20, 21, 8,16,8)
        belt = s.box(label+' span', -span, -12+sign*PITCH-.5, 22, 2*span, 1, 6, BLACK, parent)
        loop.extend([arc,belt])
    grip = s.box('Belt grip', center-10, -20.9, 21, 20, 20.9-12-PITCH-.5, 12, ORANGE, group)
    if group == 'x':
        # Transverse arm is integral to the saddle. The rear face of the head
        # mates to the arm at y = nozzle + 31. Leave 1 mm clear of the extrusion.
        reach = origin[2] - c.bed - TIP_GAP
        plate = s.box('Head bracket', center-23, -26, 33, 46, 50, 6, BLUE, group)
        c.join_box(plate, s.point(center-20, -26, 28-reach), (40,5,6+reach))
        for a, b in product((-15,15), (34,62)):
            s.hole(plate, center+a, -27, b-reach, 3.4, 7, 1)
        made(c, 'head-'+size, 'Direct-drive saddle · '+size,
             f'46 × 103 × {11+reach:g} mm aluminum blank',
             'Match the 5 mm upright to the head slots and the 6 mm flange to the carriage. Retain the front bridge over the motor for the cooling module.', plate)
    else:
        plate = s.box('saddle',center-32,-24,33,64,48,6,BLUE,group)
        if size == 'large':
            # The X drive hangs below its beam. This rear riser straddles it.
            c.join_box(plate, s.point(center+20,-24,38), (48,6,72))
            for a in (-10,10):
                s.hole(plate, center+19, a, 100, 5.4, 8, 0)
        if side <= 0:
            made(c, 'saddle-'+size, 'Y carriage bracket · '+size,
                 '64 × 48 × 77 mm angle blank' if side else '64 × 48 × 6 mm plate',
                 'Drill the 20 mm square pattern for the block. Fasten the moving cross member to the rear flange.'
                 if side else 'Drill for the MGN block, grip and moving bed carrier.',plate,2 if side else 1)
    for a,b in product((-10,10),repeat=2):
        s.hole(plate,center+a,10+b,32,3.4,8)
    key = 'open3d-gt2-'+size
    if key not in c.stock_items:
        cut = 4*span+100
        c.stock(key, f'Gates PowerGrip belt · {cut:g} mm cut', 'Gates M-BELT-LL-GT2-6',
                f'Each belt takes {cut:g} mm of continuous stock ({cut//100:g} × 100 mm units). '
                f'Allow 60 mm beyond the {cut-60:g} mm pitch loop for tensioning and trim to the clamp.',
                count,bodies=loop,specs={'Pitch':'2 mm','Travel':'40 mm/rev','Cut':f'{cut:g} mm'},seat={'Width':'6 mm'})
        made(c,'belt-grip','Open belt grip','20 × 2.1 × 12 mm aluminum',
             'Fit a clamp jaw to the saddle. Transfer the open belt profile and fastener pattern before final cutting.',grip,count)


def tool(c, x, y):
    filament = [0, 3, 6, 9, 12, 11, 0]
    rotation = [f*180/(pi*3.875) for f in filament]
    # Turn the donor head about Y, preserving its rear mounting surface and
    # reversing its printing direction. Positive Y rotation feeds at +X contact.
    at = c.bed+TIP_GAP
    c.joint('hob1','Extruder input','Y',(x+4.75,y,at+48),[-a for a in rotation],parent='x')
    c.joint('hob2','Opposing hob','Y',(x-4.75,y,at+48),rotation,parent='x')
    c.joint('fil','Filament advance',(0,0,-1),(x,y,at+48),filament,'slider','x')
    c.couplings.update(hob2='hob1', fil='hob1')
    for name, part in printhead().parts.items():
        part['group'] = dict(base='x', left='hob1', right='hob2', feed='fil')[part['group']]
        c.parts[name] = part
        c._edit(name,'move',axis=[0,1,0],angle=180,translate=(x,y,at+69))
    c.covers = ['Drive housing']
    c.use('hemera-xs-kit','default','Use the 24 V direct-drive kit including motor, fan, hot end, 0.4 mm nozzle and M3 slot nuts.')
    c.use('polymer-feedstock','default','One 1.75 mm spool. Confirm the flange spacing and bore before turning the support. Flexible filament between the fixed guide and moving inlet is omitted.')
    cooling(c,x,y,at)


def cooling(c,x,y,z):
    """Removable plenum and probe bridge. Coordinates reference the nozzle tip."""
    saddle = 'X Head bracket'
    # Bridge clears the stepper by 0.5 mm. Use a through window over the inlet.
    c.join_box(saddle,(x-18,y-22,z+69.5),(36,55,2))
    c.hole(saddle,(x,y,z+69),10,4)
    duct = 'Part cooling plenum'
    c.box(duct,(x-20,y-31,z+2),(40,19,67.5),BLUE,'x')
    # The fan face opens into a pocket, then a narrowing rectangular passage.
    c.hole(duct,(x,y-32,z+40),35,17,'Y')
    c.cut(duct,(x-11,y-29,z+4),(22,14,33))
    c.cut(duct,(x-8,y-23,z+4),(16,13,4))
    # Extend the discharge lip toward the print, keeping clear of the heater.
    c.join_box(duct,(x-10,y-14,z+2),(20,5,4))
    c.cut(duct,(x-8,y-15,z+3.5),(16,10,1.5))
    fan = 'Noctua part fan'
    c.box(fan,(x-20,y-43,z+20),(40,12,40),BLACK,'x')
    c.hole(fan,(x,y-44,z+40),36,14,'Y')
    # The impeller is represented by the hub and retaining struts.
    c.join_box(fan,(x-19,y-34,z+39),(38,2,2))
    c.join_box(fan,(x-1,y-34,z+21),(2,2,38))
    c.join_cyl(fan,(x,y-42,z+40),15,10,'Y')
    for a,b in product((-16,16),(24,56)):
        c.hole(fan,(x+a,y-44,z+b),4.3,14,'Y')
        c.hole(duct,(x+a,y-32,z+b),4,8,'Y')
    for a in (-13,13):
        c.hole(saddle,(x+a,y-17,z+69),3.4,4)
        c.hole(duct,(x+a,y-17,z+62),3,9)
    # Bridge over, rather than across, the fan intake. The probe is shown stowed.
    c.join_box(duct,(x-16,y-66,z+62),(32,37,5))
    for a in (-16,12):
        c.join_box(duct,(x+a,y-66,z+45),(4,12,19))
    c.join_box(duct,(x-16,y-66,z+43.3),(32,12,4))
    c.hole(duct,(x,y-60,z+42),9,7)
    probe = 'BLTouch probe'
    c.box(probe,(x-13,y-65.5,z+41.3),(26,11,2),AL,'x')
    c.join_cyl(probe,(x,y-60,z+7),12,35)
    c.join_cyl(probe,(x,y-60,z+3),2.2,5)
    for a in (-9,9):
        c.hole(duct,(x+a,y-60,z+43),3,5)
        c.hole(probe,(x+a,y-60,z+41),3.2,3)
    c.stock('open3d-part-fan','40 mm PWM part fan','Noctua NF-A4x10 24V PWM',
            'Mount with the pads fitted. Blow into the plenum. Keep the separate Hemera heatsink fan supplied with the extrusion kit.',
            specs={'Frame with pads':'40 × 40 × 12 mm'},seat={'Pattern':'32 mm square'},bodies=[fan])
    c.stock('open3d-probe','Retractable bed probe','ANTCLABS BLTouch Smart V3.1',
            'Install with the supplied mounting screws. The model shows a stowed pin 3 mm above the nozzle. Check deployment and calibrate the trigger point before homing.',
            specs={'Offset from nozzle':'X 0, Y −60 mm'},seat={'Mount':'2 × Ø3.2 mm on 18 mm centers'},bodies=[probe])
    made(c,'fan-duct','Cooling duct and probe bridge','40 × 57 × 68 mm heat-resistant polymer',
         'Fabricate with clear internal passages. Tap the fan bosses M4 and the probe and upper mounting holes M3. Check airflow and heater clearance at the outlet.',duct)
    c.screws('m4-16',4,'Fasten the fan to the duct through its four padded corners.')
    c.screws('m3-8',2,'Bolt the plenum to the saddle bridge from above.')
    c.covers.extend([fan,duct])
    c.seat.update({'Part cooling':'Outlet lip 2 mm above nozzle','Probe':'X 0, Y −60 mm · pin stowed +3 mm'})


def supply(c,large):
    """Fixed spool mast, removable retaining cap and a radiused filament fairlead."""
    y,z,base_z,length = (330,850,0,900) if large else (106,570,420,200)
    c.box('Spool mast',(-20,y-20,base_z),(20,40,length),DARK)
    c.use('profile-2040','s1000' if large else 's200',
          'Cut the rear spool mast to 900 mm.' if large else 'Use full height above the crown.')
    shaft='Spool axle'
    c.cyl(shaft,(0,y,z),70,6,BLUE,'X')
    c.join_cyl(shaft,(5,y,z),50,77,'X')
    c.hole(shaft,(66,y,z),5,18,'X')
    for a,b in product((-10,10),(-28,28)):
        c.hole(shaft,(-1,y+a,z+b),5.5,8,'X')
    c.ring('Retaining cap',(82,y,z),66,5.5,5,AL,'X')
    c.screws('m5-16',1,'Secure the removable cap with the center screw.')
    made(c,'spool-axle','Flanged spool axle','Ø70 × 82 mm acetal',
         'Turn to Ø50 mm for a 51 mm bore. Tap the end M5. Fit four M5 screws in the two mast slots.',shaft)
    made(c,'spool-cap','Reel retaining cap','Ø66 × 5 mm acetal',
         'Drill Ø5.5 mm centrally. Leave axial clearance for the reel to turn.','Retaining cap')
    guide='Filament guide'
    c.box(guide,(-19,y-97,z-122),(18,77,6),BLUE)
    c.join_box(guide,(-19,y-26,z-122),(18,6,44))
    c.join_box(guide,(-6,y-97,z-122),(61,24,6))
    for level in (-110,-87):
        c.hole(guide,(-10,y-27,z+level),5.5,8,'Y')
    c.hole(guide,(44,y-85,z-123),5,8)
    c.cut_cone(guide,(44,y-85,z-119),5,12,3.5)
    made(c,'fairlead','Spool fairlead','74 × 77 × 44 mm acetal blank',
         'Round and polish both guide edges. Bolt the upright tab to the front slot of the mast with two M5 screws.',guide)
    # Nominal payout at a fixed fill radius. The angular relationship is for
    # visualizing the feed, not a mechanical restraint on the free-turning reel.
    origin = (44,y,z-.5)
    c.joint('payout','Reel payout','X',origin,[f*180/(85*pi) for f in c.joints['fil']['values']])
    c.couplings['payout']='hob1'
    reel='Filament reel'
    c.cyl(reel,(10,y,z-.5),90,68,BLACK,'X','payout')
    for a in (10,75):
        c.join_cyl(reel,(a,y,z-.5),200,3,'X')
    c.hole(reel,(9,y,z-.5),51,70,'X')
    for i in range(6):
        phi=i*tau/6
        c.hole(reel,(9,y+69*cos(phi),z-.5+69*sin(phi)),24,70,'X')
    c.ring('Wound filament',(13,y,z-.5),170,90.05,62,ORANGE,'X','payout')
    c.specs.update({'Reel':'Ø200 × 68 mm · Ø51 mm bore','Payout model':'85 mm winding radius'})
    c.seat['Spool service']='Allow 110 mm clear beyond the cap for reel changes'


def thrust(c,tag,x,y,key):
    """F5-12M between the motor bracket and the driver half of the coupling."""
    socket = tag+' bearing seat'
    c.cyl(socket,(x,y,57),26,8,BLUE)
    c.join_cyl(socket,(x,y,55),22.1,3)
    c.hole(socket,(x,y,54),5.6,12)
    c.hole(socket,(x,y,64),12.1,2)
    c.ring(tag+' housing washer',(x,y,64),12,5.4,1,STEEL)
    c.ring(tag+' shaft washer',(x,y,67),11.95,5.02,1,STEEL,group=key)
    # Ideal rolling between parallel thrust washers. Individual ball spin is suppressed.
    cage = 'cage_'+tag.lower()
    c.joint(cage,tag+' ball orbit',c.joints[key]['axis'],(x,y,66),[a/2 for a in c.joints[key]['values']])
    c.couplings[cage]='motor_z'
    for i in range(8):
        angle=tau*i/8
        c.sphere(f'{tag} thrust ball {i+1}',(x+4.25*cos(angle),y+4.25*sin(angle),66),2,GOLD,cage)
    if 'open3d-z-seat' not in c.stock_items:
        made(c,'z-seat','Thrust bearing cup','Ø26 × 10 mm aluminum',
             'Turn the 22.1 mm pilot 2 mm long. Recess the stationary race into the opposite end, Ø12.1 × 1 mm. Check fits against both washers.',socket,2)


def lift(c, size, sign):
    """Twin right-hand T8 spindles. Gravity keeps each flange nut seated."""
    large = size == 'large'
    x, y = (sign*220, 0) if large else (sign*170, 53)
    rail_length, screw_length = (420,400) if large else (300,300)
    z = 475 if large else 130
    tag = 'Port' if sign<0 else 'Starboard'
    s = Rail(c, tag, (x,y,75+rail_length/2), 'ZXY')
    guide(c,s,rail_length,z+(-5 if large else 10)-s.origin[2],'z',0,43)
    key = s.motor('z','screw input',(85-s.origin[2],0,0),8,reverse=True)
    post = tag+' post'
    c.box(post,(x-20,y+43,0),(40,20,500 if large else 400),DARK)
    foot = tag+' angle'
    c.box(foot,(x-24,y-24,52),(48,67,5),BLUE)
    c.join_box(foot,(x-24,y+38,0),(48,5,53))
    c.hole(foot,(x,y,51),22.3,7)
    motor = tag+' stepper'
    c.box(motor,(x-21.15,y-21.15,12),(42.3,42.3,40),BLACK)
    c.join_cyl(motor,(x,y,51),22,3)
    c.hole(motor,(x,y,51),5.4,4)
    for a,b in product((-15.5,15.5), repeat=2):
        c.hole(motor,(x+a,y+b,47.5),3,6)
        c.hole(foot,(x+a,y+b,51),3.4,7)
    for a in (-10,10):
        c.hole(foot,(x+a,y+37,20),5.4,7,'Y')
    c.cyl(tag+' shaft',(x,y,52),5,24,AL,group=key)
    c.cut(tag+' shaft',(x-3,y-3,61),(6,1,16))
    thrust(c,tag,x,y,key)
    hub = tag+' coupling'
    c.ring(hub,(x,y,68),20,5.1,25,AL,group=key)
    c.hole(hub,(x,y,80),8.1,14)
    for level in (72,89):
        c.hole(hub,(x,y-11,level),5,11,'Y')
    for i in range(4):
        c.cut(hub,(x-11 if i%2 else x-4,y-11,77+i*2),(15,22,.7))
    screw = tag+' leadscrew'
    c.cyl(screw,(x,y,85),8,screw_length,STEEL,group=key)
    c.cut(screw,(x-.8,y-4.1,84),(1.6,.5,screw_length+2))
    c.box(tag+' index',(x-.8,y-3.8,85),(1.6,.2,screw_length),GOLD,key)
    ledge = tag+' lift bracket'
    half = 22 if large else 20
    c.box(ledge,(x-half,y-24,z),(2*half,54,6),BLUE,'z')
    if large:
        c.join_box(ledge,(x-32,y+24,z-27),(64,6,45))
        c.join_box(ledge,(180 if sign>0 else -199,y-24,z-6),(19,48,12))
        c.join_box(ledge,(168 if sign>0 else -182,y-24,z-6),(14,48,6))
        for b in (-14,14):
            c.hole(ledge,(sign*174,y+b,z-7),4.5,8)
    else:
        c.join_box(ledge,(104 if sign>0 else -190,y+24,z-10),(86,6,40))
        for u in (109,139):
            c.hole(ledge,(sign*u,y+23,z+10),5.4,8,'Y')
    for a,b in product((-10,10),repeat=2):
        c.hole(ledge,(x+a,y+23,z+(-5 if large else 10)+b),3.4,8,'Y')
    c.hole(ledge,(x,y,z-1),10.6,8)
    nut = tag+' nut'
    c.cyl(nut,(x,y,z-5.5),10.2,15,GOLD,group='z')
    c.join_cyl(nut,(x,y,z+6),22,3.5)
    c.hole(nut,(x,y,z-7),8.1,18)
    for a,b in ((8,0),(-8,0),(0,8),(0,-8)):
        c.hole(ledge,(x+a,y+b,z-1),3.4,8)
        c.hole(nut,(x+a,y+b,z+5),3.5,6)
    if sign<0:
        made(c,'z-foot','Z motor angle','48 × 67 × 57 mm angle · 5 mm wall',
             'Fit the pilot and M3 motor pattern. Mount to the upright with the motor face 52 mm above the base.',foot,2)
        c.stock('open3d-z-coupling','Flexible motor coupling · 5 to 8 mm','Maker Store HARD-COUP-5X8',
                'Fit with 8 mm shaft engagement at each end. Includes two M5 set screws. Slots illustrate the flexure zone.',
                2,specs={'Outside':'Ø20 × 25 mm'},seat={'Motor':'5 mm','Screw':'8 mm'},bodies=[hub])
        made(c,'lift-'+size,'Z lift cleat · '+size,
             '84 × 54 × 45 mm billet' if large else '86 × 54 × 40 mm billet',
             'Make one mirrored pair. Machine the nut bore and 16 mm bolt circle relative to the rail mounting face. '
             +('Mate the inward tongue to the bed frame.' if large else 'Use the rear lip to carry the X profile.'),ledge,2)
        if large:
            c.stock('open3d-t8-400','Tr8×8 lead screw and nut · 400 mm','RM Components RM9244-02',
                    'Use the full 400 mm screw with its supplied brass nut. Confirm the flange layout before machining the cleats.',2,
                    specs={'Lead':'8 mm/turn','Pitch':'2 mm','Starts':'4'},seat={'Coupler':'8 mm'},bodies=[screw,tag+' index',nut])


def bed(c, size):
    large = size == 'large'
    group = 'z' if large else 'y'
    radius, y, spread = (180,0,160) if large else (85,80,70)
    z = c.bed - (30 if large else 18)
    height = c.bed-z-14
    plate = 'Bed support'
    c.box(plate,(-radius,y-radius,z),(2*radius,2*radius,6),AL,group)
    if large:
        # Clearance for the end tongues and lightening cutout inside all four pads.
        c.cut(plate,(-135,-135,z-1),(270,270,8))
        for a,b in product((-174,174),(-14,14)):
            c.hole(plate,(a,y+b,z-1),4,8)
    else:
        for dx,dy in product((-10,10),repeat=2):
            c.hole(plate,(dx,y+dy,z-1),6.5,8)
        for dx,dy in product((-14,14),(-24,24)):
            c.hole(plate,(dx-10,y+dy,z-1),3.5,8)
            c.hole(plate,(dx-10,y+dy,z+2.8),6,4)
            c.hole('Y saddle',(dx-10,y+dy,z-7),3,8)
    made(c,'support-'+size,'Build plate support · '+size,f'{radius*2} × {radius*2} × 6 mm aluminum',
         'Cut out the center, retain the four leveling seats and tap four M4 holes for the lift cleats.'
         if large else 'Transfer the four saddle holes and drill the leveling pattern before fitting the bed.',plate)
    c.box('Heated bed',(-radius,y-radius,c.bed-8),(radius*2,radius*2,7),STEEL,group)
    c.box('Print sheet',(-radius,y-radius,c.bed-1),(radius*2,radius*2,1),BLACK,group)
    pad = 300 if large else 100
    c.box('Silicone mat',(-pad/2,y-pad/2,c.bed-10),(pad,pad,2),ORANGE,group)
    c.stock('open3d-heater-'+size, f'Silicone heater · {pad} mm',f'HTA3D CC-Silicona{pad}x{pad}-24V',
            'Center the heater on the underside of the plate. The 2 mm pad represents the installation space. Verify the sensor and cable exit separately.',
            specs={'Pad':f'{pad} × {pad} mm','Rating':'24 V, 300 W' if large else '24 V, 60 W','Sensor':'100K B3950 NTC'},
            seat={'Mount':'Adhesive'},bodies=['Silicone mat'])
    stack = ['Heated bed','Print sheet']
    for i,(a,b) in enumerate(product((-spread,spread), repeat=2),1):
        sleeve = 'Leveling post '+str(i)
        c.ring(sleeve,(a,y+b,z+6),12,4.4,height,ORANGE,group=group)
        c.hole(plate,(a,y+b,z-1),4.5,8)
        c.hole('Heated bed',(a,y+b,c.bed-9),4,6)
        stack.append(sleeve)
    c.machined.add('open3d-bed-'+size)
    c.stock('open3d-bed-'+size, f'Build plate · {2*radius} mm',
            f'{2*radius} × {2*radius} × 7 mm cast plate',
            f'Finish both faces flat. Tap four M4 × 5 mm blind holes. Fit a 1 mm PEI surface and four Ø12 × {height} mm silicone mounts. Heater ordered separately.',
            specs={'Stack':'7 mm heated base + 1 mm sheet'},seat={'Pattern':f'{2*spread} mm square','Mount height':f'{height} mm'}, bodies=stack)


def base(c, size):
    large = size=='large'
    reach = 220 if large else 170
    span, front = (600,-250) if large else (400,-200)
    for sign, label in ((-1,'Port'),(1,'Starboard')):
        x = reach*sign
        c.box(label+' sill',(x-20,front,-20),(40,span,20),DARK)
        if large:
            for y,name in ((-116,'front'),(204,'rear')):
                c.box(label+' '+name+' leg',(x-20,y,0),(40,20,500),DARK)
    for y,name in ((front,'Front tie'),(front+span-40,'Rear tie')):
        c.box(name,(20-reach,y,-20),(2*reach-40,40,20),DARK)
    if large:
        c.box('Rear cross tie',(-200,204,460),(400,20,40),DARK)
        c.use('profile-2040','s600','Side sills.',2)
        c.use('profile-2040','s500','Six uprights, two Y supports and one X bridge.',9)
        c.use('profile-2040','s400','Front and rear base ties and a rear upper brace.',3)
    else:
        c.box('Crown',(-190,86,400),(380,40,20),DARK)
        for y,name in ((-85,'Front bolster'),(133,'Rear bolster')):
            c.box(name,(-190,y,0),(380,20,40),DARK)
        c.use('profile-2040','s400','Retain four lengths for the sills and uprights. Trim three to 380 mm for the crown and Y bolsters.',7)
        c.use('profile-2040','s300','Two base ties and two belt beams.',4)
    front_edge = -180 if large else -158
    c.box('Motion controller',(-reach-21.6,front_edge,-15),(1.6,140,134),TEAL)
    c.box('Controller clearance',(-reach-51.6,front_edge,-15),(30,140,134),BLACK)
    c.stock('open3d-controls','Duet 3 controller · six axes','Duet 3 Mainboard 6HC',
            'Use five channels on the mini or all six on the large printer. The model shows board and component clearance. Allow for insulated mounts, homing sensors, heater interfaces, cables and a separately sized supply.',
            specs={'PCB':'140 × 134 mm','Drivers':'6'},seat={'Location':'Outside left sill'},bodies=['Motion controller','Controller clearance'])


def hardware(c,large):
    belts = 3 if large else 2
    corners = 30 if large else 24
    c.use('profile-gusset','s20-18-3-2-13-5p5','Fit pairs at load-bearing corners and single brackets at cross ties. Reserve four for the reel mast.',corners)
    c.use('hammer-nut','s5-6-10p4-0p9-6p5-3p1-1p4',
          f'M5 for slot 6. Order {8 if large else 7} packs of ten for the gussets, motor brackets, bridge mounts, reel axle and guide.',
          2*corners+2*belts+14)
    c.use('socket-head-cap','m5-10','M5 gusset fasteners.',2*corners)
    c.use('socket-head-cap','m5-12','Motor brackets and cross beams. Four more screws mount the reel axle and two attach the guide.',2*belts+14)
    c.use('socket-head-cap','m5-35','One axle through the shimmed bearing idler and 20 mm beam.',belts)
    c.use('thin-hex-nut','m5','Retain each idler axle below the beam.',belts)
    rail_bolts = 3*20+2*17 if large else 4*12
    c.screws('m3-8',rail_bolts+4*(belts+2)+4+(0 if large else 4), f'{rail_bolts} rail screws, {4*(belts+2)} motor screws and four head screws.'
          +('' if large else ' Include four more in the counterbored bed carrier.'))
    c.use('socket-head-cap','m3-10','Four per long carriage. Limit thread engagement to 3 mm with two 0.5 mm washers per screw.',4*(belts+2))
    c.use('small-washer','m3','Two per carriage screw. The 6 mm outside diameter fits through the access holes in the mini carrier.',8*(belts+2))
    c.use('socket-head-cap','m3-16','Fit the T8 flange screws from below through each 6 mm lift cleat.',8)
    c.use('nylon-lock-nut','m3','Retain the flange screws above the brass nuts. Check clearance to both lead screws.',8)
    if large:
        c.use('socket-head-cap','m4-10','Fasten the two lift tongues to tapped bed carrier holes.',4)
        c.use('socket-head-cap','m4-25','Secure the plate through the 6 mm frame and 16 mm mounts.',4)
    else:
        c.screws('m4-16',4,'Secure the plate through the 6 mm frame and 4 mm mounts with two 1 mm washers under each head.')
        c.use('large-washer','m4','Stack two under each M4 plate screw to leave 4 mm engagement in the blind hole.',8)
        c.orders['large-washer']='ISO 7093-1 M4 · 4.3 × 12 × 1 mm'
        c.use('miniature-linear-guide','mgn12h-300','One HIWIN rail and long carriage at X, Y and both Z columns. Request 12 holes per rail, pitch 25 mm, 12.5 mm to each end.',4)
        c.use('t8-lead-screw','s8-2-4-300','Each 300 mm Tr8×8 screw includes a brass nut. Check its flange pattern before drilling.',2)
    c.use('nema17-stepper','s42p3-40-31-22-2-4p5-5-24-15-0p5-0','One for each belt and each Z column. Extruder motor comes with the head.',belts+2)
    c.use('thrust-ball-bearing','d5','One EZO F5-12M per Z motor. The shaft washer rotates against the coupler and the housing washer rests in the cup.',2)
    c.orders.update({
        'nema17-stepper':'STEPPERONLINE 17HS15-1504S-X1',
        'thrust-ball-bearing':'EZO F5-12M · 5 × 12 × 4 mm',
        'hemera-xs-kit':'E3D REVO-HEMERA-XS-175-24V-AS',
        'polymer-feedstock':'Prusament PLA Prusa Galaxy Black NFC · 1.75 mm · 1 kg',
        'small-washer':'ISO 7092 M3 · 3.2 × 6 × 0.5 mm',
        'thin-hex-nut':'ISO 4035 M5',
        'nylon-lock-nut':'ISO 7040 M3',
        'hammer-nut':'Open Electronics 2846-DADOTM5 · M5 slot 6',
        'profile-gusset':'MISUMI HBLFSN5 · 6 mm slot',
    })
    if not large:
        c.orders.update({'miniature-linear-guide':'HIWIN MGN12H1R300Z0CM',
                         't8-lead-screw':'RM Components RM9244-03 · Tr8×8 (P2) × 300 mm'})
    for item,(_,sku,_,_,_) in c.stock_items.items():
        if item not in c.machined:
            c.orders[item]=sku
    for row in c.purchases:
        item, variant = row['item'],row['variant']
        if item=='profile-2040':
            c.orders[item,variant]='MISUMI HFS5-2040-'+variant[1:]
        if item=='socket-head-cap':
            c.orders[item,variant]='ISO 4762 '+variant.upper().replace('-',' × ')


def printer(size):
    large = size=='large'
    width, height = (350,360) if large else (160,180)
    half = width/2
    area = f'{width} × {width} × {height} mm'
    c = Cell('printer-open-'+size,
             'Open gantry FFF printer · 350' if large else 'Compact moving-bed FFF printer · 160',
             ('A synchronized pair of Y carriages transports the X beam above a descending bed.'
              if large else 'The bed moves in Y while twin screws lift the X beam and direct extruder.'),
             ('Print wide fixtures on a bed that stays still in XY. The open sides give access to the lift and belt drives.'
              if large else 'Print small brackets and prototype fittings. Leave space ahead of and behind the frame for bed cables.'),
             'Turn each pulley input for 40 mm per revolution. The two right-hand screws move Z by 8 mm per turn. '
             'The controller pairs the two Z motors'+(' and the Y motors' if large else '')+'. '
             'Hide the drive housing to see filament moving between the two hobs. The first four moves trace a rectangle. '
             'The last two demonstrate full Z travel and reset. Feed is illustrative. The fixed belt paths, extrusions, '
             'pulley teeth, couplings, threads and heater are simplified. The balls show ideal half-speed orbital motion. '
             'Confirm rail clearances, fastener lengths, wiring and bed load before fabrication.',
             ['3D printer','FDM','FFF','i3' if not large else 'Cartesian gantry','3D принтер','відкритий принтер','друк','GT2','T8'])
    c.bed = 505 if large else 97
    c.couplings = {}
    c.machined = set()
    c.phases = ['Front edge','Right edge','Rear edge','Left edge','Full Z travel','Return home']
    c.machine = dict(area=area,drive='GT2 · T8',application='Open FDM')
    c.specs = {'Build volume':area,'XY pitch':'2 mm × 20 teeth','Z lead':'8 mm','Nozzle':'0.4 mm','Filament':'1.75 mm'}
    c.seat = {'Frame':'2040 · slot 6','Guide blocks':'HIWIN MGN12H · M3 on 20 mm square',
              'Rails':'3 × 500 mm XY, 2 × 420 mm Z' if large else '4 × 300 mm',
              'Z thrust bearings':'2 × EZO F5-12M','Belt stock':'3 × 1000 mm' if large else '2 × 600 mm',
              'Lift nuts':'4 × M3 on Ø16 mm','Home gap':f'{TIP_GAP} mm'}
    c.steps = [
        ('Square the 600 mm sills with the 400 mm ties. Fit the six 500 mm posts and rear brace.'
         if large else 'Cut the crown and two bolsters to 380 mm. Square the base and mount the two rear columns.'),
        'Center the Z rails on the uprights. Drill and tap the center webs for M3 rail screws. Align the motor pilots, fit the bearing cups, stationary washers, ball sets and rotating washers.',
        'Seat the coupling against each thrust stack with 8 mm engagement at each end. Verify the supplied T8 nut pattern before drilling the cleats, then level the lift brackets.',
        'Drill the motor ends of the belt beams for pulley clearance and driver access. Fit the rails, motor plates and idlers before mounting the beams.',
        ('Bolt the bed support to both lift tongues. Mount the Y beams parallel, then fix the X profile across the rear risers.'
         if large else 'Mount the Y beam across the two bolsters and the X profile to the lift brackets. Attach the bed support to the Y carriage.'),
        'Clamp the front X strand and the left strand of each Y belt to their carriages. Tension the belts and verify both ends of travel.',
        'Fit the head and bed. Bolt the duct to the overhead bridge, attach the part fan and probe and check the outlet lip clears the heater. Leave the heat-break fan independent.',
        ('Brace the spool mast on the rear base tie and center the axle 850 mm above it. '
         if large else 'Brace the mast on the crown and center the axle 150 mm above it. ')
        +'Feed from the front of the reel through the polished eye. Leave a free loop into the head. Check the cable and filament sweep at all travel limits.',
        'Tram the bed before probing. The pin is 60 mm ahead of the nozzle. Start with the nozzle centered and raised, confirm deployment, calibrate Z and exclude the rear 60 mm from the automatic mesh.',
        'Check heater sensors, airflow and extrusion before printing. Spool motion assumes constant fill and a taut strand. A free reel can slip or stay still during retraction.'
    ]
    c.joint('z','Descending bed' if large else 'Rising bridge','Z',(0,0,0),[0,0,0,0,0,-height if large else height,0],'slider')
    travel = width if large else -width
    c.joint('y','Y gantry' if large else 'Y bed','Y',(0,0,0),[0,0,travel,travel,0,0,0],'slider')
    c.joint('x','X print carriage','X',(0,0,0),[0,width,width,0,0,0,0],'slider','y' if large else 'z')
    base(c,size)
    for side in (-1,1):
        lift(c,size,side)
    if large:
        gantry(c,'Y port',(-220,57,500),'y',size,-half,-1)
        gantry(c,'Y starboard',(220,57,500),'y',size,-half,1)
    else:
        gantry(c,'Y',(-10,0,40),'y',size,half)
    y = -half if large else 0
    gantry(c,'X',(0,y+57,590 if large else 130),'x',size,-half)
    tool(c,-half,y)
    supply(c,large)
    bed(c,size)
    hardware(c,large)
    return c


def designs():
    return [printer(size) for size in ('mini','large')]
