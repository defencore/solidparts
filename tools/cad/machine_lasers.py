"""XY laser workstations. Work envelopes and joints use mechanical datums only.

The selected drive modules determine travel and carriage hole patterns. Laser
packages and extraction cabinets are indicative OEM integration envelopes.
The missing panels are a CAD section, not an operable machine configuration.
"""
from itertools import product
from cell import Cell
from cell_axis import Rail, belt

BODY, POST, TRAY = '#415367', '#687d93', '#8f9ba7'
ACCENT, TOOL, INK = '#df8127', '#1d918a', '#2b3544'
BRIGHT, GOLD = '#d6dee1', '#c79543'
LIMITS = (' This is a mechanical layout. Source, head and guard dimensions are allowances for an OEM package. '
          'Specify a complete enclosed system with extraction, controls, utilities and protective glazing through a qualified integrator. '
          'Only a complete enclosed system may be put into service. Glazing and optical paths are omitted for visibility. '
          'Extraction, cooling and containment require supplier sizing and acceptance. The CAD model does not verify airflow, filtration or thermal duty. '
          'Use only materials approved by the equipment supplier. The motion study is a dry travel check.')


def machine(kind, name, width, height, drive, application, summary, use, setup, tags):
    c = Cell('laser-'+kind+'-xy',name,summary,use,setup+LIMITS,
             ['laser', 'laser CNC', 'laser cutter', 'лазерний гравер', 'лазерна різка', *tags])
    c.covers=[]
    c.couplings={}
    packages=('chassis','package','tray','slat') if kind=='fiber' else ('chassis','package','deck')
    c.quoted={f'laser-{kind}-{part}' for part in packages}
    c.machine=dict(area=f'{width} × {height} mm',drive=drive,application=application)
    c.specs.update({'Working field':c.machine['area'],'Independent axes':'2 · X and Y',
                    'Process package':application,'Transmission':drive})
    c.phases=['Approach first corner','Traverse X','Index Y','Return X','Close rectangle','Park at datum']
    return c


def slides(c, width, ymin, ymax, moving_table=False):
    # The tool moves +Y relative to the material when a sliding table moves -Y.
    sign=-1 if moving_table else 1
    path=[0,ymin,ymin,ymax,ymax,ymin,0]
    c.joint('y','Table traverse' if moving_table else 'Gantry traverse','Y',(0,0,0),
            [sign*y for y in path],kind='slider')
    c.joint('x','Head carriage','X',(0,0,0),[0,-width/2,width/2,width/2,-width/2,-width/2,0],
            kind='slider',parent='base' if moving_table else 'y')


def lc40(c, tag, origin, order, travel, parent, group, span=0, side=1):
    """Powered LC40B-KM02. N2 adds a free saddle, tied by the tool plate."""
    belt(c,tag,origin,order,travel,parent,group,span,side)
    r=Rail(c,tag,origin,order)
    # Extend the bottom slot pockets to the LC40 hard-stop keep-outs.
    # The slot entry is narrow. Its undercut receives the rotating nut.
    b=travel/2+36
    for v in (-20,20):
        r.cut(r.tag+'Channel',-b-1,v-8.2,4,2*b+2,16.4,7.5)
        for end,u in (('Drive',b-1),('Return',-b-10)):
            r.cut(r.tag+end+' housing',u,v-4,-1,11,8,8)
            r.cut(r.tag+end+' housing',u,v-8.2,4,11,16.4,7.5)
    for i,offset in enumerate((-span/2,span/2) if span else (0,),1):
        for v in (-12.5,12.5):
            r.hole(r.tag+'Carriage '+str(i),offset,v,42.7,4,9)
    if span:
        del c.parts[r.tag+'Belt clamp 2']
    # Include the full motor connection allowance beyond the encoder.
    r.box('Connector',travel/2+42,144 if side>0 else -174,6,28,30,28,POST,parent)
    c.specs.update({'Linear guide':'LC40 recirculating ball carriage','Belt travel':'90 mm/rev',
                    'Motor':'NMS23-E08P1T3A · encoder','Motor kit':'AC183 coupling · AP187 sensor bracket'})
    c.seat.update({'LC40 saddle':'6 × M4 on 25 mm grid · 8 mm deep',
                   'Rail base':'8 mm T-slots · 40 mm centers'})
    c.orders['hammer-nut']='80/20 3931 · M6 × 1 · 40 Series'


def cabinet(c, kind, width, depth, roof, port):
    """Open section through a supplier's enclosure. Lower surfaces at Z=6."""
    x, y = width/2, depth/2
    c.box('Base pan',(-x,-y,0),(width,depth,6),BODY)
    c.box('Guard shell',(-x,-y,6),(width,depth,roof-6),POST)
    c.cut('Guard shell',(-x+8,-y+8,5),(width-16,depth-16,roof-5))
    c.cut('Guard shell',(-x+24,-y-1,42),(width-48,10,roof-62))
    c.cut('Guard shell',(-x-1,-y+24,42),(width+2,depth-48,roof-62))
    # Leave the glazing out of the CAD section to expose the drives.
    c.box('Roof frame',(-x,-y,roof),(width,depth,6),BODY)
    c.cut('Roof frame',(-x+24,-y+24,roof-1),(width-48,depth-48,8))
    c.box('Door frame',(-x+24,-y,42),(width-48,8,roof-62),INK)
    c.cut('Door frame',(-x+40,-y-1,58),(width-80,10,roof-94))
    c.box('Door pull',(-68,-y-28,45),(136,28,10),BRIGHT)
    c.cut('Door pull',(-58,-y-20,44),(116,21,12))
    c.box('Operator panel',(-94,-y-9,10),(188,9,27),ACCENT)
    c.box('Status display',(-84,-y-11,14),(96,2,19),INK)
    c.covers.extend(['Guard shell','Roof frame','Door frame','Door pull','Operator panel','Status display'])
    c.stock('laser-'+kind+'-chassis',f'{kind.upper()} laser cell enclosure',
            f'OEM enclosure package · {width} × {depth} mm pan',
            'Specify the complete cabinet, closed covers, rated glazing, protective controls and utility bay. Verify supplier mounting drawings.',
            specs={'Pan':f'{width} × {depth} mm','Height':f'{roof+6} mm'},
            seat={'Duct allowance':f'Ø{port} mm','Rear utility bay':'145 mm projection'},
            bodies=['Base pan',*c.covers,'Service bay'])
    collection(c,kind,x,y,roof,port)
    utilities(c,kind,x,y,roof)
    c.seat.update({'Base':f'{width} × {depth} mm','Rear projection':'270 mm plus duct and service clearance',
                   'Collection outlet':f'Ø{port} mm nominal · confirm plant connection'})


def collection(c,kind,x,y,roof,port):
    """Rear stage on the enclosure frame, upstream of a remote extraction plant."""
    metal=kind=='fiber'
    center=-285 if metal else -x*.5
    width=2*port+110
    left=center-width/2
    z=roof*.48
    top=roof-50
    start=len(c.parts)
    c.box('Collector shelf',(left-8,y,0),(width+16,220,6),BODY)
    c.box('Filter chamber',(left,y,6),(width,210,top-6),POST)
    c.cut('Filter chamber',(left+4,y+4,10),(width-8,202,top-9))
    # Register the feet to the shelf. Chamber walls and the pan touch the
    # support along their edges. The screen lifts through the service lid.
    for dx,dy in product((16,width-16),(20,190)):
        c.hole('Collector shelf',(left+dx,y+dy,-1),6,8)
        c.hole('Filter chamber',(left+dx,y+dy,5),6.6,6)
    if metal:
        # Rear lip of the stationary debris tray ends at Y=203.
        c.box('Underbed duct',(center-165,203,10),(330,y-211,35),BODY)
        c.cut('Underbed duct',(center-162,202,13),(324,y-209,29))
        for name,d,h in [('Guard shell',y-9,10),('Filter chamber',y-1,6)]:
            c.cut(name,(center-162,d,13),(324,h,29))
        pickup='Under-slat pickup · 324 × 29 mm clear opening'
        duty='Require a dedicated metal cutting collector and a matched inlet stage for the actual particulate, sparks and combustible dust risk.'
    else:
        c.ring('Capture lip',(center,y-34,z),port,port-6,20,INK,'Y')
        c.ring('Intake flange',(center,y-14,z),port+28,port-6,6,BRIGHT,'Y')
        c.hole('Guard shell',(center,y-9,z),port-6,10,'Y')
        c.hole('Filter chamber',(center,y-1,z),port-6,6,'Y')
        pickup=f'Rear capture collar · Ø{port} mm'
        duty='Specify the remote extractor and its particle and gas stages for the approved materials. Confirm media compatibility with the supplier.'
    c.hole('Filter chamber',(center,y+205,z),port-6,6,'Y')
    c.ring('Outlet flange',(center,y+210,z),port+28,port-6,6,BRIGHT,'Y')
    c.ring('Extraction port',(center,y+216,z),port,port-6,54,INK,'Y')
    # Media are service envelopes. Never imply a selected filter rating.
    for i,(name,offset) in enumerate((('Inlet cassette',55),('Collection cassette',122))):
        c.box(name,(left+4,y+offset,10),(width-8,32,top-10),ACCENT if not i else TOOL)
        c.cut(name,(left+15,y+offset-1,22),(width-30,4,top-34))
    c.box('Service lid',(left,y,top),(width,210,5),INK)
    c.box('Lid grip',(center-48,y+94,top+5),(96,20,22),ACCENT)
    c.cut('Lid grip',(center-40,y+93,top+4),(80,22,16))
    c.covers.extend(['Filter chamber','Service lid','Lid grip'])
    code=f'laser-{kind}-collector'
    c.quoted.add(code)
    c.stock(code,'Underbed metal fume collection' if metal else f'{kind.upper()} extraction module',
            f'OEM collection train · Ø{port} mm interface',
            duty+' Include the chamber, two removable cassettes, shelf fixings, ductwork, external suction plant and flow supervision. The remote equipment is off model.',
            specs={'Inlet':pickup,'Remote plant':'Supplier selection','Access':'Top withdrawal'},
            seat={'Shelf':'4 × M6 at '+str(width-32)+' × 170 mm','Outlet':f'Ø{port} mm','Lift clearance':f'{top-10} mm plus handling space'},
            bodies=list(c.parts)[start:])
    c.specs['Fume path']=pickup+' → service cassettes → external suction'


def utilities(c,kind,x,y,roof):
    """Separate forced-air controls cabinet and a paired liquid service panel."""
    face=y+145
    c.box('Service bay',(x*.1,y,12),(x*.82,145,roof-30),INK)
    c.covers.append('Service bay')
    for intake,cx,z in ((True,x*.1+74,88),(False,x*.92-74,roof-92)):
        label='Controls fan' if intake else 'Cabinet outlet'
        c.cut('Service bay',(cx-46,face-4,z-46),(92,5,92))
        c.box(label,(cx-58.25,face,z-58.25),(116.5,16,116.5),TRAY)
        for i in range(6):
            c.cut(label,(cx-44,face-1,z-39+14*i),(88,18,7))
        if intake:
            c.join_box(label,(cx-45,face-43,z-45),(90,44,90))
            c.hole(label,(cx,face-44,z),77,46,'Y')
        c.stock('laser-service-'+('fan' if intake else 'vent'),label,
                'Rittal SK 3237.100' if intake else 'Rittal SK 3237.200',
                'Ventilate only the isolated controls bay. Confirm cabinet heat load, available power and installation clearances.',
                specs={'Face':'116.5 × 116.5 mm','Projection':'16 mm'},seat={'Panel opening':'92 × 92 mm'},bodies=[label])
    # Cut the cavity after opening the ventilation ports. This keeps
    # every intermediate feature open to the outside during regeneration.
    c.cut('Service bay',(x*.1+3,y+3,15),(x*.82-6,139,roof-36))
    c.specs['Controls cooling']='Separate Rittal fan and outlet · independent of process extraction'
    if kind=='diode':
        c.specs['Head cooling']='Integrated OEM air cooling · confirm thermal rating'
        return
    # Fluid service terminates on the integral OEM block. The external
    # recirculator and flexible lines are sized with the source package.
    x0=x*.51
    c.box('Liquid bay partition',(x0-82,y+3,15),(164,139,122),BODY)
    c.cut('Liquid bay partition',(x0-79,y+2,14),(158,141,120))
    c.covers.append('Liquid bay partition')
    c.box('Thermal manifold',(x0-62,y+3,58),(124,36,54),BODY)
    for dx,label,color in ((-34,'Supply',TOOL),(34,'Return',ACCENT)):
        cx=x0+dx
        c.hole('Service bay',(cx,face-4,85),31.75,5,'Y')
        c.hole('Thermal manifold',(cx,y+25,85),9.5,16,'Y')
        c.ring(label+' line',(cx,y+39,85),15,9.5,63.6,color,'Y')
        part=label+' coupling'
        c.cyl(part,(cx,face-16,85),31.4,46,BRIGHT,'Y')
        c.join_cyl(part,(cx,face-42.4,85),12,28,'Y')
        c.join_cyl(part,(cx,face,85),38.1,23,'Y')
        c.hole(part,(cx,face+19,85),15,12,'Y')
    c.stock('laser-cooling-coupling','Panel dry-break coupling','CPC NS6D42006',
            'Provide two valved panel bodies. Confirm matching inserts, fluid compatibility and circuit capacity with the thermal system supplier.',2,
            specs={'Length':'72.4 mm','Face':'Ø38.1 mm'},seat={'Panel bore':'Ø31.75 mm','Hose barb':'9.5 mm ID'},bodies=['Supply coupling'])
    code=f'laser-{kind}-cooling'
    c.quoted.add(code)
    c.stock(code,f'{kind.upper()} closed cooling circuit','OEM matched thermal package',
            'Include the external recirculator, matching hose set, source connections and monitoring. The CAD model ends at the cabinet manifold. '
            'Confirm or revise the two service fittings after sizing the complete loop.',
            specs={'Package':'Dedicated closed liquid circuit'},seat={'Panel centers':'68 mm'},
            bodies=['Thermal manifold','Supply line','Return line','Liquid bay partition'])
    c.specs['Process cooling']='Independent external liquid loop · supply and return shown'


def tool(c,kind,y,top,bottom,span=0):
    """Separate machined angle carrier and a replaceable OEM head envelope.

    All load-bearing faces are referenced to the moving carriage top. The rear
    leg stands out from the front of the rail. The mount pattern corresponds to
    one carriage or two carriages spaced by span along X.
    """
    festo=kind=='fiber'
    width=100 if festo else 70+span
    front=y-(74 if festo else 56)
    length=(44 if festo else 33)+y-front
    shoulder=top-108
    nose=front-23
    c.box('Head bracket',(-width/2,front,top),(width,length,6),ACCENT,'x')
    # Neck the diode carrier to clear both Y channels at X = ±170.
    half=30 if kind=='diode' else 35
    c.join_box('Head bracket',(-half,front,shoulder),(2*half,6,109))
    pitch_x,pitch_y,drill=(73,63,6.6) if festo else (50,25,4.5)
    for off in ((-span/2,span/2) if span else (0,)):
        for dx,dy in product((-pitch_x/2,pitch_x/2),(-pitch_y/2,pitch_y/2)):
            c.hole('Head bracket',(dx+off,y+dy,top-1),drill,8)
    for x,z in product((-18,18),(shoulder+15,shoulder+55)):
        c.hole('Head bracket',(x,front-1,z),4.5,8,'Y')
    c.stock('laser-'+kind+'-angle',f'{kind.upper()} head carrier',
            f'6061-T6 · {width} × {length} × 114 mm blank',
            'Machine both legs to 6 mm. Transfer the carriage pattern from the CAD model. Verify the head interface before drilling.',
            specs={'Plate width':f'{width} mm','Thickness':'6 mm'},
            seat={'Head':'4 × Ø4.5 on 36 × 40 mm','Carriage rows':f'{2 if span else 1} × {pitch_x} × {pitch_y} mm'},bodies=['Head bracket'])
    c.machined.add('laser-'+kind+'-angle')
    if festo:
        c.use('socket-head-cap','m6-20','Use the four ELGC slide threads. Insertion through the 6 mm flange is 14 mm.',4)
        c.use('socket-head-cap','m4-12','Confirm the four head attachment threads with the integrator.',4)
    else:
        c.use('socket-head-cap','m4-12','Four per carriage through the top flange. Use the remaining four at the head interface.',12 if span else 8)
    # The laser module is one replaceable unit. Keep the visible pieces in
    # the same rigid occurrence and indicate its services by an upper boss.
    first=len(c.parts)
    color={'diode':TOOL,'co2':BODY,'fiber':BRIGHT}[kind]
    z0=bottom+34
    assert z0<shoulder+15
    c.box('Head body',(-27,front-46,z0),(54,46,top+15-z0),color,'x')
    for x,z in product((-18,18),(shoulder+15,shoulder+55)):
        c.hole('Head body',(x,front-11,z),4,12,'Y')
    if kind=='diode':
        for i in range(6):
            c.cut('Head body',(-28,y-103,z0+8+i*9),(56,6,3))
        c.cyl('Fan housing',(0,nose,top+15),42,10,INK,group='x')
        c.hole('Fan housing',(0,nose,top+19),33,8)
    else:
        c.cyl('Upper cartridge',(0,nose,top+15),38,34,TOOL,group='x')
        c.cyl('Service union',(0,nose,top+49),21,16,INK,group='x')
        if kind=='fiber':
            c.cyl('Process monitor',(-29,nose,top-39),20,2,ACCENT,'X','x')
    c.cyl('Lower collar',(0,nose,bottom+14),36,20,INK,group='x')
    c.cone('Tool tip',(0,nose,bottom),8,26,14,GOLD,group='x')
    c.stock('laser-'+kind+'-package',f'{kind.upper()} process head and source package',
            f'OEM {kind} process package · 54 × 46 mm head body allowance',
            'Obtain the matched head, source, utility and control package with the machine. This reference envelope has no internal optics.',
            specs={'Body':'54 × 46 mm allowance','Process':c.machine['application']},
            seat={'Interface':'4 × M4 at 36 × 40 mm assumed'},bodies=list(c.parts)[first:])
    c.seat['Head bracket']='36 × 40 mm hole pattern · confirm with supplier'


def deck(c,kind,center,width,length,z,group):
    table='Vacuum tray'
    y=center-length/2
    c.box(table,(-width/2,y,z),(width,length,30),TRAY,group)
    c.cut(table,(-width/2+8,y+8,z+5),(width-16,length-16,27))
    c.box('Grid cartridge',(-width/2+9,y+9,z+5),(width-18,length-18,25),POST,group)
    # Simplified grid. The repeated openings are representative rather than
    # a high-face-count reconstruction of the honeycomb foil.
    for i in range(11):
        x=(i-5)*(width-18)/11
        c.cut('Grid cartridge',(x-(width-18)/33,y+16,z+4),(2*(width-18)/33,length-32,27))
    c.stock('laser-'+kind+'-deck',f'{width} × {length} ventilated work tray',
            f'Laser bed cartridge · {width} × {length} × 30 mm',
            'Use a replaceable bed approved for the selected material, including the mounting clips and debris tray. The grid is simplified.',
            seat={'Plan size':f'{width} × {length} mm'},bodies=[table,'Grid cartridge'])


def portal():
    c=machine('diode','Diode wood engraving portal',340,300,'Three coupled belt modules','Diode · wood',
        'Two synchronized side drives carry the transverse belt axis. The replaceable diode head moves over a stationary ventilated tray.',
        'Lay out a compact enclosed wood engraver or cutter for signs and thin craft stock.',
        'The pair of side motors shares one Y coordinate. Drive the X input to move the head along the crossbeam. The flexible belt path is stationary in CAD.',
        ['wood engraving','дерево','діодний лазер'])
    slides(c,340,-175,125)
    cabinet(c,'diode',910,760,300,100)
    deck(c,'diode',-104,400,360,6,'base')
    for sign in (-1,1):
        name='Left riser' if sign<0 else 'Right riser'
        x=sign*242
        c.box(name,(x-40,-280,6),(80,560,100),BODY)
        c.cut(name,(x-35,-281,11),(70,562,90))
        for dy,v in product((-240,0,240),(-20,20)):
            c.hole(name,(x+v,dy,5),6.6,102)
            c.hole('Base pan',(x+v,dy,-1),6.6,8)
        lc40(c,'Left' if sign<0 else 'Right',(x,0,106),'YXZ',500,'base','y',side=sign)
        # The saddle and T-slot patterns differ. Bring the outer screws in
        # from below, with room to reach the inner screws from above.
        pad='Left foot' if sign<0 else 'Right foot'
        c.box(pad,(x-49,-37,156.7),(98,74,12),BRIGHT,'y')
        for dx,dy in product((-12.5,12.5),(-25,25)):
            c.hole(pad,(x+dx,dy,155.7),4.5,14)
            c.hole(pad,(x+dx,dy,163.7),8,6)
        for dx,dy in product((-41,41),(-20,20)):
            c.hole(pad,(x+sign*dx,dy,155.7),6.6,14)
            c.hole(pad,(x+sign*dx,dy,155.7),11,7.5)
    lc40(c,'Cross',(0,0,168.7),'XYZ',500,'y','x')
    tool(c,'diode',0,219.4,44)
    c.stock('laser-diode-riser','Side rail riser','Aluminium tube 100 × 80 × 5 · 560 mm',
            'Face both risers as a pair. Drill the six holes through each wall. Place the channel slots on the 40 mm transverse spacing.',2,
            specs={'Length':'560 mm','Section':'100 × 80 × 5 mm'},
            seat={'Hole grid':'Ø6.6 · 40 × 240 mm'},bodies=['Left riser'])
    c.stock('laser-diode-foot','Belt gantry adapter plate','Aluminium 98 × 74 × 12 mm',
            'Recess the M4 heads from above and M6 heads from below.',2,
            seat={'Saddle':'25 × 50 mm','Beam':'82 × 40 mm'},bodies=['Left foot'])
    c.machined.update(['laser-diode-riser','laser-diode-foot'])
    c.orders['belt-lc40b0500']='Zaber LC40B0500-KM02'
    c.use('belt-lc40b0500','default','Order three 500 mm KM02 kits. Each contains a recirculating guide, synchronized belt drive, NMS23 motor and coupling. Orient both Y motors outboard.',3)
    c.screws('m6-16',12,'Lower walls to base, six screws per rail. Retain with the cabinet hardware.')
    c.use('socket-head-cap','m4-10','Secure the bridge feet to the Y carriages through the upper recesses.',8)
    c.screws('m6-16',20,'Use six per side rail through the riser and four from below each bridge foot into the crossbeam.')
    c.use('hammer-nut','s6-8-14p5-1p6-8p6-5-2p3','Use 3931 drop-in nuts in the lower channels. Confirm nut rotation and end clearance against the actual slots.',20)
    c.seat.update({'Y centers':'484 mm','Tray center':'X 0 · Y −104 mm','Head travel':'X ±170 mm · Y −175 to +125 mm relative to home'})
    c.steps=['Match the heights of the two machined risers and register their centerlines on the base.',
             'Mount the Y pair and square the X bridge using the gantry hardware.',
             'Check that the angle carrier and simulated head clear the stationary tray at every corner.',
             'Reserve the rear utility space and agree the final mounting drawing with the integrator.']
    return c


def moving_table():
    c=machine('co2','CO₂ acrylic and wood XY station',600,400,'Moving bed and crossbeam belts','CO₂ · compatible acrylic and wood',
        'A fixed bridge carries the X optics carriage. A pair of synchronized Y modules moves the entire work tray beneath it.',
        'Size an enclosed two-axis station for laser-compatible PMMA or wood. Exclude PVC and unidentified plastics.',
        'Positive work coordinates correspond to opposite table travel. The crosshead rides two saddles on one belt. Beam delivery is part of the OEM package.',
        ['CO2 laser','PMMA','акрил','фанера','дерево'])
    slides(c,600,-200,200,True)
    cabinet(c,'co2',1040,990,420,125)
    # The center of the head is on Y = 0. Uprights are outside the moving tray.
    for sign in (-1,1):
        x=sign*245
        bar='Plinth '+str(sign)
        c.box(bar,(x-40,-280,6),(80,560,14),POST)
        for dx,dy in product((-20,20),(-240,0,240)):
            c.hole(bar,(x+dx,dy,5),6.6,16)
            c.hole('Base pan',(x+dx,dy,-1),6.6,8)
        lc40(c,'Port' if sign<0 else 'Starboard',(x,0,20),'YXZ',500,'base','y',side=sign)
        name='Left post' if sign<0 else 'Right post'
        xp=sign*375
        c.box(name,(xp-38,39,6),(76,80,229),BODY)
        c.cut(name,(xp-31,46,5),(62,66,215))
        for xd,yd in product((-18,18),(-20,20)):
            c.hole(name,(xp+xd,79+yd,219),6.6,17)
    c.box('Table plate',(-330,-225,70.7),(660,450,8),BRIGHT,'y')
    for center,xd,yd in product((-245,245),(-12.5,12.5),(-25,25)):
        c.hole('Table plate',(center+xd,yd,69.7),4.5,10)
        c.hole('Table plate',(center+xd,yd,74.2),8,6)
    deck(c,'co2',0,650,440,78.7,'y')
    lc40(c,'Cross',(0,79,235),'XYZ',750,'base','x',100)
    tool(c,'co2',79,285.7,116.7,100)
    c.orders.update({'belt-lc40b0500':'Zaber LC40B0500-KM02','belt-lc40b0750-n2':'Zaber LC40B0750-N2-KM02'})
    c.use('belt-lc40b0500','default','Order two 500 mm LC40B axes with the KM02 motor kit. Allocate 400 mm of synchronized movement to the table.',2)
    c.use('belt-lc40b0750-n2','default','One powered saddle and one free saddle. The rigid bracket sets 100 mm centers, leaving 650 mm travel for a 600 mm field.')
    c.use('socket-head-cap','m6-30','Six per Y rail through the 6 mm pan and 14 mm packing bars.',12)
    c.use('socket-head-cap','m6-25','Four from inside each post through its 15 mm upper pad.',8)
    c.use('hammer-nut','s6-8-14p5-1p6-8p6-5-2p3','Insert six 3931 drop-in nuts into each Y rail and eight into the bridge base T-slots.',20)
    c.stock('laser-co2-plinth','Table rail packing bar','Aluminium flat 80 × 14 × 560 mm',
            'Finish both bars to equal thickness. Drill each for the two LC40 mounting channels.',2,
            seat={'Rail centers':'490 mm','Holes':'6 × Ø6.6 on 40 × 240 mm grid'},bodies=['Plinth -1'])
    c.stock('laser-co2-post','Bridge support post','Aluminium 76 × 80 × 229 mm',
            'Pocket each upright from below. Leave the 15 mm upper pad and maintain the 40 mm cross-slot spacing. Vendor base anchors are omitted.',2,
            seat={'Top':'4 × Ø6.6 on 36 × 40 mm'},bodies=['Left post'])
    c.stock('laser-co2-table','Moving bed backing plate','Aluminium 660 × 450 × 8 mm',
            'Drill the two saddle patterns and recess the screw heads flush. Check the supported mass including the workpiece.',
            seat={'Saddles':'2 × 25 × 50 mm at 490 mm spacing'},bodies=['Table plate'])
    c.machined.update(['laser-co2-plinth','laser-co2-post','laser-co2-table'])
    c.use('socket-head-cap','m4-10','Eight counterbored seats for the Y saddle pair. Use the factory T-slot hardware on the bridge.',8)
    c.seat.update({'X support centers':'750 mm','Y support centers':'490 mm','Work surface':'108.7 mm above pan datum'})
    c.steps=['Fit and indicate the two Y ways on the packing bars. Mount the plate with flush socket heads.',
             'Register the posts outside the swept tray and fit the two-saddle bridge above it.',
             'Check the four relative corners with the template head. The table moves opposite to the work coordinates.',
             'Submit the final interface and tray mass to the enclosure and motion system suppliers.']
    return c


Y_MOUNTS=(-245,0,245)
X_MOUNTS=(-490,-245,0,245,490)
SLIDE={'Saddle':'106 × 78 mm · 4 × M6 on 73 × 63 mm','Mounting blocks':'EAHF at 93 mm centers'}


def screw_axis(c,tag,origin,group,stroke):
    """ELGC-BS-KF-80 section. The 16P screw, bearing races, guide and
    runner internals are schematic. The mounting faces define the layout.
    """
    parent=c.joints[group]['parent']
    r=Rail(c,tag,origin,'XYZ' if group=='x' else 'YXZ')
    assert max(abs(t) for t in c.joints[group]['values'])<=stroke/2
    # Reference U=0 at mid-stroke. Keep the motor on the positive end.
    length=stroke+198.5
    end=stroke/2+119.6
    start=end-length
    base=r.box('Profile',start,-40,0,length,80,20,BODY,parent)
    for v in (-41,36):
        r.cut(base,start-1,v,5.5,length+2,5,4)
    # Two end blocks, explicit support bearing rings and indexed screw.
    for u,t,label in ((start,20,'Floating'),(end-58,58,'Fixed')):
        block=r.box(label+' housing',u,-40,20,t,80,68,TOOL,parent)
        r.hole(block,u-1,0,50,32,t+2,0)
        bearing=r.cyl(label+' bearing',u,0,50,32,t,BRIGHT,parent)
        r.hole(bearing,u-1,0,50,16.4,t+2,0)
        c.covers.append(block)
    for i,v in enumerate((-40,24),1):
        guide=r.box('Bearing way '+str(i),start+20,v,20,length-78,16,58,POST,parent)
        c.covers.append(guide)
    r.screw(group,start,length,50,16,16)
    rotor=next(reversed(c.joints))
    nut=r.box('Ball nut',-31,-21,28,62,42,50,GOLD,group)
    r.hole(nut,-32,0,50,16.5,64,0)
    slide=r.box('Slide',-53,-39,78,106,78,18,ACCENT,group)
    for u,v in product((-36.5,36.5),(-31.5,31.5)):
        r.hole(slide,u,v,81,6,16)
        r.hole(slide,u,v,94.4,7,3)
    c.covers.append(slide)
    stage=r.names[:]
    # EAMM-A-T46-60P direct drive. Split the coupling and servo out of
    # the axis inventory so the purchasing list does not double-count them.
    k=len(r.names)
    housing=r.box('Coupling housing',end,-39.5,10.5,33,79,79,BODY,parent)
    plate=r.box('Motor plate',end+33,-31,19,14,62,62,TRAY,parent)
    for part in (housing,plate):
        r.hole(part,end-1,0,50,34,49,0)
    coupling=r.cyl('Coupling',end,0,50,30,47,ACCENT,rotor)
    r.hole(coupling,end+16,0,50,14.2,32,0)
    c.covers.extend([housing,plate])
    kit=r.names[k:]
    k=len(r.names)
    face=end+47
    flange=r.box('Servo flange',face,-31,19,8,62,62,POST,parent)
    bolt=35/2**.5
    for v,w in product((-bolt,bolt),repeat=2):
        r.hole(flange,face-1,v,50+w,4.3,10,0)
        r.hole(plate,face-11,v,50+w,4,12,0)
    r.box('Servo',face+8,-30,20,106.5,60,60,INK,parent)
    r.box('Service connector',face+67,-14,80,30,28,41,POST,parent)
    r.cyl('Servo shaft',face-30,0,50,14,30,BRIGHT,rotor)
    motor=r.names[k:]
    # The profile is clamped from the sides. Its base has no vertical
    # bolt holes. Register EAHF tabs against the two extrusion grooves.
    k=len(r.names)
    mounts=X_MOUNTS if group=='x' else Y_MOUNTS
    for i,u in enumerate(mounts):
        for side in (-1,1):
            name=r.box(f'Hold down {i+1} {side}',u-9.5,-52.8 if side<0 else 40,0,19,12.8,12.2,BODY,parent)
            tab=r.point(u-9.5,-41 if side<0 else 36.5,5.6)
            c.join_box(name,tab,tuple((19,4.5,3.8)[j] for j in r.perm))
            r.hole(name,u,side*46.5,-1,5.5,15)
            r.hole(name,u,side*46.5,6.7,10,7)
    return stage,kit,motor,r.names[k:k+2]


def fiber():
    c=machine('fiber','Fiber sheet cutting portal',1000,500,'ELGC · 16 mm lead','Fiber · sheet metal',
        'A pair of 500 mm Festo ball screw axes carries a 1000 mm transverse axis over a replaceable slat cassette.',
        'Reserve space for a certified enclosed commercial sheet metal cutter and check its mechanical travel against fixtures.',
        'Follow each input through its direct coupling, screw and captive nut. Both Y slides move one bridge. The head height is fixed in this study. '
        'Travel uses the full nominal strokes. Allow homing and stopping margins before assigning usable limits. Validate loads, speed, debris protection '
        'and service clearances with the integrator. Internal bearing, nut and coupling profiles are schematic.',
        ['fiber laser','metal cutting','волоконний лазер','метал','sheet cutting','ball screw','Festo ELGC'])
    slides(c,1000,-250,250)
    cabinet(c,'fiber',1740,1120,530,150)
    c.box('Debris tray',(-550,-397,6),(1100,600,40),BODY)
    c.cut('Debris tray',(-542,-389,11),(1084,584,36))
    c.cut('Debris tray',(-447,194,13),(324,10,29))
    c.stock('laser-fiber-tray','Slat cassette pan','OEM debris tray · 1100 × 600 × 40 mm',
            'Specify the bed assembly with the supplier. Include edge rails and clips for the replaceable supports.',
            seat={'Support pitch':'50 mm','Center':'X 0 · Y −97 mm'},bodies=['Debris tray'])
    for i in range(22):
        c.box('Slat '+str(i+1),(-526+i*50,-397,46),(2,600,50),TRAY)
    c.stock('laser-fiber-slat','Sacrificial bed slat','OEM replaceable slat · 2 × 50 × 600 mm',
            'Use matched replacement slats across the cassette. The model shows the nominal contact envelope.',22,
            seat={'Length':'600 mm','Support spacing':'50 mm'},bodies=['Slat 1'])
    for side in (-1,1):
        tag='Left' if side<0 else 'Right'
        x=side*620
        name=tag+' sill'
        c.box(name,(x-60,-340,6),(120,720,120),POST)
        c.cut(name,(x-50,-341,16),(100,722,100))
        for dx,dy in product((-46.5,46.5),Y_MOUNTS):
            c.hole(name,(x+dx,dy,115),5,12)
        for dx,dy in product((-32,32),Y_MOUNTS):
            c.hole(name,(x+dx,dy,5),6.6,12)
            c.hole('Base pan',(x+dx,dy,-1),6.6,8)
        pair,_,_,_=screw_axis(c,tag,(x,0,126),'y',500)
    c.box('Bridge plate',(-680,-60,222),(1360,120,20),BRIGHT,'y')
    for side,dx,dy in product((-1,1),(-31.5,31.5),(-36.5,36.5)):
        xx=side*620+dx
        c.hole('Bridge plate',(xx,dy,221),6.6,22)
        c.hole('Bridge plate',(xx,dy,234),11,10)
    for x,y in product(X_MOUNTS,(-46.5,46.5)):
        c.hole('Bridge plate',(x,y,225),5,18)
    cross,kit,motor,clamps=screw_axis(c,'Cross',(0,0,242),'x',1000)
    tool(c,'fiber',0,338,104)
    c.stock('laser-fiber-sill','Portal support sill','Box section · 120 × 120 × 10 mm · 720 mm',
            'Finish both rail pads together. Tap the upper pattern M5 for the profile clamps. Drill the lower wall for cabinet anchorage.',2,
            seat={'Profile mounts':'6 × M5 on 93 × 245 mm grid','Anchors':'6 × Ø6.6 on 64 × 245 mm grid'},bodies=['Left sill'])
    c.stock('laser-fiber-bridge','Bridge backing plate','6061-T6 · 1360 × 120 × 20 mm',
            'Machine the two Y slide seats in one setup. Counterbore the retaining screws from above and tap the ten X profile mounting holes M5.',
            seat={'Saddles':'4 × Ø6.6 per end on 63 × 73 mm','Clamps':'93 × 245 mm grid'},bodies=['Bridge plate'])
    c.machined.update(['laser-fiber-sill','laser-fiber-bridge'])
    c.stock('laser-fiber-y-module','Festo 500 mm Y ball screw axis','Festo ELGC-BS-KF-80-500-16P',
            'Order two 8061502 axes. Both include the ball screw, spindle bearings, recirculating guide and slide. Coordinate the two external drives as a gantry.',2,
            specs={'Article':'8061502','Travel':'500 mm','Envelope':'698.5 × 80 × 96 mm','Lead':'16 mm'},seat=SLIDE,bodies=pair)
    c.stock('laser-fiber-x-module','Festo 1000 mm X ball screw axis','Festo ELGC-BS-KF-80-1000-16P',
            'Order 8061505 with integral screw, spindle bearings and recirculating guide. Support the full axis on the bridge plate.',
            specs={'Article':'8061505','Travel':'1000 mm','Envelope':'1198.5 × 80 × 96 mm','Lead':'16 mm'},seat=SLIDE,bodies=cross)
    c.stock('laser-fiber-kit','Festo direct motor mounting kit','Festo EAMM-A-T46-60P',
            'Order one 4824833 axial coupling kit per ELGC axis to match the unkeyed servo shaft.',3,
            specs={'Article':'4824833','Length':'47 mm'},seat={'Axis':'T46','Servo':'60P'},bodies=kit)
    c.stock('laser-fiber-motor','Festo 60P servo with multi-turn encoder','Festo EMMT-AS-60-S-LS-RM',
            'Specify the 5242197 short body with no brake or shaft key. Confirm controller, cables and torque requirements before purchase.',3,
            specs={'Article':'5242197','Length':'144.5 mm including shaft'},seat={'Flange':'62 × 62 mm · 4 × Ø4.3 on Ø70','Shaft':'Ø14 × 30 mm'},bodies=motor)
    c.stock('laser-fiber-clamp','Festo ELGC profile clamp pair','Festo EAHF-L2-45-P-S',
            'Provide eleven opposing pairs of blocks with the mounting screws. Use three pairs per Y profile and five on the X bridge. Confirm packaging units.',11,
            specs={'Article':'5184133','Pair envelope':'19 × 105.6 × 12.2 mm'},seat={'Tapped holes':'2 × M5 at 93 mm centers'},bodies=clamps)
    c.use('socket-head-cap','m6-25','Fasten each end of the bridge with four screws through the 12 mm remaining web. Insertion is 13 mm.',8)
    c.use('socket-head-cap','m6-16','Anchor the two sill lower walls to the tapped base pan. Confirm cabinet anchor hardware.',12)
    c.seat.update({'Portal centers':'1240 mm','Bed surface':'96 mm above pan datum','Bridge feet':'4 × Ø6.6 on 63 × 73 mm per end'})
    c.specs.update({'Guide':'Festo ELGC-BS-KF-80 · recirculating bearing','Ball screw':'16 mm/rev · direct coupling'})
    c.steps=['Confirm the enclosure, isolation of drive components and utility space with the machine supplier.',
             'Match both sills and register each Y profile with three pairs of EAHF clamps.',
             'Seat the bridge plate on the two slides. Fit the X profile with its five mounting pairs.',
             'Check the three servo and coupling envelopes. Inspect screw and nut travel with covers hidden.',
             'Verify clearance around the cassette and proposed clamps through the rectangular cycle.']
    return c


def designs():
    for make in (portal,moving_table,fiber):
        c=make()
        c.steps.extend(['Check the collector shelf pattern, continuous pickup opening and vertical cassette withdrawal space.',
                        'Confirm the independent controls ventilation and matched cooling package with the integrator.',
                        'Require supplier acceptance of the closed enclosure and complete extraction train before use.'])
        yield c
