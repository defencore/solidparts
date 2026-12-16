"""TBI 16 × 5 feed in local u (travel), v (across), w (up) coordinates.

The screw is 1 mm above the rail datum, 25 above the support seats and
27 below the saddle. Length always includes BOTH machined ends.
"""
from itertools import product
from math import cos, sin, pi

DARK, CASE, STEEL, BRASS = '#273747', '#526f89', '#b9c8d4', '#cd9a4a'
BLACK, ORANGE, BLUE = '#19232c', '#ed8a31', '#2881a7'
MOTOR_VARIANT = 's57p3-82-47p14-38p1-1p6-4p8-5p2-8-21-15-0p5-0'


def ring(s,name,u,od,bore,length,color,group):
    part=s.cyl(name,u,0,1,od,length,color,group)
    s.hole(part,u-1,0,1,bore,length+2,0)
    return part


def bearing_row(s,label,drive,cage,center,hand,pitch,ball,count):
    """Turn the rings on local Z, then place them on the positive screw axis.

    The opposed contact lines converge at the inside of the DF pair. The
    deep-groove row has two equal shoulders. Nominal lands and race clearances
    illustrate the load path rather than the production bearing tolerances.
    """
    c=s.c
    r=pitch/2
    inner=s.tag+label+' inner race'
    outer=s.tag+label+' outer race'
    if hand:
        # At the low shoulder an extra 1.2 mm of the land is relieved.
        c.cyl(inner,(0,0,-4),15.6,8,STEEL,group=drive)
        c.join_cyl(inner,(0,0,0 if hand>0 else -4),18,4)
        c.hole(inner,(0,0,-5),12,10)
        c.ring(outer,(0,0,-4),28,22,8,STEEL,group=s.parent)
        c.hole(outer,(0,0,-5 if hand>0 else 0),24.4,5)
    else:
        c.ring(inner,(0,0,-4),15.5,10,8,STEEL,group=drive)
        c.ring(outer,(0,0,-4),26,20.5,8,STEEL,group=s.parent)
    axis,angle={'X':([0,1,0],90),'Y':([1,0,0],-90),'Z':([0,0,1],0)}[s.order[0]]
    for name,side in ((inner,1),(outer,-1)):
        shift=side*.16 if hand else 0
        c._edit(name,'torus',operation='cut',major=r+shift*cos(pi/6),
                minor=ball/2+abs(shift)+.06,center=[0,0,-hand*shift*sin(pi/6)])
        c._edit(name,'move',translate=s.point(center,0,1),
                **(dict(axis=axis,angle=angle) if angle else {}))
    depth=ball+.92
    retainer=ring(s,label+' cage',center-depth/2,pitch+1.2,pitch-1.2,depth,BRASS,cage)
    row=[outer,inner,retainer]
    for j in range(count):
        angle=2*pi*(j+(.5 if hand<0 else 0))/count
        point=s.point(center,r*cos(angle),1+r*sin(angle))
        c._edit(retainer,'sphere',operation='cut',center=point,radius=ball/2+.1)
        name=s.tag+label+' ball '+str(j+1)
        c.sphere(name,point,ball,'#d4e1ec',cage)
        row.append(name)
    c.covers.append(outer)
    if not hand:
        for side in (-1,1):
            shield=ring(s,label+' shield '+('A' if side<0 else 'B'),
                        center+side*3.44-.16,20.5,15.8,.32,CASE,s.parent)
            row.append(shield)
            c.covers.append(shield)
    return row


def supports(s,drive,shoulder,fixed):
    """Independent cage speeds for the fixed pair and floating bearing."""
    c=s.c
    tag='BK12' if fixed else 'BF12'
    start=shoulder+1 if fixed else shoulder-14
    depth=25 if fixed else 20
    housing=s.box(tag+' housing',start,-30,-24,depth,60,43,DARK,s.parent)
    for side in (-1,1):
        s.cut(housing,start-1,17.5 if side>0 else -31,8.5,depth+2,13.5,12)
        v=side*23
        # Longitudinal mounting option and transverse bed bolts.
        s.hole(housing,start-1,v,-6,5.5,depth+2,0)
        for u in ([start+6,start+19] if fixed else [start+10]):
            s.drill(housing,u,v,-25,6.6,35)
            s.drill(housing,u,v,7,11,3)
            s.drill(s.base,u,v,-36,6,13)
    c.screws('m6-40',4 if fixed else 2,'Seat each BK-12 with four screws and each BF-12 with two. Use the 46 mm foot spacing.')
    od=28 if fixed else 26
    s.hole(housing,start-1,0,1,od,depth+2,0)
    parts=[housing]
    pitch,ball,count=(20,4,11) if fixed else (18,4.762,7)
    # Relative to the stationary outer race, the cage makes half the
    # inner-ring surface speed at the contact circle. Both DF rows share
    # the same orbital rate. Ball spin about each own center is omitted.
    factor=.5*(1-ball*cos(pi/6 if fixed else 0)/pitch)
    cage=tag+'_'+drive
    source=c.joints[drive]
    c.joint(cage,s.tag+tag+' cage orbit',source['axis'],s.point(shoulder,0,1),
            [v*factor for v in source['values']],parent=s.parent)
    c.couplings[cage]=drive
    for i in range(2 if fixed else 1):
        label=('7001 DF '+str(i+1) if fixed else '6000 ZZ')
        u=shoulder+5+8*i if fixed else shoulder-8
        parts.extend(bearing_row(s,label,drive,cage,u+4,(1-2*i) if fixed else 0,pitch,ball,count))
    if fixed:
        # 39 mm from shoulder to tenon, 15 mm of shaft beyond the thread.
        parts.extend([ring(s,'BK rear seal',shoulder+1,28,19.1,4,BLACK,s.parent),
                      ring(s,'BK front seal',shoulder+21,28,19.1,5,BLACK,s.parent),
                      ring(s,'BK inner collar',shoulder,19,12,5,CASE,drive),
                      ring(s,'BK outer collar',shoulder+21,19,12,8,CASE,drive)])
        nut=ring(s,'M12 fine locknut',shoulder+29,23,12,8,STEEL,drive)
        for v in (-12,10):
            s.cut(nut,shoulder+28,v,-1,10,2,4)
        parts.append(nut)
        c.covers.extend([housing,s.tag+'BK rear seal',s.tag+'BK front seal'])
    else:
        clip=ring(s,'C10 retaining ring',shoulder-9.1,13.5,9.6,1,STEEL,drive)
        s.cut(clip,shoulder-10,-1,5,3,2,4)
        parts.append(clip)
        c.covers.append(housing)
    return parts


def screw_set(s,drive,length):
    c=s.c
    # The 15 mm shift centers the usable travel between the end supports.
    end=length/2+15
    free=end-length
    low,high=free+11,end-54
    travel=c.joints[s.group]['values']
    assert low+6<min(travel)-22.5 and max(travel)+22.5<high,(s.tag,travel)
    body=s.cyl('Rolled screw',low,0,1,16,high-low,STEEL,drive)
    # Actual journal, snap ring relief, M12x1 locking land and coupling tenon.
    for u,d,h in [(low-8,10,9),(low-9.15,9.6,1.3),(free,10,1.85),
                  (high-1,12,26),(high+24.8,11.5,1.4),(high+26,12,13),
                  (end-15.5,10,15.5)]:
        c.join_cyl(body,s.point(u,0,1),d,h,s.order[0])
    # A thin index in the drive end allows rotation to be seen at large scale.
    s.cut(body,high-11,-.6,8.7,10,1.2,1)
    index=s.box('Index',high-11,-.6,8.7,10,1.2,.25,ORANGE,drive)
    bk=supports(s,drive,high,True)
    bf=supports(s,drive,low,False)

    # DIN form B SFNU01605-4. The nut register is 35 mm long beyond the flange.
    nut=s.cyl('SFNU01605-4',-22.5,0,1,48,10,BRASS,s.group)
    for w in (-24,21):
        s.cut(nut,-23.5,-25,w,12,50,5)
    c.join_cyl(nut,s.point(-13,0,1),28,35.5,s.order[0])
    s.hole(nut,-23.5,0,1,16.2,47,0)
    block=s.box('Nut carrier',-12.5,-29,-20,35,58,48,BLUE,s.group)
    s.hole(block,-13.5,0,1,28.05,37,0)
    for k in (0,1,3,4,5,7):
        v,w=19*cos(k*pi/4),1+19*sin(k*pi/4)
        s.hole(nut,-23.5,v,w,5.5,12,0)
        s.hole(block,-13.5,v,w,5,14,0)
    # Oil port between the flange screws, on the exposed flat.
    s.drill(nut,-17.5,0,9,6,13)
    grip=12
    for u,v in product((-8,8),(-23,23)):
        s.drill(block,u,v,17,5,12)
        s.drill(s.plate,u,v,27,5.5,52)
        s.drill(s.plate,u,v,28+grip,9.5,38)
    c.screws('m5-20',10,'Six through each ball nut flange and four through the moving plate into its carrier. Leave 12 mm plate grip.')
    c.covers.append(block)
    return [body,index,nut],bk,bf,block


def motor_set(s,drive,length):
    c=s.c
    a=length/2
    # MH2530-8-10. The two hubs and spider are shown as axial envelopes.
    left=ring(s,'Screw coupling hub',a+3,25,10,12,STEEL,drive)
    spider=ring(s,'Jaw insert',a+15,24.8,11,6,ORANGE,drive)
    right=ring(s,'Motor coupling hub',a+21,25,8,12,STEEL,drive)
    for hub,u in [(left,a+9),(right,a+27)]:
        s.drill(hub,u,0,4.5,4,11)
    shaft=s.cyl('Stepper shaft',a+21,0,1,8,21,STEEL,drive)
    s.cut(shaft,a+20,-5,4.5,16,10,2)
    bracket=s.box('Motor flange',a+32,-33,-30,10,66,62,BLUE,s.parent)
    s.hole(bracket,a+31,0,1,38.3,12,0)
    face=s.box('Motor cap',a+42,-28.65,-27.65,4.8,57.3,57.3,CASE,s.parent)
    c.join_cyl(face,s.point(a+40.4,0,1),38.1,2,s.order[0])
    s.hole(face,a+40,0,1,8.1,4,0)
    motor=s.box('23HS32-4004S',a+46.8,-28.65,-27.65,77.2,57.3,57.3,DARK,s.parent)
    for v,w in product((-23.57,23.57),repeat=2):
        s.hole(face,a+41,v,1+w,5.2,7,0)
        s.hole(bracket,a+31,v,1+w,5,12,0)
        s.cut(motor,a+46,v-5.5,w-4.5,80,11,11)
    for v in (-12,12):
        s.drill(bracket,a+37,v,-31,5,14)
        s.drill(s.base,a+37,v,-s.depth-1,5.5,s.depth-28)
        s.drill(s.base,a+37,v,-s.depth-1,9.5,s.depth-43)
    c.screws('m5-12',4,'Secure each stepper to its tapped plate with four screws.')
    c.screws('m5-25',2,'Secure each motor plate from the underside, leaving 14 mm grip.')
    return [left,spider,right],bracket


def install(s,drive,length,qty,stage=False):
    c=s.c
    screw,bk,bf,block=screw_set(s,drive,length)
    hubs,bracket=motor_set(s,drive,length)
    code=f'TBI MOTION SCR01605 + SFNU01605-4 · RH 16×5 C7 · L{length} mm'
    note=(f'{s.tag.strip()} feed. Specify {length} mm end to end including both journals. '
          'Order a matched rolled screw and nut with BK-12 and BF-12 end machining. '
          'The model uses the major diameter in place of the helical race.')
    c.stock('fixture-cnc-sfu1605' if stage else 'mill-sfu1605-'+str(length),
            f'Ball screw and nut · 16×5 · {length} mm',code,note,bodies=screw,
            specs={'Shaft':'SCR01605 · rolled C7','Overall length':f'{length} mm','Track between shoulders':f'{length-65} mm',
                   'Nut':'SFNU01605-4 · Ø28 × 45 mm','Flange':'Ø48 mm, 40 mm flats, 10 mm thick',
                   'Flange fixing':'6 × Ø5.5 on Ø38 PCD, angles 0°, ±45°, 180°, 180° ±45°',
                   'Lead':'5 mm/rev · right hand','Lubrication':'M6 on upper flat, 17.5 mm from nut center towards free end'},
            seat={'Drive end':'Ø12 × 39 mm including M12×1 locknut land, then Ø10 × 15 mm',
                  'Free end':'Ø10 g6 × 11 mm, C10 groove Ø9.6 × 1.15 mm at 8 mm from shoulder',
                  'Datum':'Confirm journal fits and axial preload with the support manufacturer.'})
    if not qty:return
    c.orders['nema23-stepper']='STEPPERONLINE 23HS32-4004S'
    c.use('nema23-stepper',MOTOR_VARIANT,'Direct drive. Use a matched driver per axis. Provide separate fall protection on a vertical axis.',qty)
    for key,name,code,note,parts,details in [
        ('bk12','Fixed support · paired angular contact','TBI MOTION BK-12',
         'Buy as a matched unit including the opposed bearing pair, collars, seals and M12×1 locknut.',bk,
         {'Bearing set':'7001ATYDFC8P5 · DF pair · 2 × 12×28×8 mm','Illustrative orbit':'11 balls per row · Ø4 on Ø20 · 30°','Foot':'4 × Ø6.6 on 46 × 13 mm','Housing':'60 × 25 × 43 mm'}),
        ('bf12','Floating support · shielded deep groove','TBI MOTION BF-12',
         'Includes one 6000ZZ and the C10 shaft ring. Keep the outer ring axially free in the support.',bf,
         {'Bearing':'6000ZZ · 10×26×8 mm','Illustrative orbit':'7 balls · Ø4.762 on Ø18 · two shields','Foot':'2 × Ø6.6 on 46 mm','Housing':'60 × 20 × 43 mm'}),
        ('coupling','Flexible jaw coupling · 8 to 10 mm','STEPPERONLINE MH2530-8-10',
         'Use the 10 mm hub on the screw, 8 mm on the motor. Leave 6 mm between shaft tips. The model shows the installed envelope.',hubs,
         {'Body':'Ø25 × 30 mm','Bores':'8 and 10 mm','Shaft engagement':'12 mm per hub'}),
        ('nut-seat','SFNU01605-4 nut carrier','6082-T6 · 35 × 58 × 48 mm',
         'Bore Ø28.05 at 27 mm below the top datum. Tap six flange holes and four M5 saddle holes.',[block],
         {'Plate':'4 × M5 on 16 × 46 mm','Flange':'6 × M5 on Ø38 PCD'}),
        ('motor-seat','Stepper mounting plate','Steel · 10 × 66 × 62 mm',
         'Bore Ø38.3 through for the register. Tap the flange pattern and both M5 mounting holes from the bottom face.',[bracket],
         {'Flange':'4 × M5 on 47.14 mm square','Foot':'2 × M5 on 24 mm centers','Axis':'31 mm above foot'})]:
        slug='mill-'+key
        if stage:
            # The standalone slide uses the same support and adapter components.
            c.use(slug,'default',note)
            if key in ('bk12','bf12','coupling'):c.orders[slug]=code
        else:
            if key in ('motor-seat','nut-seat'):c.machined.add(slug)
            if key in ('bk12','bf12'):details.update({'Axis':'25 mm above foot','Seat':'Ø11 × 1.5 mm counterbore'})
            c.stock(slug,name,code,note,qty,bodies=parts,seat=details)
