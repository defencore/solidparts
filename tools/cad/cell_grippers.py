"""Machine-tending, assembly and transfer grippers.

Use the supplier's master-jaw stroke, bolt pattern and rear datum. The
carrier contours, ports and interiors are clearance models. The orange
tooling on the radial units is machined from rectangular bar.
"""
import math
from cell import Cell

HOUSING, DECK, STEEL = '#657e99', '#324357', '#b8c6d3'
TOOL, STOP, LABEL = '#cd8231', '#263445', '#287bba'
DRIVE, PIN = '#179a91', '#d35a38'
NOTE = (' Supply an adapter to the robot wrist, mounting screws, air lines and valve control. '
        'Confirm the interface and tooling limits on the ordered revision. Ports, internal drives and guide profiles are simplified.')
SIDES = [(-1,'Left'), (1,'Right')]


def direction(deg):
    t = math.radians(deg)
    return [round(math.cos(t),12),round(math.sin(t),12),0]


def ports(c, body, y, z, spacing, size=5):
    for dz in (0,spacing):
        c.hole(body,(0,-y-1,z+dz),size,7,'Y')
        c.hole(body,(0,-y-1,z+dz),size+2,2,'Y')


def piston_cam(c, body, lid, deck, stroke, bore, seq):
    """A representative double-acting piston. Each flat cam has a captured
    transverse pin. The line of centres runs at 45 degrees in the XZ plane,
    so axial advance gives the same radial travel, in either direction.
    """
    c.covers=[body,lid]
    c.couplings={}
    pin_z=deck-stroke-6
    foot=pin_z-stroke-3.6
    bottom=foot-5
    c.joint('piston','Pneumatic piston','Z',(0,0,bottom),seq,kind='slider')
    c.hole(body,(0,0,bottom-.8),50.3,deck-bottom+2)
    if bore:
        c.ring('Cable liner',(0,0,bottom-.8),15,bore,deck-bottom+.8,DECK)
        c.ring('Piston crown',(0,0,bottom),50,15.2,5,DRIVE,group='piston')
    else:
        c.cyl('Piston crown',(0,0,bottom),50,5,DRIVE,group='piston')
    cam_notes(c,body,stroke)
    return pin_z,foot


def cam_notes(c,body,stroke):
    c.specs['Cam model']=f'{stroke:g} mm piston travel · 45° captive slots · 1∶1'
    c.principle+=(' Hide '+body+' to inspect the example drive. The teal piston carries inclined slots. '
                  'Each slot captures a red cross pin on a guided slide. The drive illustrates one possible '
                  'internal arrangement. Confirm the production design with the supplier.')


def cam_slide(c, i, angle, group, x, advance, pin_z, foot, deck, tongue, lid, thickness=6, recess=1.85):
    """Slotted wedge, cross pin and its connection to the radial carrier."""
    stroke=abs(advance)
    lo=min(x,x+advance)
    c.couplings[group]='piston'
    name=f'Inclined cam {i}'
    c.box(name,(lo-3.45,2,foot),(stroke+6.9,2.5,stroke+7.2),DRIVE,'piston')
    tilt=math.degrees(math.atan2(-stroke,advance))
    c.rotate(name,tilt,'Y',(x,0,pin_z))
    c.cut(name,(x-1.9,1,pin_z-1.57),(stroke*math.sqrt(2)+3.8,4,3.14))
    c.rotate(name,-tilt,'Y',(x,0,pin_z))
    c.rotate(name,angle)
    c.rotate(lid,-angle)
    c.cut(lid,(lo-1.95,-1.95,deck-1),(stroke+3.9,3.9,thickness+2))
    c.rotate(lid,angle)
    pin=f'Follower pin {i}'
    c.cyl(pin,(x,-1.8,pin_z),3,6.5,PIN,axis='Y',group=group)
    c.rotate(pin,angle)
    stem=f'Cam follower {i}'
    ztop=deck+thickness-recess
    c.box(stem,(x-1.8,-1.8,pin_z-2.5),(3.6,3.6,ztop+2.5-pin_z),STEEL,group)
    c.hole(stem,(x,-2,pin_z),3.02,4,'Y')
    if tongue>x+1.8:
        c.join_box(stem,(x,-1.8,ztop-.1),(tongue-x,3.6,1.6))
        c.rotate(lid,-angle)
        c.cut(lid,(lo,-1.95,ztop-.15),(tongue-x+stroke+.1,3.9,3))
        c.rotate(lid,angle)
    c.rotate(stem,angle)


def radial(model, slug, title, application, count, diameter, height, closed, throw,
           pitch, bolt, bore=0, expand=False):
    """Opposing master-jaw dimensions on the MHS4 are diametral.
    The 3-finger drawings use radii from the centerline.
    """
    kind = 'internal' if expand else 'external'
    edge = closed + (30 if expand else -6)
    span = f'{edge*2:g}–{(edge+throw)*2:g} mm'
    if count==4:
        mount = '4 × M6, 52 × 34 mm, 12 mm deep'
        description = 'Four radial jaws close on the faces of a square part, locating both centerlines with a single air valve.'
        setup = 'Align the four flats with the workpiece before closing. A rectangular section needs two pairs of different offsets.'
    elif expand:
        mount = f'3 × M{bolt}, Ø{pitch} mm pitch circle'
        description = 'Three outward-facing stepped shoes expand together to hold a sleeve by its bore and leave its entire outside accessible.'
        setup = 'Lower the closed shoes through the bore, expand against the wall, then release by retracting before lift-off.'
    elif bore:
        mount = f'3 × M{bolt}, Ø{pitch} mm pitch circle'
        description = 'A hollow pneumatic chuck centers the connector while its lead passes through the gripper and wrist adapter.'
        setup = 'Leave an axial passage in the wrist bracket. Feed the lead through the center and close the three shoes on the housing.'
    else:
        mount = f'3 × M{bolt}, Ø{pitch} mm pitch circle'
        description = 'A wedge-driven three-finger gripper centers round parts on the tool axis. Removable soft jaws protect the finished surface.'
        setup = 'Approach axially with the shoes open, close on the outside diameter and confirm grip before leaving the nest.'
    c=Cell(slug,title,description,application,setup+' Use the center of travel for contact. The preview shows unloaded limits. '
           'Finish all shoes together, then fasten each shoe with two M5 screws.'+NOTE,
           [model,'SMC','centric gripper',kind,'трикулачковий' if count==3 else 'чотирикулачковий','розтиск' if expand else 'центрування'])
    c.specs.update({'Master jaws':str(count),'Stroke per jaw':f'{throw} mm','Tool opening':span,
                    'Grip':kind.capitalize(),'Jaw face height':f'{height} mm'})
    c.seat.update({'Mounting threads':mount,'Shoe holes':'2 × M5 on 14 mm centers per jaw',
                   'Rear face':'Z = 0','Tooling':'30 × 10 × 28 mm finished shoes, 10 mm soles'})
    if bore:
        c.seat['Axial passage']=f'Ø{bore} mm'
    c.phases=['Expand','Hold','Contract'] if expand else ['Close','Hold','Open']
    deck=height-15
    R=diameter/2
    c.cyl('Air chuck',(0,0,0),diameter,deck,HOUSING)
    c.cyl('Guide cover',(0,0,deck),diameter-1,6,DECK)
    if bore:
        c.hole('Air chuck',(0,0,-1),bore,deck+2)
        c.hole('Guide cover',(0,0,deck-1),bore,8)
    else:
        c.hole('Air chuck',(0,0,-1),52,3)
    if count==4:
        mounts=[(x,y) for x in (-26,26) for y in (-17,17)]
    else:
        mounts=[(x*pitch/2,y*pitch/2) for x,y,_ in [direction(a) for a in (40,160,280)]]
    for x,y in mounts:
        c.hole('Air chuck',(x,y,-1),bolt,13)
    for k in range(count):
        x,y,_=direction(360*k/count+45)
        c.hole('Guide cover',(x*(R-6),y*(R-6),deck+3),5.5,4)
    ports(c,'Air chuck',R,10,12)
    # Offset the long-stroke followers inboard to keep all pins within the
    # piston radius. The hollow version leaves the Ø12 lead-through open.
    offset=7-closed if expand else 15-closed if bore else 2
    pin_z,foot=piston_cam(c,'Air chuck','Guide cover',deck,throw,bore,[0,throw,throw,0])
    if expand:
        # The long-stroke version extends beyond the round body.
        for k in range(3):
            name=f'Guide {k+1}'
            c.rotate('Air chuck',-k*120)
            c.cut('Air chuck',(R-4,-7.1,deck-9.1),(9,14.2,10))
            c.rotate('Air chuck',k*120)
            c.rotate('Guide cover',-k*120)
            c.cut('Guide cover',(R-4,-7.1,deck-1),(9,14.2,8))
            c.rotate('Guide cover',k*120)
            c.box(name,(R-4,-7,deck-9),(56-R,14,15),DECK)
            c.cut(name,(R-5,-4.1,deck+4),(58-R,8.2,3))
            c.rotate(name,k*120)
    for i in range(count):
        number=i+1
        angle=360*i/count
        start=closed+(0 if expand else throw)
        advance=throw if expand else -throw
        group=f'jaw{number}'
        c.joint(group,f'Radial jaw {number}',direction(angle),(0,0,height),[0,advance,advance,0],kind='slider')
        cam_slide(c,number,angle,group,start+offset,advance,pin_z,foot,deck,start+1,'Guide cover')
        carrier=f'Master jaw {number}'
        shoe=f'Shoe {number}'
        x0=start+(0 if expand else -6)
        c.rotate('Guide cover',-angle)
        c.cut('Guide cover',(closed,-4.1,deck+4),(25+throw,8.2,3))
        c.rotate('Guide cover',angle)
        c.box(carrier,(start,-5,deck+6),(24,10,9),STEEL,group)
        c.join_box(carrier,(start+1,-4,deck+4.15),(22,8,3))
        c.box(shoe,(x0,-5,height),(30,10,10),TOOL,group)
        c.join_box(shoe,(x0+(26 if expand else 0),-5,height+9),(4,10,19))
        for j,x in enumerate((start+5,start+19),1):
            c.hole(carrier,(x,0,height-8),5.05,9)
            c.hole(shoe,(x,0,height-1),5.5,12)
            c.hole(shoe,(x,0,height+5),9,6)
            screw=f'Shoe screw {number} {j}'
            c.cyl(screw,(x,0,height-7),5,12,STOP,group=group)
            c.join_cyl(screw,(x,0,height+5),8.5,5)
            c.hole(screw,(x,0,height+7.5),4,3.5)
            c.rotate(screw,angle)
        c.rotate(carrier,angle)
        c.rotate(shoe,angle)
    c.stock('chuck-'+model.lower(),'Radial air chuck '+model,'SMC '+model,
            'Double acting, master jaws included. Match the rear mounting pattern and pneumatic option.',
            specs={'Body diameter':f'{diameter} mm','Stroke per jaw':f'{throw} mm','Jaws':str(count)},
            seat={'Mount':mount,'Finger interface':'2 × M5, 14 mm centers'},
            bodies=[b for b in c.parts if not b.startswith('Shoe')])
    # The sold blank and the finished stock drawing deliberately have different names.
    machining=('Cut a 10 mm sole, leave a 4 × 18 mm toe at one end. Drill two Ø5.5 holes on the centerline '
               'at 11 and 25 mm from the toe end. Counterbore Ø9 × 5 mm from the tool side. The model shows the finished part.')
    c.stock('chuck-step-shoe','Stepped soft finger blank','6061-T6 flat bar, 30 × 10 × 28 mm',machining,
            qty=count,specs={'Toe offset':'6 mm beyond the master jaw','Finished width':'10 mm'},
            seat={'Hardware':'2 × M5 × 12','Machining':machining},bodies=['Shoe 1'])
    c.use('socket-head-cap','m5-12','Seat each head flush. The nominal thread engagement is 7 mm.',qty=count*2)
    return c


def centric_tools():
    yield radial('MHS3-50D','bearing-chuck','Three-jaw bearing loader',
                 'Center a Ø16 mm bearing outer race before placing it in a press nest.',3,70,55,11,6,62,6)
    yield radial('MHS4-50D','square-chuck','Four-jaw square locator',
                 'Orient an 18 mm square terminal block in a wiring fixture.',4,70,55,13,6,None,6)
    yield radial('MHSH3-50D','cable-chuck','Through-bore connector gripper',
                 'Locate a Ø30 mm connector carrying an 8 mm cable during overmolding.',3,80,74,18,6,63,6,bore=12)
    yield radial('MHSL3-50D','bore-expander','Expanding sleeve mandrel',
                 'Lift a lightweight sleeve with a 118 mm bore while leaving the outside free for inspection.',3,70,77.5,22,14,62,6,expand=True)


def pinion_outline(x,z,module):
    """16 teeth, 20° pressure angle, sampled involute at both flanks."""
    pressure=math.radians(20)
    base=8*math.cos(pressure)
    points=[]
    for j in range(16):
        center=j*math.tau/16
        for side in (-1,1):
            radii=[6.8,base,7.75,8,8.3,8.6,8.9]
            for r in radii if side<0 else reversed(radii):
                t=math.acos(min(base/r,1))
                a=center+side*(math.pi/32+math.tan(pressure)-pressure-math.tan(t)+t-.006)
                points.append((x+r*module*math.cos(a),z+r*module*math.sin(a)))
    return points


def rack_teeth(m,edge,center,first,last):
    """Straight 20° rack flank pairs measured from a pinion's pitch point."""
    pressure=math.tan(math.radians(20))
    pitch=math.pi*m
    rack=[(edge-1.2*m,center+first*pitch)]
    for j in range(first,last):
        tooth=center+(j+.5)*pitch
        for h,sign in ((-1.2,-1),(.9,-1),(.9,1),(-1.2,1)):
            rack.append((edge+h*m,tooth+sign*m*(math.pi/4-.05-h*pressure)))
    return [*rack,(edge-1.2*m,center+last*pitch)]


def opposed_rack(c,depth,slot,radius,pivot,wheel,pin,angle):
    """Drive both jaws with a common rack in a separate plane beside the jaw roots."""
    m=wheel/9.2
    r=8*m
    pitch=math.pi*m
    travel=math.radians(angle)*r
    length=math.ceil(travel/pitch-1e-8)+1
    low=pivot-length*pitch
    bottom=low-travel-10
    back=slot/2+.2
    width=depth/2-back-.8
    edge=radius-r
    c.joint('rack','Double acting rack','Z',(0,0,bottom),[0,travel,travel,0,0],kind='slider')
    c.couplings={'left':'rack','right':'rack'}
    c.covers=['Actuator','Left bearing cheek','ID plate']
    c.specs['Drive example']=f'16 teeth · Ø{2*r:.3f} mm pitch · {travel:.3f} mm stroke'
    c.principle+=(' Hide the actuator and left bearing cheek to see the piston, double rack and opposed pinions. '
                  'This example uses a rack drive to reproduce the jaw movement. Internal geometry and force multiplication '
                  'of the purchased actuator can differ.')
    rack=rack_teeth(m,edge,pivot,-length,1)
    c.profile('Double rack',rack+[(-x,z) for x,z in reversed(rack)],back,width,DRIVE,'rack')
    c.rotate('Double rack',90,'X')
    cheek='Left bearing cheek'
    half=edge+m
    for shell in ('Actuator',cheek):
        c.cut(shell,(-half,-back-width-.12,low-2.2),(2*half,back+width+2.3,pivot+wheel+3-low))
    c.hole('Actuator',(0,0,bottom-.4),3.2,low-bottom+1)
    c.hole('Actuator',(0,0,bottom-.4),10.2,4+travel)
    c.cyl('Rack piston',(0,0,bottom),10,3,DRIVE,group='rack')
    c.cyl('Rack rod',(0,0,bottom+3),3,low-bottom-5,DRIVE,group='rack')
    c.box('Rack saddle',(-2,-back-width,low-2),(4,back+width+2,2),DRIVE,'rack')
    for s,side in SIDES:
        group=side.lower()
        x=radius*s
        c.hole(cheek,(x,-back-width-.12,pivot),2*wheel+.2,width+1,'Y')
        gear=side+' pinion'
        c.profile(gear,pinion_outline(x,pivot,m),back,width,PIN,group)
        c.hole(gear,(x,pivot,back-1),pin+.25,width+2)
        c.rotate(gear,90,'X')
        c.ring(side+' shoulder',(x,-back,pivot),1.2*wheel,pin+.25,back-slot/2+.15,STEEL,axis='Y',group=group)


def swing(model, slug, title, description, application, use, width, depth, radius, pivot, length, t,
          mount_pitch, mount_bolt, max_angle, bolt, hole_pitch, end, pad=0, rack=False):
    """Open the fingers into opposite sides of a slotted yoke. The sample
    stroke starts at parallel contact to avoid negative empty overtravel.
    """
    c=Cell(slug,title,description,application,use+' The demo starts at the parallel position. Set the physical close stop for the contact geometry.'+NOTE,
           [model,'SMC','angular gripper','swing jaws','пневмозахват','кутовий захват','кліщі'])
    mount=f'2 × M{mount_bolt}, {mount_pitch} mm centers'
    gap=2*radius-t-2*pad
    c.specs.update({'Opening per side':f'{max_angle}°','At parallel':f'{gap:g} mm between flats',
                    'Fingertip from hinge':f'{length:g} mm',
                    'Pivot spacing in layout':f'{2*radius:g} mm'})
    c.seat.update({'Rear mount':mount,'Attachment':'2 × M'+str(bolt)+f' on {hole_pitch} mm centers per finger',
                   'Finger sweep':'Clear both sides of the yoke before opening.'})
    c.phases=['Open','Approach','Close','Grip']
    width_jaw=t+2
    wheel=min(radius-.7,t*(.55 if model.startswith('MHT') else .92))
    sl=width_jaw+.3
    z=pivot-wheel-1
    c.box('Actuator',(-width/2,-depth/2,0),(width,depth,z),HOUSING)
    for s,_ in SIDES:
        c.hole('Actuator',(s*mount_pitch/2,0,-1),mount_bolt,2*mount_bolt+1)
        c.cut('Actuator',(s*width*.33-1.2,-depth/2-1,3),(2.4,3,z-6))
        c.cut('Actuator',(s*width*.33-1.2, depth/2-2,3),(2.4,3,z-6))
    ports(c,'Actuator',depth/2,7,z*.42,5)
    c.box('ID plate',(-width*.21,-depth/2-.25,z-8),(width*.42,.25,5),LABEL)
    pin=wheel*.86
    for s,side in SIDES:
        plate=side+' bearing cheek'
        c.box(plate,(-width/2, -depth/2 if s<0 else sl/2,z),
              (width,(depth-sl)/2,wheel*2+1),DECK)
        for x in (-radius,radius):
            c.hole(plate,(x,-depth/2-1,pivot),pin+(.2 if model.startswith('MHT') else .05),depth+2,'Y')
    opposed_rack(c,depth,sl,radius,pivot,wheel,pin,max_angle)
    for s,side in SIDES:
        x=s*radius
        c.cyl(side+' pivot',(x,-depth/2,pivot),pin,depth,STEEL,axis='Y')
        c.hole(side+' pivot',(x,-depth/2-1,pivot),pin*.55,2,'Y')
        group=side.lower()
        c.joint(group,side+' hinge','Y',(x,0,pivot),[0,s*max_angle,s*max_angle,0,0])
        body=side+' jaw'
        c.cyl(body,(x,-width_jaw/2,pivot),wheel*2,width_jaw,STOP,axis='Y',group=group)
        c.join_box(body,(x-t/2,-width_jaw/2,pivot),(t,width_jaw,length))
        c.hole(body,(x,-width_jaw/2-1,pivot),pin+.25,width_jaw+2,'Y')
        for k in (0,1):
            c.hole(body,(x-t/2-1,0,pivot+length-end-hole_pitch*k),bolt+.05,t+2,'X')
        if rack:
            c.hole(body,(x,-width_jaw/2-1,pivot+length-end-hole_pitch/2),3,width_jaw+2,'Y')
        if pad:
            # Pocket the cap screws from the contact side. These form a
            # removable flat pair, fitted with the yoke spread.
            inset=bolt+.5
            outer=x-s*t/2
            pad_origin=min(outer,outer-s*pad)
            name=side+' die'
            height=hole_pitch+2*end
            c.box(name,(pad_origin,-width_jaw/2,pivot+length-height),(pad,width_jaw,height),TOOL,group)
            for k in (0,1):
                zhole=pivot+length-end-hole_pitch*k
                c.hole(name,(pad_origin-1,0,zhole),bolt+.5,pad+2,'X')
                c.hole(name,(pad_origin-1 if s>0 else pad_origin+pad-inset,0,zhole),
                       7.5 if bolt==4 else 10.5,inset+1,'X')
                head=side+f' die screw {k+1}'
                neck=outer-s*(pad-inset)
                screw_length=8 if bolt==4 else 12
                c.cyl(head,(min(neck,neck+s*screw_length),0,zhole),bolt,screw_length,STEEL,axis='X',group=group)
                c.join_cyl(head,(min(neck,neck-s*bolt),0,zhole),7 if bolt==4 else 10,bolt,'X')
                c.hole(head,(neck-bolt-1 if s>0 else neck+bolt/2,0,zhole),bolt,bolt/2+1,'X')
    c.stock('grip-'+model.lower(),'Angular air gripper '+model,'SMC '+model,
            'Order the double-acting unit with matching finger option. Check the finger drawing before machining any pad.',
            specs={'Demonstrated angle per side':f'{max_angle}°','Body width':f'{width} mm'},
            seat={'Mount':mount,'Finger holes':c.seat['Attachment']},
            bodies=[b for b in c.parts if ' die' not in b])
    if pad:
        c.stock('die-'+model.lower(),'Replaceable clamp die '+model,f'Aluminum bar, {pad} × {width_jaw} × {height} mm',
                f'Drill two Ø{bolt+.5:g} mm clearance holes {hole_pitch} mm apart. Sink the heads {inset} mm from the contact face. Install with both arms open.',
                specs={'Thickness':f'{pad} mm','Width':f'{width_jaw} mm','Height':f'{height} mm'},
                seat={'Fastener':f'M{bolt} × {screw_length} mm','First center from end':f'{end} mm'},
                qty=2,bodies=['Left die'])
        c.use('socket-head-cap',f'm{bolt}-{screw_length}','Two screws per die. Keep both screw heads recessed.',qty=4)
    return c


def swing_tools():
    yield swing('MHC2-16D','angular-tab-grip','Angular tab picker',
                'A compact angle gripper swings two blades apart to admit a raised tab without a long transverse slide.',
                'Lift a molded carrier by its raised 12 mm web in a fixture with a narrow approach.',
                'Keep the pickup near the finger ends and set the closed stop near parallel. Add profiled contact strips for soft surfaces.',
                30,16,8.5,46,18.5,5,16,4,30,3,7,3.5)
    yield swing('MHY2-16D','fold-away-grip','Fold-away nest gripper',
                'The twin fingers rotate out to a straight line, clearing the approach to a nest before folding around the workpiece.',
                'Load a part with a 10 mm boss into a pocket and open the fingers sideways after seating.',
                'Allow 30 mm clearance to each side for the free ends. Test the approach with the fingers flat.',
                39,18,8,52,22,6,22,4,90,4,10,5)
    yield swing('MHW2-20D1','rack-grip','Rack-driven turnover jaws',
                'A pneumatic rack turns opposing pinions and folds the two tapped fingers through a wide approach arc.',
                'Capture a narrow edge on a molded tote in a loading cell. The 18 mm example edge meets the removable pads near parallel.',
                'Bolt the two dies to the inner faces. Leave the lateral swing area clear when passing the tote wall.',
                60,20,19,45,32,10,36,5,90,4,12,6,pad=8,rack=True)
    yield swing('MHT2-32DZ','toggle-grip','Transfer clamp with recessed dies',
                'The drive example synchronizes the clamp arms with a rack. It demonstrates the jaw envelope of a toggle gripper without modelling its over-center lock.',
                'Transfer a pallet fitted with a dedicated 24 mm pickup lug between two locating nests.',
                'Set the die thickness for the toggle engagement point specified by the manufacturer. Test engagement with the real lug before lifting.',
                80,32,30,90,32,12,40,6,28,6,14,7,pad=12)


def rail(c, group, width, depth, base, height, track):
    """A machined central track retains a tongue on each master jaw."""
    c.box('Finger guide',(-width/2,-depth/2,base),(width,depth,height),DECK,group)
    c.cut('Finger guide',(-width/2-1,-track/2-.1,base+height-2.1),(width+2,track+.2,3))
    for sign in (-1,1):
        for side in (-1,1):
            c.hole('Finger guide',(sign*(width/2-2.8),side*(track+depth)/4,base+height-1.8),2.6,3)


def flat_fingers(c, moving, outside, stroke, width, start, top, span, size, pitch):
    c.specs.update({'Stroke per finger':f'{stroke:g} mm',
                    'Nominal gap':f'{outside-2*(width+stroke):g}–{outside-2*width:g} mm'})
    c.seat.update({'Finger mounting':f'2 × M{size} on {pitch:g} mm centers per finger'})
    travel=stroke*.5 if moving else stroke
    thickness=6 if moving else 7
    deck=start-thickness
    pin_z=deck-travel-6
    foot=pin_z-travel-3.6
    body='Output spindle' if moving else 'Cylinder'
    c.covers=[body,'Gripper head','Finger guide'] if moving else [body,'Finger guide','ID plate']
    c.couplings={}
    x0=outside/2-width/2
    chamber=x0+3.8
    bottom=60.65 if moving else foot-travel-8.2
    diameter=20 if stroke>3 else 16
    cap=2.4 if moving else 4
    seq=[0,travel,travel,0,0] if moving else [0,travel,travel,0]
    c.joint('piston','Finger piston','Z',(0,0,bottom),seq,kind='slider',parent='wrist' if moving else 'base')
    c.hole(body,(0,0,bottom-.35),5.2,deck-bottom+1)
    c.hole(body,(0,0,bottom-.35),diameter+.2,cap+travel+.7)
    for shell in [body,'Gripper head'] if moving else [body]:
        c.cut(shell,(-chamber,-5,foot-2.25),(2*chamber,10,deck-foot+3.25))
    c.cyl('Finger piston head',(0,0,bottom),diameter,cap,DRIVE,group='piston')
    c.cyl('Finger piston rod',(0,0,bottom+cap),5,foot-2-bottom-cap,DRIVE,group='piston')
    c.box('Cam bridge',(-chamber+.2,-4.75,foot-2),(2*chamber-.4,9.5,2),DRIVE,'piston')
    cam_notes(c,' and '.join(c.covers),travel)
    for s,side in SIDES:
        group=side.lower()
        c.joint(group,side+' slide','X',(0,0,start),[-s*v for v in seq],kind='slider',parent='wrist' if moving else 'base')
        cam_slide(c,side,180 if s<0 else 0,group,x0,-travel,pin_z,foot,deck,x0,'Finger guide',thickness,2)
        x=s*x0
        name=side+' blade'
        c.box(name,(x-width/2,-span/2,start),(width,span,top-start),STEEL,group)
        c.join_box(name,(x-width/2+1,-3,start-2),(width-2,6,2.5))
        for z in (top-size-1,top-size-1-pitch):
            c.hole(name,(x-width/2-1,0,z),size,width+2,'X')
        c.cut(name,(x-width/2+.5,-span/2-.5,start+1),(width-1,1,3))
        c.box(side+' wiper',(x-width/2,span/2,start),(width,.5,3),STOP,group)


def standard_parallel(long):
    if long:
        model='MHZL2-20D'
        c=Cell('flange-fork','Undercut flange lifter',
               'Opposed long-stroke slides carry stepped hooks that engage beneath a molded flange.',
               'Lift a tray insert with a 7 mm neck and a 12 mm head. The hooks clear the head when open and seat below it.',
               'Open above the insert, lower the hooks below the lip and close. Verify axial clearance under the head before approaching. '
               'The empty cycle shows the full stroke. Make the hooks as a matched pair and check the actual finger offset.'+NOTE,
               [model,'undercut','undercut fingers','гачковий захват','підхоплення'])
        w,d,h,total,pitch,stroke,outside,thick,span,bolt,spacing=46,28,57.4,85.4,22,11,43.6,8,12,4,10
    else:
        model='MHZ2-16D'
        c=Cell('relay-picker','Miniature relay picker',
               'Opposed narrow fingers on a shared linear guide center a small component while keeping both ends accessible.',
               'Transfer an 8 mm wide molded relay from a presentation rail into a test nest.',
               'Locate the relay by the two parallel sides of its housing. Allow clearance for the terminals below it. '
               'Use the flat master fingers directly for a trial fit and fit compliant contact strips if needed.'+NOTE,
               [model,'relay','component insertion','захват реле','монтаж компонентів'])
        w,d,h,total,pitch,stroke,outside,thick,span,bolt,spacing=30,20,42.5,67.3,16,3,20.9,5,8,3,7
    c.phases=['Close','Hold','Open']
    c.box('Cylinder',(-w/2,-d/2,0),(w,d,h),HOUSING)
    mount_size=5 if long else 4
    for s,_ in SIDES:
        c.hole('Cylinder',(s*pitch/2,0,-1),mount_size,6 if long else 5.5)
        for z in (7.5,31.5):
            c.hole('Cylinder',(s*(w/2-3),-d/2-1,z),mount_size-.6,d+2,'Y')
        c.cut('Cylinder',(s*w*.24-1,-d/2-1,3),(2,3,h-6))
        c.cut('Cylinder',(s*w*.24-1,d/2-2,3),(2,3,h-6))
    ports(c,'Cylinder',d/2,9,h*.47)
    c.box('ID plate',(-5,-d/2-.25,h-7),(10,.25,4),LABEL)
    rail(c,'base',w+8,d-1,h,7,6)
    flat_fingers(c,False,outside,stroke,thick,h+7,total,span,bolt,spacing)
    c.seat.update({'Rear attachment':f'2 × M{mount_size}, {pitch} mm centers','Outside across bare fingers':f'{outside-2*stroke:g}–{outside} mm'})
    c.stock('blade-'+model.lower(),'Parallel finger unit '+model,'SMC '+model,
            'Order the standard double-acting version with mounting threads in the opening direction.',
            specs={'Total closing travel':f'{2*stroke} mm','Body width':f'{w} mm'},
            seat={'Rear mount':c.seat['Rear attachment'],'Attachment threads':c.seat['Finger mounting']},bodies=list(c.parts))
    if long:
        # Outside-mounted forks clear the inner gap even at the end stop.
        for s,side in SIDES:
            g=side.lower()
            name=side+' hook'
            x=outside/2
            c.box(name,(x,-6,total-20),(5,12,38),TOOL,g)
            c.join_box(name,(x-9,-6,total+14),(10,12,4))
            for i,z in enumerate([total-5,total-15]):
                c.hole(name,(x-1,0,z),4.5,7,'X')
                screw=side+f' hook screw {i+1}'
                c.cyl(screw,(x-5,0,z),3.95,10,STOP,axis='X',group=g)
                c.join_cyl(screw,(x+5,0,z),7,4,'X')
                c.hole(screw,(x+7,0,z),3,3,'X')
                if s<0:c.rotate(screw,180)
            if s<0:c.rotate(name,180)
        c.stock('grip-hook-blank','Flange hook blank','6061-T6 bar, 14 × 12 × 38 mm',
                'Mill an L profile with a 5 mm shank and 4 mm foot. On the 12 mm centerline drill two Ø4.5 mm holes at 5 and 15 mm from the shank end.',
                qty=2,specs={'Projection below finger':'18 mm','Hook depth':'9 mm'},
                seat={'Bolt pitch':'10 mm'},bodies=['Right hook'])
        c.use('socket-head-cap','m4-10','Insert from the outside, two screws per hook.',qty=4)
        c.specs['Nominal gap']='5.6–27.6 mm at the blades'
        c.specs['Hook opening']='3.6–25.6 mm'
    return c


def synchronizer(c):
    """The opposed racks run beside one another, each on its own ram."""
    c.covers=['Flat cylinder','Finger guide']
    c.couplings={'right':'left','pinion':'left'}
    c.principle+=(' Hide the flat cylinder and finger guide to inspect the example drive. '
                  'Opposing pistons move two racks. A single idler synchronizes the slides. '
                  'The internal arrangement is illustrative. Verify actual cylinder construction with the supplier.')
    c.cut('Flat cylinder',(-22,-8.5,11),(44,17,5))
    m=.55
    r=8*m
    spin=math.degrees(11.95/r)
    c.joint('pinion','Synchronizer','Z',(0,0,11),[0,spin,spin,0])
    c.cyl('Idler axle',(0,0,11),3,4,STEEL)
    c.profile('Idler pinion',pinion_outline(0,0,m),11.2,3.5,PIN,'pinion')
    c.hole('Idler pinion',(0,0,11),3.1,4)
    teeth=[(x,-y) for y,x in rack_teeth(m,-r,0,-2,9)]
    rack=[*teeth,(20,teeth[-1][1]),(20,7.5),(teeth[0][0],7.5)]
    for s,side in SIDES:
        group=side.lower()
        c.rotate('Flat cylinder',180 if s<0 else 0)
        c.cut('Flat cylinder',(4.4,3.7,3.5),(15.8,3.8,8))
        c.hole('Flat cylinder',(-15.8,5.6,5.5),3.2,21,'X')
        c.hole('Flat cylinder',(-15.8,5.6,5.5),9.2,18,'X')
        c.rotate('Flat cylinder',180 if s<0 else 0)
        c.cut('Finger guide',(4.4 if s>0 else -20.2,s*5.4-.6,14),(15.8,1.2,4))
        c.profile(side+' rack',rack,11.2,3.5,DRIVE,group)
        c.cyl(side+' piston',(-3 if s>0 else -1,5.6*s,5.5),9,4,DRIVE,axis='X',group=group)
        c.cyl(side+' rod',(1 if s>0 else -16.6,5.6*s,5.5),3,15.6,STEEL,axis='X',group=group)
        c.box(side+' clevis',(16.6,4,3.8),(3.4,3.2,7.4),DRIVE,group)
        c.box(side+' key',(16.6,5,14.7),(3.4,.8,2.3),DRIVE,group)
        if s<0:
            for suffix in [' rack',' clevis',' key']:
                c.rotate(side+suffix,180)


def low_profile():
    model='MHF2-12D1'
    c=Cell('thin-tray-pick','Low-profile tray clamp',
           'The actuator sits behind two short precision slides. A shallow body keeps the wrist close to the pickup plane.',
           'Grip the outside of a 12 mm wide carrier from a shallow feeder tray where tall fingers would hit the cover.',
           'Present the Z face of the slides to the carrier. Contact the short flat ends and leave room for the guides behind them. '
           'The cycle stops 0.1 mm short of face contact.'+NOTE,
           [model,'low profile','flat gripper','низькопрофільний захват','касета'])
    c.phases=['Close','Hold','Open']
    c.box('Flat cylinder',(-34,-20,0),(68,40,15),HOUSING)
    for s,_ in SIDES:
        c.hole('Flat cylinder',(s*29,0,-1),4,11)
        c.hole('Flat cylinder',(s*21,0,-1),3,4)
        c.hole('Flat cylinder',(s*10,-21,7.7),5,7,'Y')
        c.cut('Flat cylinder',(s*26-1,-21,2),(2,3,11))
        c.cut('Flat cylinder',(-35,s*14-1,6),(70,2,2))
    rail(c,'base',68,25,15,4,12)
    for s,side in SIDES:
        group=side.lower()
        c.joint(group,side+' low slide','X',(0,0,19),[0,-s*11.95,-s*11.95,0],kind='slider')
        jaw=side+' slide'
        x=22*s
        c.box(jaw,(x-10,-10,19),(20,20,6),STEEL,group)
        c.join_box(jaw,(x-9,-6,17),(18,12,3))
        for y in (-5,5):
            c.hole(jaw,(x,y,20),4,6)
        c.cut(jaw,(x-2,-11,24.7),(4,22,1))
        c.box(side+' seal',(x-9,-11,19),(18,1,2),STOP,group)
    c.specs.update({'Rated total stroke':'24 mm','Bare gap in demo':'0.1–24 mm','Body':'68 × 40 × 19 mm','Overall height':'25 mm'})
    synchronizer(c)
    c.seat.update({'Rear mount':'2 × M4, 58 mm centers, 10 mm deep','Location':'Ø3 mm seats, 42 mm centers','Ports':'2 × M5'})
    c.stock('grip-mhf2-12d1','Low-profile air gripper','SMC MHF2-12D1',
            'Double-acting long version. Use the rear face or the supplied dedicated mounting screws.',
            specs={'Stroke':'24 mm','Bore':'12 mm'},seat=c.seat)
    return c


def wide_slide():
    model='MHL2-16D1'
    c=Cell('wide-case-grip','Wide-opening case handler',
           'Two opposing piston sets extend the fingers outside the cylinder. The moving rod sets pass one another in separate guide bores.',
           'Center a 140 mm wide polymer instrument case between two loading rails.',
           'Place the case between the projecting ends of the fingers. Keep its upper face below the guide rods. '
           'Allow 200 mm overall open width before adding tooling. Set the approach clearance around the fittings.'+NOTE,
           [model,'box handling','dual piston','довгохідний захват','корпус'])
    c.phases=['Close','Hold','Open']
    c.box('Twin cylinder',(-45,-21.5,0),(90,43,39),HOUSING)
    c.covers=['Twin cylinder']
    c.principle+=' Hide Twin cylinder to follow both sets of pistons in their separate bores. The timing link keeps the two end carriages centered.'
    for s,side in SIDES:
        c.hole('Twin cylinder',(s*35,0,-1),5,10)
        c.hole('Twin cylinder',(s*37.5,-22.5,19.5),5.5,45,'Y')
        c.cut('Twin cylinder',(-46, s*19-1,38),(92,2,2))
    for x in (-25,25):
        c.hole('Twin cylinder',(x,-22.5,19),5,9,'Y')
    for s,side in SIDES:
        group=side.lower()
        c.joint(group,side+' piston pair','X',(0,0,0),[0,-s*30,-s*30,0],kind='slider')
        x=92.5*s
        jaw=side+' end carriage'
        c.box(jaw,(x-7.5,-21.5,1),(15,43,54),DECK,group)
        for i,(y,z) in enumerate([(s*10,9),(-s*10,30)]):
            c.hole('Twin cylinder',(-46,y,z),8.2,92,'X')
            c.hole('Twin cylinder',(-19,y,z),16.2,38,'X')
            c.ring(side+' piston '+str(i),(15*s-3,y,z),16,8,6,DRIVE,axis='X',group=group)
            c.cyl(side+' rod '+str(i),(x-7.5-100 if s>0 else x+7.5,y,z),8,100,STEEL,axis='X',group=group)
            c.cyl(side+' end nut '+str(i),(x+7.5-1 if s>0 else x-7.5,y,z),10,1,STEEL,axis='X',group=group)
            c.hole(jaw,(x-8.5 if s<0 else x+6.4,y,z),10.1,2.1,'X')
            for a in (-45,45):
                sleeve=f'{side} guide {i} {a+45}'
                c.ring(sleeve,(a if a>0 else a-4,y,z),13,8.2,4,STOP,axis='X')
        for y in (-12.5,12.5):
            c.hole(jaw,(x-9,y,47),5,18,'X')
    c.specs.update({'Finger opening':'110–170 mm','Total stroke':'60 mm','Clearance across fingers':'200 mm fully open'})
    c.seat.update({'Rear mount':'2 × M5 on 70 mm centers','Attachment':'2 × M5 through per finger, 25 mm pitch'})
    c.stock('grip-mhl2-16d1','Wide-opening air gripper','SMC MHL2-16D1',
            'Order the 60 mm total stroke option. The projecting rods and finger plates are included.',
            specs={'Total stroke':'60 mm','Nominal bore':'16 mm'},seat=c.seat)
    return c


def rotary():
    c=Cell('index-grip','Grip-and-index wrist',
           'A coaxial rotary actuator turns the moving parallel gripper through 180° between pickup and release.',
           'Rotate a keyed 7.9 mm wide connector insert by half a turn while carrying it between two assembly stations.',
           'Connect the two valve pairs separately. Clamp, verify grip, index the wrist and only then release. '
           'Interlock the return with clearance above the receiving nest. The animation uses a nominal mid-stroke clamp.'+NOTE,
           ['MRHQ16D-180S','rotary gripper','pick and turn','поворотний захват','орієнтування'])
    c.phases=['Grip','Index 180°','Release','Return empty']
    c.cyl('Rotary stator',(0,0,0),45,60,HOUSING)
    c.join_box('Rotary stator',(-32,-11,3),(18,22,48))
    for s,_ in SIDES:
        c.hole('Rotary stator',(s*15,0,-1),5,12)
        c.hole('Rotary stator',(-24,-12,27+s*13),5.5,24,'Y')
        for z in (12,37):
            c.hole('Rotary stator',(8*s,-23,z),5,10,'Y')
    c.ring('Rotary bearing',(0,0,60),44,31,7,DECK)
    c.joint('wrist','Indexing spindle','Z',(0,0,60),[0,0,180,180,0])
    c.cyl('Output spindle',(0,0,60),30,9,STEEL,group='wrist')
    c.cyl('Gripper head',(0,0,69),40,12,DECK,group='wrist')
    c.box('Timing mark',(16,-1,81),(3,2,.5),TOOL,'wrist')
    rail(c,'wrist',31,20,81,6,6)
    flat_fingers(c,True,20.9,3,5,87,106.7,8,3,7)
    c.specs.update({'Turn':'180°','Gripper stroke':'6 mm total','Demo grip':'7.9 mm'})
    c.seat.update({'Rear mount':'2 × M5 on 30 mm centers','Finger sweep':'Allow rotation around Z with the part attached.'})
    c.stock('grip-mrhq16d','Rotary air gripper','SMC MRHQ16D-180S',
            'Double acting, 180° option. Confirm switch and stop options when ordering.',specs={'Angle':'180°','Stroke':'6 mm total'},seat=c.seat)
    return c


def sector(c,name,z,od,bore,h,color,group):
    """100 degree sector, split along radial planes for the three fingers."""
    c.ring(name,(0,0,z),od,bore,h,color,group=group)
    c.rotate(name,-50)
    c.cut(name,(-22,0,z-1),(44,23,h+2))
    c.rotate(name,100)
    c.cut(name,(-22,-23,z-1),(44,23,h+2))
    c.rotate(name,-50)


def seal_installer():
    c=Cell('seal-installer','O-ring expansion and stripping head',
           'Three expanding sectors stretch a seal over an external shoulder. A separate 5 mm axial stroke retracts the sectors behind their strippers.',
           'Plan installation of a 34 × 2.5 mm seal over a Ø36 mm lead-in onto a piston. Confirm allowable elastomer strain and groove fit on a sample.',
           'Use the A jaw set for external installation. Leave the B set idle. Extend the sectors inside the loose ring and spread them together. '
           'The robot moves the head over the shoulder during the hold. Retract the sectors while the visible outer lips push the seal into the groove. '
           'Withdraw clear of the shoulder before closing. Order matched tooling sized to the actual seal and shoulder. '
           'This interface model shows the unloaded sequence. Cartridge mounts, stripper springs and stem profiles are schematic.'+NOTE,
           ['SCHUNK','ORG 85','304120','seal assembly','O-ring','монтаж ущільнень','розтискач'])
    c.phases=['Extend','Expand','Present to groove','Strip','Withdraw','Close']
    c.specs.update({'Bare gripper':'Ø85 × 98 mm','A travel available':'21 mm per finger',
                    'Demo spread':'5.8 mm per sector','Strip stroke':'5 mm','Tool OD at pickup':'32 mm'})
    c.seat.update({'Rear mount':'3 × M5 on Ø55 mm, max 10 mm engagement','Tooling':'Three matched external seal cartridges',
                   'Approach':'Coaxial, along Z','Pneumatic functions':'A jaw open and close, A jaw advance and retract'})
    c.cyl('Gripper shell',(0,0,0),85,71,HOUSING)
    c.cyl('Slide housing',(0,0,71),85,13,DECK)
    for a in [0,120,240]:
        x,y,_=direction(a)
        c.hole('Gripper shell',(x*27.5,y*27.5,-1),5,11)
        c.hole('Gripper shell',(x*27.5,y*27.5,-1),8,3)
        c.rotate('Slide housing',-a)
        c.cut('Slide housing',(10,-4.1,82),(29,8.2,3))
        c.rotate('Slide housing',a)
    ports(c,'Gripper shell',42.5,15,14)
    ports(c,'Gripper shell',42.5,43,14)
    c.box('Product mark',(-8,-42.6,62),(16,1.2,6),LABEL)
    c.cut('Product mark',(-8.5,-42.5,61),(17,2,8))
    pin_z,foot=piston_cam(c,'Gripper shell','Slide housing',71,5.8,0,[0,0,5.8,5.8,5.8,5.8,0])
    c.couplings.update(strip2='strip1',strip3='strip1')
    for k in range(3):
        angle=k*120
        number=k+1
        key='expand'+str(number)
        axial='strip'+str(number)
        c.joint(key,'Expand '+str(number),direction(angle),(0,0,84),[0,0,5.8,5.8,5.8,5.8,0],kind='slider')
        c.joint(axial,'Advance '+str(number),'Z',(0,0,98),[0,5,5,5,0,0,0],kind='slider',parent=key)
        cam_slide(c,number,angle,key,14,5.8,pin_z,foot,71,11,'Slide housing',13,1.9)
        master=f'A slide {number}'
        c.box(master,(10,-5,84),(22,10,14),STEEL,key)
        c.join_box(master,(11,-4,82.1),(20,8,3))
        c.hole(master,(15,0,88),1.8,11)
        for x in (23,28):
            c.hole(master,(x,0,92),3,7)
        c.rotate(master,angle)
        parked=f'Idle B slide {number}'
        c.box(parked,(23,-5,84),(17,10,14),STOP)
        for x in (28,35):
            c.hole(parked,(x,0,92),3,7)
        c.rotate(parked,angle+60)
        stripper=f'Stripper {number}'
        sector(c,stripper,98,40,32.6,17,DECK,key)
        c.join_box(stripper,(18,-5,98),(13,10,5))
        for x in (23,28):
            c.hole(stripper,(x,0,97),3.3,7)
        c.rotate(stripper,angle)
        tip=f'Sector {number}'
        sector(c,tip,98,32,28,17,TOOL,axial)
        c.join_cyl(tip,(15,0,90),1.6,9)
        c.rotate(tip,angle)
    c.stock('org-seal-body','Double-triad O-ring gripper','SCHUNK ORG 85 · 304120',
            'Pneumatic body with three A jaws, three B jaws and independent axial retraction on A.',
            specs={'A stroke':'21 mm radial, 5 mm axial','B stroke':'15 mm radial'},
            seat={'Mount':'3 × M5, Ø55 mm pitch circle'},bodies=[n for n in c.parts if not n.startswith(('Sector','Stripper'))])
    c.stock('org-outer-tools','External O-ring tool set','ORG 85 compatible, matched three-sector set',
            'Order a complete application-specific cartridge set with fixing hardware. Specify 34 × 2.5 mm seal, Ø36 mm shoulder and 5 mm stripping stroke. Verify spring clearance with the tooling supplier.',
            specs={'Sectors':'3 × 100°','Retracted face':'17 mm above the jaws','Demo sector OD':'32 mm closed'},
            seat={'Carrier':'ORG 85 A jaws','Tip ID':'28 mm closed'},
            bodies=[n for n in c.parts if n.startswith(('Sector','Stripper'))])
    return c


def designs():
    yield from centric_tools()
    yield from swing_tools()
    yield standard_parallel(False)
    yield standard_parallel(True)
    yield low_profile()
    yield wide_slide()
    yield rotary()
    yield seal_installer()
