"""Enclosed Cartesian FFF machines built around independent 2GT axes.

Mechanical integration examples. XY is independent, dual Y/Z motors are
electronically paired. Positions in mm. The deposition plane starts below the
nozzle. Material melt, wiring, belt flex and control electronics are omitted.
"""
from math import pi
from cell import Cell
from cell_tools import printhead

FRAME, BLACK, CYAN, SKY, SILVER = '#374859', '#243140', '#218e99', '#7798ac', '#c3cfda'
AMBER, BRASS, RED, BLUE = '#ea8834', '#c59846', '#b65338', '#33668c'
CENTER = -25


def part(c, label, name, sku, what, bodies, qty=1, *, made=False, seat=None):
    key='box3d-'+label
    if made:c.machined.add(key)
    else:c.orders[key]=sku
    c.stock(key,name,sku,what,bodies=bodies,qty=qty,seat=seat)


def filament_station(c,r,h):
    """Fixed roof hardware. Only the reel and hub rotate. The line below
    the roof outlet needs a flexible service loop for the two moving axes."""
    lid=h+3
    y=CENTER+85
    z=lid+120
    # Secondary rails carry the spool load through the riser to the crown.
    for side,x in (('Left',-45),('Right',45)):
        c.box(side+' roof beam',(x-10,-r,h-20),(20,2*r,20),FRAME)
        stand=side+' reel stand'
        c.box(stand,(x-3,y-21,lid),(6,42,135),CYAN)
        c.join_box(stand,(x-10,y-48,lid),(20,96,5))
        c.hole(stand,(x-4,y,z),8.1,8,'X')
        for row in (y-37,y+37):
            c.hole(stand,(x,row,lid-1),5.5,7)
            c.hole('Roof',(x,row,h-1),5.5,5)
    part(c,'stand','Reel axle supports','6 mm web · 135 mm height',
         'Make two identical stands with 20 × 96 mm feet. Fasten through the lid into the roof beams and align the Ø8.1 axle holes.',
         ['Left reel stand'],2,made=True,seat={'Foot':'2 × Ø5.5 on 74 mm','Axle':'120 mm above lid'})
    c.cyl('Spool axle',(-52,y,z),8,104,SILVER,'X')
    part(c,'axle','Removable spool axle','Ø8 h6 × 104 mm steel',
         'Cut and deburr ground rod, then retain its ends in the supports with removable clips.',
         ['Spool axle'],made=True,seat={'Span':'84 mm between cheeks'})
    c.joint('reel','Filament reel','X',(0,y,z),[v*180/(pi*85) for v in c.joints['feed']['values']])
    c.couplings['reel']='hobA'
    # Two slip-in hub inserts. The bore shoulders locate the 608 bearings.
    for side,sign in (('Left',-1),('Right',1)):
        X=lambda a,b:min(sign*a,sign*b)
        hub=side+' spool bush'
        c.ring(hub,(X(20,32.8),y,z),53.5,14,12.8,SKY,'X','reel')
        c.join_cyl(hub,(X(32.8,35),y,z),65,2.2,'X')
        c.hole(hub,(X(28,36),y,z),22,8,'X')
        c.ring(side+' 608 outer',(X(28,35),y,z),22,12.1,7,FRAME,'X','reel')
        c.ring(side+' 608 inner',(X(28,35),y,z),12,8,7,SILVER,'X')
        c.ring(side+' axle sleeve',(X(35,42),y,z),11,8.1,7,BRASS,'X')
        disc=side+' spool cheek'
        c.ring(disc,(X(29.8,32.8),y,z),200,55,3,'#a37a54','X','reel')
        c.hole(disc,(X(29,34),y,z+90),8,5,'X')
    c.ring('Spool core',(-29.8,y,z),90,55,59.6,'#a37a54','X','reel')
    c.ring('Filament winding',(-29.8,y,z),168.25,90,59.6,AMBER,'X','reel')
    c.cyl('Reel tangent',(0,CENTER,lid+58.1),1.75,61.9,AMBER)
    c.use('shielded-ball-bearing','608zz','Press the outer races in the removable bushes. Space the inner races off the stands.',2)
    c.orders['shielded-ball-bearing','608zz']='SKF 608-2Z · 8 × 22 × 7 mm'
    part(c,'reel-bush','Reel bore adapter with inner spacer','POM · Ø65 flange · Ø22 bearing seat',
         'Machine an insert and 7 mm spacer per side. Fit or shim the spigot to the measured cardboard core. Adjust spacer length to actual reel width.',
         ['Left spool bush','Left axle sleeve'],2,made=True,seat={'Pilot':'Ø53.5 × 12.8 mm','Bearing':'Ø22 × 7 mm'})
    c.orders['polymer-feedstock']='Polymaker PolyLite PETG · Ø1.75 mm · 1 kg cardboard spool'
    # Upright sensor in a removable saddle. The bore and connector are a
    # routing allowance, measured from the feed centreline.
    c.box('Runout cradle',(-19,CENTER-17,lid),(38,34,5),SKY)
    c.hole('Runout cradle',(0,CENTER,lid-1),4.2,7)
    for x in (-19,15.3):c.join_box('Runout cradle',(x,CENTER-12,lid+4),(3.7,24,25))
    c.box('SFS V2',(-15.15,CENTER-13.65,lid+5),(30.3,27.3,53.1),BLACK)
    c.hole('SFS V2',(0,CENTER,lid+4),2.1,56)
    c.hole('SFS V2',(0,CENTER,lid+4),4,6)
    c.ring('Roof guide',(0,CENTER,lid-30),4,2,40,SILVER)
    c.use('ptfe-guide','s40-4-2','Feed the short guide into the sensor outlet. Leave working room for the flexible strand below.')
    part(c,'sensor','Filament runout and motion sensor','BIGTREETECH SFS V2.0',
         'Feed Ø1.75 mm filament down from the reel into the sensor. Match the connector exit and tube insertion depth on the physical unit. '
         'Use its presence and motion signals to pause on runout or blocked feed.',
         ['SFS V2'],seat={'Envelope':'53.1 × 30.3 × 27.3 mm','Mount':'Outside chamber, bore over roof opening'})
    part(c,'sensor-saddle','Runout sensor retaining clip','38 × 34 mm snap cradle',
         'Print the saddle with resilient cheeks. Bond its foot to the roof over the feed opening. Check retention and provide cable relief.',
         ['Runout cradle'],made=True,seat={'Guide':'Ø4.2 through centre'})


def ventilation(c,r,h):
    """The rear extraction fan is on the outside face of the cabinet.
    The fan bundled with the printhead travels with the extruder."""
    z=h-185
    y=r+23
    c.hole('Rear skin',(0,y-4,z),74,5,'Y')
    # Supply slots in the lower front portion of the opposite wall.
    for i in range(7):
        c.cut('Port skin',(-r-24,-r+36,45+12*i),(5,104,7))
    c.box('Exhaust guard',(-40,y-5,z-40),(80,2,80),FRAME)
    for i in range(8):
        c.cut('Exhaust guard',(-30,y-6,z-34.75+9*i),(60,4,6.5))
    c.box('Exhaust frame',(-40,y,z-40),(80,25,80),BLACK)
    c.hole('Exhaust frame',(0,y-1,z),74,27,'Y')
    c.join_box('Exhaust frame',(-38,y,z-2),(76,2,4))
    c.box('Exhaust flange',(-40,y+25,z-40),(80,3,80),SKY)
    c.join_cyl('Exhaust flange',(0,y+28,z),75,40,'Y')
    c.hole('Exhaust flange',(0,y+24,z),71,45,'Y')
    for dx in (-35.75,35.75):
        for dz in (-35.75,35.75):
            for body in ('Exhaust guard','Rear skin','Exhaust frame','Exhaust flange'):
                c.hole(body,(dx,y-6,z+dz),4.5,35,'Y')
            bolt='Fan screw '+str(dx)+' '+str(dz)
            c.cyl(bolt,(dx,y-5,z+dz),4,40,SILVER,'Y')
            c.join_cyl(bolt,(dx,y-9,z+dz),7,4,'Y')
            c.hole(bolt,(dx,y-10,z+dz),3,3,'Y')
    part(c,'exhaust-bolt','Exhaust stack screw · M4 × 40','Würth 0083440 · ISO 4762 M4 × 40',
         'Fit from inside the chamber and lock at the flange. The socket and shank are simplified.',
         [bolt],4,seat={'Grip stack':'2 mm grille + 3 mm panel + 25 mm fan + 3 mm flange'})
    c.use('fan-slat-grille','s80-71p5-4p5-74-2-2p5','Guard the fan from inside the chamber. Match the 71.5 mm hole spacing.')
    c.joint('vent','Extract fan','Y',(0,y,z),[0,0,90,180,270,360,450,540,630,720,720])
    c.cyl('Exhaust hub',(0,y+2,z),30,21,FRAME,'Y','vent')
    # The blade sweep and hub are deliberately simplified. Clearance to
    # the duct and frame is maintained at every angular position.
    for i in range(7):
        c.join_box('Exhaust hub',(13,y+6,z-5),(22,12,10))
        if i<6:c.rotate('Exhaust hub',360/7,'Y',(0,y,z))
    fan='s80-71p5-4p5-74-25-1p85-3p7-0'
    c.use('axial-fan',fan,'Install blowing out through the rear panel. The motion study illustrates rotation only. Validate airflow with the actual duct attached.')
    c.orders['axial-fan',fan]='SUNON PF80252V2-1000U-A99 · 24 V'
    c.use('fan-duct-flange','s80-71p5-4p5-71-3-75-40',
          'Attach a short Ø75 mm extraction duct to the spigot. Fit four M4 × 40 through-bolts on the 71.5 mm square. '
          'Connect to suitable external extraction. A chamber fan alone does not filter fumes.')
    c.covers.extend(['Exhaust flange','Exhaust guard','Head cooling frame','Head cooling rotor'])
    # Direct-drive 40 × 10 fan included in the Hemera kit. Keep the lower
    # edge above the tip and expose the fin stack on the front.
    c.box('Head cooling frame',(-20,CENTER-20,h-135),(40,10,40),BLACK,'x')
    c.hole('Head cooling frame',(0,CENTER-21,h-115),36,12,'Y')
    for x in (-16,16):
        for dz in (-16,16):
            c.hole('Head cooling frame',(x,CENTER-21,h-115+dz),3.4,12,'Y')
        c.hole('Drive housing',(x,CENTER-11,h-99),3,6,'Y')
    c.cyl('Head cooling rotor',(0,CENTER-19,h-115),14,8,FRAME,'Y','x')
    c.join_box('Head cooling rotor',(-16,CENTER-16,h-117),(32,2,4))
    c.join_box('Head cooling rotor',(-2,CENTER-16,h-131),(4,2,32))
    c.join_box('Head cooling frame',(-19,CENTER-11,h-116),(38,1,2))
    c.screws('m3-12',2,'Fix the upper two ears of the bundled 40 mm fan to the drive housing.')


def cabinet(c, r, h, rise):
    w=r*2
    outer=w+40
    for x,side in ((-r-20,'Port'),(r,'Starboard')):
        for z,name in ((0,'base'),(h-126,'ledge'),(h-20,'crown')):
            c.box(side+' '+name,(x,-r,z),(20,w,20),FRAME)
        for y,end in ((-r-20,'front'),(r,'back')):
            c.box(side+' '+end+' post',(x,y,0),(20,20,h),FRAME)
            c.cyl(side+' '+end+' pad',(x+10,y+10,-6.5),12.7,3.5,BLACK)
    for y,side in ((-r-20,'Front'),(r,'Back')):
        for z,name in ((0,'base'),(h-20,'crown')):
            c.box(side+' '+name,(-r,y,z),(w,20,20),FRAME)
    if h==w:
        c.use('profile-2020',f's{w}','Four full posts, eight rails, two lid supports and two ledges at Z '+str(h-126)+' mm.',14)
    else:
        c.use('profile-2020',f's{w}','Eight frame rails, two lid supports and two gantry ledges at Z '+str(h-126)+' mm.',10)
        c.use('profile-2020',f's{h}','Use full-height posts between floor and roof.',4)
    c.use('profile-gusset','s20-18-3-2-13-5p5','One per rail end. Install the ledge brackets outboard or beneath the ledges.',20)
    c.use('adhesive-foot','s12p7-3p5-0p15','Fit below the corner posts.',4)
    next(row for row in c.purchases if row['item']=='profile-2020' and row['variant']==f's{w}')['quantity']+=2
    c.box('Floor',(-r-20,-r-20,-3),(outer,outer,3),BLACK)
    c.box('Roof',(-r-20,-r-20,h+rise),(outer,outer,3),SKY)
    c.box('Feed canopy',(-r-20,-r-20,h),(outer,outer,rise),SKY)
    c.cut('Feed canopy',(-r,-r,h-1),(w,w,rise+2))
    part(c,f'canopy-{w}',f'{rise} mm filament service riser',f'20 mm framed panels · {outer} mm square',
         'Build the square riser on the crown. Through-fasten the two lid support beams at 90 mm centres before attaching the lid. '
         'The overhead space keeps the guide clear of the moving bridge.',
         ['Feed canopy'],made=True,seat={'Clear opening':f'{w} mm square','Height':f'{rise} mm'})
    c.hole('Roof',(0,CENTER,h+rise-1),10,5)
    c.box('Rear skin',(-r-20,r+20,0),(outer,3,h),SKY)
    c.hole('Rear skin',(0,r+19,42),20,5,'Y')
    for x,side in ((-r-23,'Port'),(r+20,'Starboard')):
        c.box(side+' skin',(x,-r-20,0),(3,outer,h),SKY)
    c.covers=['Roof','Port skin','Starboard skin','Rear skin']
    part(c,f'skins-{w}',f'{outer} mm printer cabinet skins',
         f'3 mm sheet set · {outer} mm square cap',
         f'Cut three {outer} × {h} side and rear sheets and two {outer} mm squares. '
         'Bore the top feed and the rear loom passage. Fit grommets and leave cable slack for the full stroke.',
         ['Floor',*c.covers],made=True,seat={'Top feed':'Ø10 mm, 25 mm forward of centre','Rear exit':'Ø20 at Z42 mm'})
    c.covers.append('Feed canopy')
    c.box('Control pack',(-105,r+23,20),(210,70,180),FRAME)
    for i in range(5):
        c.cut('Control pack',(-85,r+89,54+9*i),(70,6,4))
    c.hole('Control pack',(0,r+22,42),20,13,'Y')
    part(c,'control','Octopus V1.1 controller and six drivers','BIGTREETECH Octopus V1.1 F446 + 6 × TMC2209',
         'Select the six-driver bundle for X, Y1, Y2, Z1, Z2 and E. The CAD box reserves space for a ventilated enclosure. '
         'Source the 24 V supply, cooling, endstops, harness and protected heater control separately.',
         ['Control pack'],seat={'Enclosure allowance':'210 × 70 × 180 mm','Harness':'Rear port, Ø20 mm'})
    # A single leaf on the compact frame, two independent service doors on the wide one.
    count=2 if w>400 else 1
    panel=r-3 if count==2 else w-4
    for side in range(count):
        sign=1 if side==0 else -1
        name='Left' if side==0 else 'Right'
        key='door'+str(side)
        hinge=(-sign*r,-r-28,0)
        c.joint(key,name+' service door','Z',hinge,[sign*v for v in (0,72,72,72,72,72,72,72,72,72,0)])
        x=-sign*r
        X=lambda u:x+sign*u
        plane=-r-20
        glass=name+' window'
        c.box(glass,(min(X(2),X(2+panel)),plane-4.5,3),(panel,4,h-6),SKY,key)
        leaf=[glass]
        for z in (70,h-70):
            tag=name+' '+str(z)
            # Condensed hinge knuckles. The spacer brings the fixed leaf
            # flush with the clear panel. The pin is fixed on the post.
            c.box(tag+' spacer',(min(X(-18),X(-4)),plane-4.5,z-20),(14,4.5,40),SILVER)
            c.box(tag+' fixed leaf',(min(X(-18),X(-3)),plane-5.9,z-20),(15,1.4,40),BLACK)
            c.cyl(tag+' pin',(x,plane-8,z-20),4,40,SILVER)
            moving=tag+' hinge'
            c.ring(moving,(x,plane-8,z-13.8),7,4.15,27.6,FRAME,group=key)
            c.join_box(moving,(min(X(1.5),X(18)),plane-5.9,z-20),(16.5,1.4,40))
            for end in (z-20,z+14):
                fixed=tag+' fixed leaf'
                c.join_box(fixed,(min(X(-4),X(-1.5)),plane-5.9,end),(2.5,1.4,6))
                c.join_cyl(fixed,(x,plane-8,end),7,6)
                c.hole(fixed,(x,plane-8,end-1),4,8)
                # Clear both fixed knuckles behind the moving leaf.
                c.hole(moving,(x,plane-8,end-.1),7.2,6.2)
            leaf.append(moving)
            for dz in (-12.5,12.5):
                for b,u in ((moving,12),(glass,12),(tag+' fixed leaf',-12),(tag+' spacer',-12)):
                    c.hole(b,(X(u),plane-7,z+dz),4.5,9,'Y')
        u=panel-25
        for z in (h/2-48,h/2+48):
            label=name+' grip stud '+str(z)
            c.cyl(label,(X(u),plane-33.5,z),17.5,29,FRAME,'Y',key)
            c.hole(glass,(X(u),plane-6,z),5.5,8,'Y')
            leaf.append(label)
        label=name+' handle'
        c.cyl(label,(X(u),plane-33.5,h/2-48),14,96,BLACK,group=key)
        # Relieve the studs so the curved handle seats on the two pillars.
        for b in leaf[-2:]: c.hole(b,(X(u),plane-33.5,h/2-50),14.1,100)
        leaf.append(label)
        for body in leaf:c.rotate(body,-72*sign,'Z',hinge)
        if side==0:
            part(c,f'window-{w}',f'{panel} mm enclosure door',f'4 mm clear PC · {panel} × {h-6} mm',
                 'Cut the polycarbonate panel using the hinge edge as datum. Use washers on both faces. Mirror the second door on the wide cabinet.',
                 [glass],count,made=True,seat={'Hinge holes':'Ø4.5 on 25 mm, 10 mm in from edge','Grip':'2 × Ø5.5 on 96 mm'})
            part(c,'shim','Hinge packer','Aluminium · 14 × 40 × 4.5 mm',
                 'Fit one packer at each fixed hinge leaf.',[name+' 70 spacer'],count*2,made=True)
        c.covers.extend(leaf)
    c.use('butt-hinge','s40-36-1p4-7-3p5-4p5-24-25','Fit pins on Z at the opening edge, 8 mm forward of the posts.',count*2)
    c.use('bridge-handle','s96-36-14-5-12','Fit at mid-height with two M5 screws.',count)
    c.screws('m5-16',4,'Clamp each reel stand through the roof into the 2020 crossbars.')
    c.screws('m5-10',40+2*count,'Two per angle bracket and two per handle. Adjust engagement to the extrusion and panel.')
    c.use('hammer-nut','s5-6-10p4-0p9-6p5-3p1-1p4','M5 nuts for the frame angles and reel stands.',44)
    c.use('hammer-nut','s4-6-10p4-0p9-6p5-3p1-1p4','Hinge packers and skin screws. Reserve eight nuts in the ledges for the beam supports.',4*count+48)
    c.screws('m4-12',4*count+40,'Two per fixed hinge leaf and eight screws per cabinet skin. Fit washers under the skin screws.')
    c.screws('m4-16',4*count,'Two per moving hinge leaf through the window with washers and locknuts.')
    c.use('nylon-lock-nut','m4','Capture the window screws without crushing the clear panels. Use four more at the exhaust flange.',4*count+4)
    c.use('flat-washer','m4','Two per moving hinge screw with one washer under every skin screw.',8*count+40)


def guide(c,name,point,dims,start,length,carriage,axis,parent,group,axis_sign=1):
    """MGNR12R with one MGN12H, local coordinates along travel, across, normal."""
    def block(body,u,v,t,du,dv,dt,color,g):
        p=point(u,v,t if axis_sign>0 else t+dt)
        c.box(body,p,dims(du,dv,dt),color,g)
    def drill(body,d,u,v,t,depth):
        c.hole(body,point(u,v,t if axis_sign>0 else t+depth),d,depth,axis)

    rail=name+' MGNR12R'
    block(rail,start,-6,0,length,12,8,SILVER,parent)
    for i in range(length//25):
        u=start+12.5+25*i
        drill(rail,3.5,u,0,-1,10)
        drill(rail,6,u,0,3.5,5.5)
    blockname=name+' MGN12H'
    block(blockname,carriage-22.7,-13.5,3,45.4,27,10,BLUE,group)
    c.cut(blockname,point(carriage-23,-6.1,2 if axis_sign>0 else 8.1),dims(46,12.2,6.1))
    for a in (-10,10):
        for b in (-10,10):drill(blockname,3,carriage+a,b,9.5,4.5)
    code='rail-'+str(length)
    if 'box3d-'+code in c.stock_items:
        next(p for p in c.purchases if p['item']=='box3d-'+code)['quantity']+=1
    else:
        part(c,code,f'MGNR12R linear rail · {length} mm',f'HIWIN MGNR12R · {length} mm',
             'Order the rail cut symmetrically. Fit one MGN12H block before removing the transport retainer.',
             [rail],seat={'Pitch':'25 mm, 12.5 mm from ends','Counterbores':'Ø6 × 4.5 over Ø3.5 mm'})
    if 'box3d-block' not in c.stock_items:
        part(c,'block','MGN12H long guide carriage','HIWIN MGN12H',
             'Fit one long carriage per rail. Order three for the belt axes and two per Z column.',
             [blockname],7,seat={'Assembled height':'13 mm','Mount':'4 × M3 on 20 mm square, 3.5 mm deep'})
    c.screws('m3-8',length//25,'Fix all MGNR12R rail holes to the tapped seats.')
    c.screws('m3-6',4,'Attach each saddle with 3 mm of screw engagement in the MGN12H.')


def belt_module(c,tag,axis,at,r,h,drive,tail,parent,group):
    """Machined channel carrying a rail and an open, clamped 2GT belt."""
    z=h-126 if axis=='Y' else h-81
    point=lambda u,v,t:(u,v+at,t+z) if axis=='X' else (v+at,u,t+z)
    dims=lambda u,v,t:(u,v,t) if axis=='X' else (v,u,t)
    k=33 if axis=='Y' else 0
    a=r-(59 if axis=='Y' else 68)
    def box(label,coord,size,color,part=parent):
        name=tag+' '+label
        c.box(name,point(*coord),dims(*size),color,part)
        return name
    beam=box('axis',(-r,-25,0),(2*r,50,23),FRAME)
    c.cut(beam,point(a-18,-28,-1),dims(36,37,11))
    c.hole(beam,point(a,-9,9),22.4,15)
    motor=box('14HS11-1004S',(a-17.6,-26.6,-18),(35.2,35.2,28),BLACK)
    c.join_cyl(motor,point(a,-9,10),22,2)
    c.hole(motor,point(a,-9,9),5.2,4)
    for u in (a-13,a+13):
        for v in (-22,4):
            c.hole(motor,point(u,v,6),3,5)
            c.hole(beam,point(u,v,9),3.4,15)
            c.hole(beam,point(u,v,15),5.8,9)
    c.screws('m3-8',4,'Seat NEMA 14 motors in the bottom pockets before mounting the belt.')
    # Bridge mounts align with the left saddle, offset for motor clearance.
    if axis=='X':
        for center in (-r+28,r-25):
            for u in (center-10,center+10):
                for v in (-10,10):
                    c.hole(beam,point(u,v,-1),3.4,25)
                    c.hole(beam,point(u,v,6),6.5,18)
        c.screws('m3-12',8,'Use the recessed holes in each end of the X slide to fit the Y saddles.')
    else:
        sign=1 if at>0 else -1
        for u,end in ((-r+30,'front'),(r-30,'back')):
            plate=tag+' '+end+' ledge plate'
            c.box(plate,(r-48 if sign>0 else -r-20,u-10,z-5),(68,20,5),CYAN)
            for v in (-15,15):
                c.hole(beam,point(u,v,-1),4,12)
                c.hole(plate,point(u,v,-6),4.5,7)
            for dy in (-6,6):c.hole(plate,(sign*(r+10),u+dy,z-6),4.5,7)
        if tag=='Starboard':
            part(c,'ledge-plates','Y beam mounting plates','EN AW-6082 T6 · 68 × 20 × 5 mm pair',
                 'Cut a left and right plate for each end. The left motor needs 3 mm extra side clearance. '
                 'Locate the wide pair of holes against the beam and the close pair against the profile slot.',
                 ['Port front ledge plate','Starboard front ledge plate'],2,made=True)
            c.screws('m4-12',16,'Each ledge plate takes two screws in the beam and two in the slot nuts.')
    if tag!='Starboard':
        part(c,f'beam-{axis.lower()}-{2*r}',f'{axis} printer beam · {2*r} mm',
             f'EN AW-6082 T6 · {2*r} × 50 × 23 mm',
             'Mill the lower stepper pocket and top register. Drill the rail seat at 25 mm pitch and tap M3. '
             'Use the end holes to attach the bridge.' if axis=='X' else
             'Mill the motor recess and register. Tap M3 for the rail and M4 below for the two mounting angles.',
             [beam],1 if axis=='X' else 2,made=True)
    length=2*r-100
    for i in range(length//25):
        c.hole(beam,point(-length/2+12.5+25*i,13.5,17),3,7)
    guide(c,tag,lambda u,v,t:point(u,v+13.5,t+23),dims,-length/2,length,k,'Z',parent,group)
    top=box('saddle',(k-24,-24,36),(48,51,9),AMBER,group)
    for u in (k-10,k+10):
        for v in (-10,10):c.hole(top,point(u,v,37),3,9)
        for v in (3.5,23.5):
            c.hole(top,point(u,v,35),3.4,11)
            c.hole(top,point(u,v,39),6,7)
    belt=[]
    for v in (-15.365,-2.635):
        belt.append(box('belt '+str(v),(-a,v-.55,25),(2*a,1.1,6),BLACK))
    clamp=box('clamp',(k-8,-10,24),(16,10,12),BRASS,group)
    c.cut(clamp,point(k-9,-3.2,23),dims(18,1.13,8.5))
    for u in (k-5,k+5):
        c.hole(clamp,point(u,-6.5,28),3,9)
        c.hole(top,point(u,-6.5,35),3.4,11)
        c.hole(top,point(u,-6.5,41),6,5)
    c.screws('m3-12',2,'Secure both ends of the open belt in the keyed clamp.')
    for u,key,kind in ((a,drive,'drive'),(-a,tail,'idler')):
        center=point(u,-9,24)
        c.joint(key,tag+' '+kind,'Z' if axis=='Y' else (0,0,-1),center,
                [v*9 for v in c.joints[group]['values']],parent=parent)
        wheel=tag+' '+kind+' pulley'
        c.cyl(wheel,point(u,-9,24.5),11.5,7,BRASS,group=key)
        for t in (23,31.5):c.join_cyl(wheel,point(u,-9,t),16,1.5)
        c.hole(wheel,point(u+6.7,-9,31),1,3)
        if u>0:
            c.join_cyl(wheel,point(u,-9,17),16,6)
            c.hole(wheel,point(u,-9,16),5.04,18)
            c.hole(wheel,point(u,-18,20),3,8,'X' if axis=='Y' else 'Y')
            shaft=tag+' drive shaft'
            c.cyl(shaft,point(u,-9,10),5,24,SILVER,group=key)
            c.cut(shaft,point(u-3,-12,19),dims(6,1,16))
        else:
            c.hole(wheel,point(u,-9,22),9,12)
            race=tag+' idler bearings'
            c.ring(race,point(u,-9,23.2),9,3.02,9.6,SILVER,group=parent)
            c.hole(beam,point(u,-9,12),3,12)
            c.cyl(tag+' idler pin',point(u,-9,13),3,20,SILVER,group=parent)
        curve=tag+' '+kind+' return'
        c.ring(curve,point(u,-9,25),13.83,11.63,6,BLACK,group=parent)
        c.cut(curve,point(u-8 if u>0 else u,-17,24),dims(8,16,8))
        belt.append(curve)
        if tag=='Port':
            if u>0:
                part(c,'pulley','2GT 20T drive pulley · Ø5','RobotDigg GT2-20T-5B-6',
                     'Set the centre of each 6 mm belt 18 mm from the motor face. Tighten on the shaft flat.',
                     [wheel],3,seat={'Bore':'5 mm','Pitch travel':'40 mm per turn'})
            else:
                part(c,'idler','2GT 20T toothed idler · Ø3','RobotDigg IP2GT-20T3B-7-T',
                     'Buy the version supplied with bearings. Secure the inner races on the 3 mm pin and shim to centre the belt. '
                     'The bearing insert is represented by a single sleeve.',
                     [wheel,race],3,seat={'Pin':'Ø3 mm','Belt':'2GT · 6 mm'})
    if tag=='Port':
        c.use('nema14-stepper','s35p2-28-26-22-2-4-5-24-15-0p5-0','One motor per beam. Home the two Y motors separately before synchronizing them.',3)
        c.orders['nema14-stepper']='STEPPERONLINE 14HS11-1004S'
        c.screws('m3-20',3,'Fit a smooth shank and inner race spacers through the idler bearings.')
        part(c,'saddle','Bridge saddle and belt clamp','48 × 51 × 9 mm plate · 16 mm jaw',
             'Recess the carriage screws and clamp both ends of the open belt below the saddle. '
             'Match the final jaw profile and screw size to the belt teeth.',[top,clamp],3,made=True)
        raw=700 if r==200 else 1100
        part(c,f'belt-{2*r}',f'Gates 2GT belt · {raw} mm cut','Gates LL2MR06',
             f'Cut three {raw} mm blanks from open stock. Allow for clamping and trim after tensioning. '
             f'Pitch paths are {4*a+40} mm on Y and {4*(r-68)+40} mm on X. The diagram shows the Y loop.',
             belt,3,seat={'Width':'6 mm','Pitch':'2 mm','Stock cut':f'{raw} mm each'})
        c.orders[f'box3d-belt-{2*r}']=f'Gates LL2MR06 · {raw} mm'

def feeder(c,h,travel):
    # Invert the existing direct-drive kit so its motor points toward the X
    # carriage, preserving the infeed axis and handedness of both hobs.
    for key,side in (('hobA',1),('hobB',-1)):
        c.joint(key,'Drive hob' if side==1 else 'Pinch hob','Y',(side*4.75,CENTER,h-91),
                [-side*d*180/(pi*3.875) for d in travel],parent='x')
    c.joint('feed','Filament feed',(0,0,-1),(0,CENTER,h-70),travel,'slider','x')
    c.couplings.update(hobB='hobA',feed='hobA')
    for body,p in printhead().parts.items():
        c.parts[body]=p
        p['group']=dict(base='x',left='hobA',right='hobB',feed='feed')[p['group']]
        c.rotate(body,180,'Y')
        c._edit(body,'move',translate=(0,CENTER,h-70))
    c.covers.append('Drive housing')
    c.use('hemera-xs-kit','default','Use the 24 V direct drive kit with fan, nozzle and M3 slot hardware.')
    c.orders['hemera-xs-kit']='E3D Revo Hemera XS · 24 V · 1.75 mm · 0.4 mm'
    c.use('polymer-feedstock','default','Use a 1 kg reel above the sensor. Allow a slack service loop under the roof. Only the tangent and the short feed through the hobs are drawn.')
    mount='Printhead mount'
    c.box(mount,(-20,6,h-107),(40,2,74),CYAN,'x')
    c.join_box(mount,(-20,6,h-36),(40,45,3))
    for x in (-10,10):
        for y in (23,43):c.hole(mount,(x,y,h-37),3.4,6)
    for x in (-15,15):
        for z in (h-79,h-99):c.hole(mount,(x,5,z),3.4,4,'Y')
    part(c,'mount','Direct drive saddle bracket','40 mm wide · 2 and 3 mm walls',
         'Machine an angle adapter. Match the two slot centres to the motor before drilling. '
         'Fix the motor first, then lower the assembly over the slide.',
         [mount],made=True,seat={'Top':'4 × Ø3.4 on 20 mm square','Front':'4 × Ø3.4 on 30 × 20 mm rectangle'})
    c.screws('m3-8',4,'Attach the adapter to the X saddle. Use the extrusion kit screws in the two slots.')


def bed(c,r,h,size,travel):
    """The two T8 screws have turned journals at the floating ends. Four
    MGN blocks constrain the cradle while the brass nuts carry the feed."""
    top=h-139.3
    length=h-200
    c.joint('z','Descending table',(0,0,-1),(0,CENTER,top),travel,'slider')
    for sign,side,key in ((-1,'Port','motor_z'),(1,'Starboard','twin_z')):
        x=sign*(r-35)
        edge=sign*r
        X=lambda lo,hi:min(edge-sign*lo,edge-sign*hi)
        c.joint(key,side+' Z screw','Z',(x,CENTER,65),[v*45 for v in travel])
        column=side+' column'
        c.box(column,(X(0,8),CENTER-52,0),(8,104,h-126),FRAME)
        mount=side+' motor mount'
        c.box(mount,(X(8,60),CENTER-25,39),(52,50,5),SKY)
        c.hole(mount,(x,CENTER,38),22.4,7)
        motor=side+' 17HS15-1504S1'
        c.box(motor,(x-21.15,CENTER-21.15,0),(42.3,42.3,39),BLACK)
        c.join_cyl(motor,(x,CENTER,39),22,2)
        c.hole(motor,(x,CENTER,38),5.2,4)
        for ux in (-15.5,15.5):
            for v in (-15.5,15.5):
                c.hole(motor,(x+ux,CENTER+v,34.5),3,5)
                c.hole(mount,(x+ux,CENTER+v,38),3.4,7)
        shaft=side+' motor shaft'
        c.cyl(shaft,(x,CENTER,39),5,24,SILVER,group=key)
        c.cut(shaft,(x-3,CENTER-3,48),(6,1,16))
        coupling=side+' T1281'
        c.ring(coupling,(x,CENTER,51),19,5.05,25,SKY,group=key)
        c.hole(coupling,(x,CENTER,64),8.05,13)
        for z in (55,72):
            c.hole(coupling,(x,CENTER-11,z),3,10,'Y')
        for i in range(6):
            c.cut(coupling,(x-10 if i%2 else x-6,CENTER-10,59+i*1.6),(16,20,.6))
        screw=side+' T8'
        c.cyl(screw,(x,CENTER,65),8,length-8,SILVER,group=key)
        c.join_cyl(screw,(x,CENTER,65+length-8),6,8)
        c.hole(screw,(x+1.5,CENTER,65+length-2),1.4,3)
        seat=side+' floating seat'
        c.box(seat,(X(8,50),CENTER-15,55+length),(42,30,10),SKY)
        c.hole(seat,(x,CENTER,54+length),12,12)
        c.hole(seat,(x,CENTER,58+length),19,8)
        c.ring(side+' 626 outer',(x,CENTER,58+length),19,10,6,FRAME)
        c.ring(side+' 626 inner',(x,CENTER,58+length),9.9,6,6,SILVER,group=key)
        for block,z,y in ((seat,60+length,10),(mount,41.5,20)):
            for dy in (-y,y):
                c.hole(column,(X(-1,9),CENTER+dy,z),3.4,10,'X')
                c.hole(block,(X(7,16),CENTER+dy,z),3,9,'X')
        plate=side+' lift block'
        c.box(plate,(X(21,60),CENTER-49,top-57),(39,98,42),CYAN,'z')
        # Keep the lower part of the bore clear of the coupling at full stroke.
        c.hole(plate,(x,CENTER,top-58),22,27)
        c.hole(plate,(x,CENTER,top-32),10.5,18)
        c.hole(plate,(x,CENTER,top-18.5),22.2,4)
        nut=side+' T8 flange nut'
        c.ring(nut,(x,CENTER,top-30),10.2,8.1,15,BRASS,group='z')
        c.join_cyl(nut,(x,CENTER,top-18.5),22,3.5)
        c.hole(nut,(x,CENTER,top-31),8.1,17)
        for dx,dy in ((8,0),(-8,0),(0,8),(0,-8)):
            c.hole(nut,(x+dx,CENTER+dy,top-19),3.5,5)
            c.hole(plate,(x+dx,CENTER+dy,top-27),3,9)
        for offset in (-16,16):c.hole(plate,(sign*(r-54),CENTER+offset,top-29),4,15)
        for dy in (-35,35):
            point=lambda u,v,t:(edge-sign*(8+t),CENTER+dy+v,u)
            guide(c,side+(' front' if dy<0 else ' rear'),point,lambda u,v,t:(t,v,u),
                  49,length,top-36,'X','base','z',-sign)
            for i in range(length//25):
                c.hole(column,(X(2,9),CENTER+dy,61.5+i*25),3,7,'X')
            for a in (-10,10):
                for b in (-10,10):
                    c.hole(plate,(X(20,61),CENTER+dy+a,top-36+b),3.4,41,'X')
                    c.hole(plate,(X(24,61),CENTER+dy+a,top-36+b),6,37,'X')
        if sign<0:
            part(c,f'lift-{size}',f'Tr8×8 lead screw and nut · {length} mm',
                 'JSumo JS20782' if length==300 else 'JSumo 18352',
                 'Buy the matched four-start screw and brass nut set. Turn an 8 mm long Ø6 journal at the top for the 626 inner race. '
                 'Gauge the supplied flange pattern before drilling the lift block. The screw thread is shown at its major diameter.',
                 [screw,nut],2,seat={'Lead':'8 mm/rev · 2 mm pitch','Nut template':'Ø22 flange · 4 × Ø3.5 on Ø16 mm PCD'})
            part(c,'z-motor','NEMA 17 lift stepper · 39 mm','STEPPERONLINE 17HS15-1504S1',
                 'Use the 24 mm shaft version. Keep a 2 mm gap between the motor shaft and the screw.',
                 [motor,shaft],2,seat={'Pilot':'Ø22 × 2 mm','Mount':'4 × M3 on 31 mm square','Shaft':'Ø5 × 24 mm'})
            part(c,'coupler','Flexible Z coupling · 5 to 8 mm','JSumo T1281',
                 'Clamp the Ø5 end on the motor flat and the Ø8 end to the threaded rod. The flexure cuts are schematic.',
                 [coupling],2,seat={'Envelope':'Ø19 × 25 mm','Bores':'5 and 8 mm'})
            part(c,f'column-{size}',f'Twin rail column · {length} mm guides',f'EN AW-6082 T6 · 104 × {h-126} × 8 mm',
                 'Tap both rows for the rail screws with a 70 mm gauge. Register the bottom on the floor plate and align the two columns parallel.',
                 [column],2,made=True)
            part(c,'cap','626 bearing support','EN AW-6082 T6 · 42 × 30 × 10 mm',
                 'Bore the bearing seat Ø19 × 7 mm above a Ø12 mm relief. Leave the top support axially floating.',
                 [seat],2,made=True)
            part(c,'foot','Z motor bracket','EN AW-6082 T6 · 52 × 50 × 5 mm',
                 'Bore for a 22 mm pilot. Fasten to the column through its side edge.',[mount],2,made=True)
            part(c,'slide','Twin MGN12H bed yoke','EN AW-6082 T6 · 39 × 98 × 42 mm',
                 'Counterbore from the inside face for the carriage screws. Face the upper pad after milling the nut pocket.',
                 [plate],2,made=True)
            c.use('shielded-ball-bearing','626zz','Fit the upper journals to the inner races without preloading the screw.',2)
            c.orders['shielded-ball-bearing']='SKF 626-2Z · 6 × 19 × 6 mm'
            c.screws('m3-8',8,'Secure the Z motor faces through their 5 mm plates.')
            c.screws('m3-12',8,'Attach the motor and bearing brackets from the rear of the columns.')
            c.screws('m3-10',8,'Fasten each brass nut to the upper pocket in the bed yoke.')
    bedsize=size+20
    half=bedsize/2
    support='Bed cradle'
    c.box(support,(-r+49,CENTER-half,top-15),(2*r-98,bedsize,5),CYAN,'z')
    # Relieve both flanks of the plate, retaining two 60 mm ears on the
    # centreline. Four spacers isolate the bed from its carrying plate.
    for side in (-1,1):
        for dy in (-16,16):
            c.hole(support,(side*(r-54),CENTER+dy,top-16),4.5,7)
        x=-r+48 if side<0 else half-6
        for y in (CENTER-half-1,CENTER+30):
            c.cut(support,(x,y,top-16),(r-48-half+6,half-29,7))
    c.cut(support,(-half+25,CENTER-half+25,top-16),(bedsize-50,bedsize-50,7))
    for dx in (-1,1):
        for dy in (-1,1):
            center=(dx*(half-13),CENTER+dy*(half-13),top-15)
            c.hole(support,(center[0],center[1],top-16),4.5,7)
            c.ring('Bed isolator '+str(dx)+' '+str(dy),(center[0],center[1],top-10),12,4.5,2,BLACK,group='z')
    part(c,f'cradle-{size}',f'{size} mm platform cradle',f'5 mm plate · {2*r-98} × {bedsize} mm',
         'Cut the centre and corner reliefs before surfacing the pads. Drill the heatbed pattern to suit the purchased stack. '
         'Bolt the ears down to the two lifts at equal heights.',
         [support],made=True,seat={'Lifts':f'4 × Ø4.5 on {2*r-108} × 32 mm','Bed':f'4 × Ø4.5 on {bedsize-26} mm square'})
    c.box('Heater plate',(-half,CENTER-half,top-8),(bedsize,bedsize,6),RED,'z')
    c.box('PEI sheet',(-half,CENTER-half,top-2),(bedsize,bedsize,2),FRAME,'z')
    for dx in (-1,1):
        for dy in (-1,1):
            c.hole('Heater plate',(dx*(half-13),CENTER+dy*(half-13),top-9),4,6)
    part(c,f'bed-{size}',f'{bedsize} mm magnetic bed plate',f'Cast tooling plate · {bedsize} × {bedsize} × 6 mm',
         'Machine the four blind taps in the aluminium plate. Fit insulating washers, a magnetic surface and a trimmed PEI spring sheet. '
         'Locate the separate heater centrally underneath and check its lead exit before bonding.',
         ['Heater plate','PEI sheet',*[b for b in c.parts if b.startswith('Bed isolator')]],made=True,
         seat={'Height':'10 mm over cradle','Mount':f'4 × M4 on {bedsize-26} mm square'})
    pad=150 if size==180 else 300
    heater='Keenovo 150-24-0-0-3M-150X150' if size==180 else 'Keenovo Standard Square · 300 × 300 mm · 220 V · 750 W'
    c.box('Silicone pad',(-pad/2,CENTER-pad/2,top-9.5),(pad,pad,1.5),BLACK,'z')
    part(c,f'pad-{pad}',f'{pad} mm silicone heater pad',heater,
         ('Select the 24 V 150 W pad.' if size==180 else
          'This mains heater requires independent, professionally installed power and protection. Never connect it directly to the 24 V controller.')+
         ' Check actual heater thickness, sensor, thermal cutoff and strain relief. The model only locates the pad.',
         ['Silicone pad'],seat={'Footprint':f'{pad} × {pad} mm','Nominal space':'1.5 mm, centred under plate'})
    c.screws('m4-10',8,'Four for the lift carriage pads and four for the bed bosses, fitted from below.')


def printer(size,r,h):
    small=size==180
    area=f'{size} × {size} × {size} mm'
    c=Cell('printer-enclosed-'+('mini' if small else 'large'),f'Enclosed Cartesian printer · {size} mm',
           'A cubic FDM printer with a travelling XY bridge, direct extrusion and a descending heated bed. '+
           ('A single door swings away from the small build plate.' if small else 'Two independently hinged doors expose the full build plate.'),
           'Print small sensor carriers and snap-fit covers in a compact cabinet.' if small else
           'Keep large parts stationary in XY when printing long ducts, enclosures and panel fixtures.',
           'Drive the bridge and port pulleys separately to position the nozzle. Paired Y slides and paired Z screws '
           'represent synchronized motors. Rotate one hob to turn its partner and advance the filament. '
           'The reel follows the opposed hobs and the rear fan can be turned independently. '
           'The dry cycle traces a perimeter, lowers the bed and resets. Door motion is independent. '
           'Belts show their paths. Screw threads, wiring, flexible guides and material deposition are omitted.',
           tags=['3D printer','3D принтер','закритий','котушка','витяжка','runout sensor','spool holder','filament feed','FDM','FFF','Cartesian','enclosed','2GT','T8','PEI','MGN12H','626-2Z'])
    c.machine=dict(area=area,drive='2GT · T8×8',application='Enclosed FDM')
    c.specs={'Print volume':area,'Frame':f'{2*r+40} × {2*r+40} × {h} mm','Belt travel':'40 mm/rev',
             'MGNR12R lengths':f'XY 3 × {2*r-100} mm · Z 4 × {h-200} mm','Guide blocks':'7 × MGN12H',
             'Bed travel':'8 mm/rev','Feed':'Ø1.75 mm filament · Ø0.4 mm nozzle','Doors':'One' if small else 'Two'}
    c.seat={'Initial nozzle gap':'0.30 mm','Table centre':'25 mm forward of frame centre',
            'X slide':'58 mm behind nozzle','Side drives':f'{2*r-53} mm centre spacing'}
    c.steps=[
        'Square the base and crown. Locate the ledges from the floor and check diagonals before fitting the skins.',
        'Fit each MGNR12R and MGN12H pair, then centre each belt on its 20T pulleys. Attach the two Y beams to the ledges with the paired support plates. Bolt the X beam onto the saddles.',
        'Fit the four Z guides before installing the bed yokes. Check the brass nut pattern, turn the upper journals and dry-fit the 626 bearings. Align the motors and clamp the couplings.',
        'Home each Y drive independently to square the bridge. Match both Z lift heights, install the cradle and bed, then tram the surface to the nozzle.',
        'Install the drive head and controls. Allow a free service loop to every moving cable and the filament guide.',
        'Check home sensors, individual motor directions, heater ratings and thermal protection. Dry-run the full travel cold before extrusion.',
    ]
    c.phases=['Close doors','Approach near corner','Trace front','Trace right','Trace back','Trace left',
              'Lower bed','Return filament','Raise bed','Open doors']
    c.couplings={}
    rise=120 if small else 190
    cabinet(c,r,h,rise)
    a=size/2
    c.joint('y','Y bridge','Y',(0,33,h-81),[0,0,-a,-a,a,a,-a,0,0,0,0],'slider')
    c.joint('x','X carriage','X',(0,33,h-36),[0,0,-a,a,a,-a,-a,0,0,0,0],'slider','y')
    belt_module(c,'Port','Y',-r+28,r,h,'motor_y','idler_y','base','y')
    belt_module(c,'Starboard','Y',r-25,r,h,'twin_y','faridler_y','base','y')
    belt_module(c,'Bridge','X',33,r,h,'motor_x','idler_x','y','x')
    feeder(c,h,[0,0,0,3,6,9,12,12,0,0,0])
    bed(c,r,h,size,[0,0,0,0,0,0,0,size,size,0,0])
    filament_station(c,r,h+rise)
    ventilation(c,r,h)
    c.specs.update({'Overall height':f'{h+rise+229.5:g} mm including reel and pads',
                    'Spool':'Ø200 × 65.6 mm · Ø55 nominal bore',
                    'Motion sensor':'SFS V2.0 · Ø1.75 mm filament',
                    'Exhaust':'24 V · 80 × 80 × 25 mm · Ø75 duct'})
    c.seat.update({'Overhead rise':f'{rise} mm','Rear clearance':'91 mm plus extraction duct bend'})
    c.steps.extend([
        'Mount the reel and sensor on the supported lid. Route through the PTFE guide and allow a loose loop to the head. Check every XY corner for snagging before enabling heat.',
        'Test runout and loss of filament motion with the controller. Confirm cold-side cooling and extraction with the door closed. Keep the intake slots clear. Add a separate part-cooling duct for materials that require it.',
        'The reel uses an illustrative constant 85 mm payout radius. Actual rotation varies with fill and retraction can introduce slack. The fan motion does not predict flow or temperature.',
    ])
    return c


def designs():
    yield printer(180,200,500)
    yield printer(350,300,600)
