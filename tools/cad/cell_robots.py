"""Industrial manipulator motion layouts, in mm. Every joint uses its zero-pose
world axis. The additional revolutes of parallel systems are slave coordinates.
Order a complete arm with the matching controller. The castings are original
simplified geometry, not manufacturing or safety envelopes.
"""
from math import cos, radians, sin
from cell import Cell

ICE = '#e0e8eb'
FRAME = '#384858'
TRIM = '#617387'
STEEL = '#abbac9'
BLUE = '#1a79b8'
LIGHT = '#7cbfe7'
ORANGE = '#e56d30'
TEAL = '#20918b'

def holes(c,body,point,diam,depth,pcd,n=4,axis='Z',clock=45):
    for i in range(n):
        a=radians(clock+i*360/n)
        base=list(point)
        j='XYZ'.index(axis)
        base[(j+1)%3]+=pcd*.5*cos(a)
        base[(j+2)%3]+=pcd*.5*sin(a)
        base[j]-=1
        c.hole(body,tuple(base),diam,depth+2,axis=axis)


def grid(c,body,xs,ys,z,diam,depth):
    for x in xs:
        for y in ys:
            c.hole(body,(x,y,z-1),diam,depth+2)


def station(slug,title,model,article,summary,use,integration,phases,spec,fit,tags,qty=1):
    c=Cell(slug,title,summary,use,integration+' Order the arm with its matched controller and cables. '
           'The example cycle uses relative CAD angles. Confirm the finished tool, dress pack and clearances '
           'in the manufacturer model before layout release.',
           tags=['industrial robot','промисловий робот','маніпулятор',model,*tags])
    c.stock('unit-'+slug,article,model,'Use the complete servo manipulator assembly with its factory reducers and drives. '
            'Link centers define the motion. Motor covers and castings are simplified.',qty=qty,specs=spec,seat=fit)
    c.specs.update(spec)
    c.seat.update(fit)
    c.phases=phases
    return c


def scara(mode):
    # Both 910 variants use the quill center as the TCP axis. The orbit
    # robot stacks both links above its slide to traverse under its shoulder.
    up=mode=='table'
    orbit=mode=='orbit'
    if up:
        a,b=300,250
        tag=('scara-feed','SCARA tray loader','ABB IRB 910SC-3/0.55','Table SCARA manipulator',
             'A floor-mounted two-link arm swings a vertical ball spline between level fixtures.',
             'Place connector bodies from a feeder into a board nest. The output returns to the original yaw at the second nest.',
             'Bolt the base to the table. Clamp a compact pickup to the lower spline. Check the shaft flat and cable exit against the installed version.')
        seat={'Base':'4 × Ø12 on a 130 mm square','Tool':'Ø20 h7 shaft, Ø14 passage'}
        q1,q2,q3,q4= -44,-28,-85,72
        x,y,z,h=0,0,159,100
        zface=159
    elif orbit:
        a,b=175,175
        tag=('orbit-crossunder','Orbit SCARA cross-under transfer','Yamaha YK350TW-130','Orbit type SCARA manipulator',
             'Two equal arms fold beneath a ceiling joint. The elbow passes 180° while the vertical slide stays clear below the shoulder.',
             'Feed a small instrument tray to opposite sides of the mounting center with a short inboard stroke.',
             'Use the overhead mounting bracket and supply the RCX340 controller. Verify the upper fixing pattern with the mounting template. The spline guide is a telescopic envelope.')
        seat={'Support':'Overhead bracket, six M10 fixing positions shown schematically','Tool':'M8 × 1.25 spline tip, standard model'}
        q1,q2,q3,q4= -26,118,-76,-92
        x,y,z,h=0,0,-233,86
        zface=-407
    else:
        a,b=275,275
        tag=('inverted-scara','Ceiling SCARA orienting head','ABB IRB 910INV-6/0.55 IP30','Inverted SCARA manipulator',
             'An overhead SCARA keeps the fixture bed free. Two rotary axes carry the downstroke, followed by a quarter turn at the fixture.',
             'Present molded caps to a rotary indexing table with the tabs turned 90° relative to the feed nest.',
             'Suspend the base from a rigid plate using the ceiling pattern. Fit a cap collet to the quill and route utilities outside the arm sweep.')
        seat={'Ceiling plate':'6 × Ø6.6 on two rows 180 mm apart, columns at −123, −35 and 53 mm','Tool':'Ø20 h7 shaft'}
        q1,q2,q3,q4=32,-56,-117,114
        x,y,z,h=0,0,-284,102
        zface=-504
    u,v=radians(q1),radians(q1+q2+90)
    c=station(*tag,['Lower at feed','Clear nest','Transfer and orient','Set down','Retract','Home'],
              {'Axis sequence':'R · R · P · R','Arm pitches':f'{a} + {b} mm',
               'Quill stroke used':f'{abs(q3)} mm','Feed XY':f'{a}, {b} mm',
               'Drop XY':f'{a*cos(u)+b*cos(v):.1f}, {a*sin(u)+b*sin(v):.1f} mm',
               'Change of heading':f'{q1+q2+q4}°'},seat,['scara','скара','сортування','pick and place'])
    for k,title,pt,val,parent in [
        ('pan','Shoulder',(0,0,0),q1,'base'),('reach','Elbow',(a,0,0),q2,'pan'),
        ('lift','Spline feed',(a,b,zface),q3,'reach'),('tool','Tool heading',(a,b,zface),q4,'lift')]:
        lift=k=='lift'
        c.joint(k,title,'Z',pt,[0,val,0,0,val,0,0] if lift else [0,0,0,val,val,val,0],
                parent=parent,kind='slider' if lift else 'revolute')
    paint=BLUE if orbit else ICE
    if up:
        c.box('Base',(-80,-80,0),(160,160,16),TRIM)
        grid(c,'Base',(-65,65),(-65,65),0,12,16)
        c.cyl('Shoulder case',(0,0,16),129,124,ICE)
        c.join_box('Shoulder case',(-135,-51,16),(136,102,106))
        c.cyl('Shoulder drive',(0,0,140),107,19,FRAME)
        c.box('Panel',(-140,-40,30),(5,80,70),FRAME)
        for i in (-1,1):
            c.cyl('Socket '+str(2+i),(-154,i*20,66),26,14,STEEL,'X')
    else:
        c.box('Base',(-135,-100,-24),(200,200,24),TRIM)
        grid(c,'Base',(-123,-35,53),(-90,90),-24,11 if orbit else 6.6,24)
        c.box('Motor pack',(-121,-72,-110),(172,144,86),paint)
        for i in range(6):
            c.cut('Motor pack',(-104+12*i,-74,-95),(6,8,56))
        c.cyl('Shoulder motor',(0,0,z+h+16),118,-110-z-h-16,paint)
        c.cyl('Shoulder drive',(0,0,z+h),107,16,FRAME)
    d=94 if orbit else 119
    c.box('Lower link',(0,-d/2,z),(a,d,h),paint,'pan')
    for xx in [0,a]:
        c.join_cyl('Lower link',(xx,0,z),d,h)
    cap=z+h if up else z-6
    c.cyl('Pivot lid',(0,0,cap),d*.78,6,TRIM,'Z','pan')
    holes(c,'Pivot lid',(0,0,cap),5,6,d*.6,6)
    c.box('Inset',(a*.12,-d/2-2,z+18),(a*.65,2,23),FRAME,'pan')
    c.cyl('Elbow bearing',(a,0,z+h if up else z-22),d*.82,22,FRAME,'Z','pan')
    height=138 if up else 95 if orbit else 124
    armz=z+h+22 if up else z-22-height
    c.box('Wrist link',(a-51,0,armz),(102,b,height),ICE,'reach')
    for yy in [0,b]:
        c.join_cyl('Wrist link',(a,yy,armz),102,height)
    c.hole('Wrist link',(a,b,armz-1),33,height+2)
    c.box('Servo cover',(a-48,-10,armz+height if up else armz-50),(96,b-45,70 if up else 50),paint,'reach')
    for j in range(5):
        c.cut('Servo cover',(a+42,12+13*j,armz+height+10 if up else armz-40),(8,5,31))
    c.ring('Spline guide',(a,b,armz-12),56,33,12,FRAME,'Z','reach')
    # Retracted overlap inside a stationary bushing. Orbit spline is kept
    # below the first link, even as the two equal arm centers coincide.
    top=armz+height+140 if up else armz+height-2
    if orbit:
        # zface=-407, lower face −375. Need 76 mm of slide plus engagement.
        assert top-zface>100
    c.ring('Quill',(a,b,zface+31),31,14,top-zface-31,STEEL,'Z','lift')
    c.ring('Spline shoulder',(a,b,zface+27),40,14,4,FRAME,'Z','tool')
    c.ring('Tool shank',(a,b,zface),20,8 if orbit else 14,27,STEEL,'Z','tool')
    c.cut('Tool shank',(a+8,b-12,zface-1),(5,24,22))
    return c


def compact(micro):
    if micro:
        sku='Meca500 R4'
        tag=('micro-loading-arm','Micro loading arm with parallel gripper',sku,'Mecademic micro manipulator',
             'A six-axis bench robot carries an electric parallel gripper. The two moving jaw bases close after approach and retract before the return.',
             'Load a small optical component into a horizontal fixture. At pickup the jaw gap changes from 52 to 20 mm before adding the jaw tooling.',
             'Mount the Meca500 to a tapped grid. Fit the MEGP 25LS with the supplied adapter and configure the tool center after adding workpiece fingers. The slider profile and cable socket are schematic.')
        h,l,s,w,f,r=135,135,38,120,70,24
        base=(115,90,10,50,37.5,6.6)
        pattern='4 × M6 on 100 × 75 mm'
        mount='4 × M3 on Ø15.5, Ø9 register'
        paint,accent=ICE,BLUE
        flange=20,9,15.5,3,6
        phases=['Approach nest','Close jaws','Withdraw','Present part','Open jaws','Return']
        tracks=[[0,6,6,12,-25,-25,0],[0,12,12,-5,-12,-12,0],[0,-6,-6,-8,14,14,0],
                [0,0,0,10,35,35,0],[0,-6,-6,13,-2,-2,0],[0,8,8,2,-35,-35,0]]
    else:
        tag=('machine-tending-arm','Spherical-wrist machine loader','ABB IRB 120-3/0.6','Compact articulated manipulator',
             'Three positioning axes carry a wrist with intersecting roll, pitch and spin axes. Wrist pitch compensates the shoulder during insertion.',
             'Reach horizontally into a machine vise, withdraw, then reorient the flange toward a pack-out tray.',
             'Locate the foot on the fixture grid and mount a chuck or pickup adapter at the 31.5 mm pitch circle. Check the tray level using the loaded tool length.')
        h,l,s,w,f,r=290,270,70,302,72,53
        base=(180,180,20,75,75,11)
        pattern='4 × M10 on a 150 mm square'
        mount='4 × M5 on Ø31.5, Ø20 register'
        paint,accent=ICE,ORANGE
        flange=40,20,31.5,5,12
        phases=['Extend into vise','Withdraw along feed','Swing to tray','Pitch tool down','Retract','Home']
        tracks=[[0,0,0,-56,-56,-56,0],[0,18,-12,-12,3,-8,0],[0,-15,8,8,2,-10,0],
                [0,0,0,14,0,-19,0],[0,-3,4,10,85,34,0],[0,0,0,-12,30,-6,0]]
    c=station(*tag,phases,{'Arm chain':'Z · Y · Y · X · Y · X',
        'Shoulder height':f'{h} mm','Upper arm':f'{l} mm','Elbow rise':f'{s} mm',
        'Wrist center at start':f'X {w} · Y 0 · Z {h+l+s} mm','Tool projection':f'{f} mm'},
        {'Base':pattern,'Tool face':mount},['articulated','6R','обслуговування верстатів','завантажувач'])
    z=h+l+s
    for i,(k,axis,pt) in enumerate(zip(
            ('Base yaw','Shoulder','Elbow','Forearm roll','Wrist pitch','Tool spin'),'ZYYXYX',
            [(0,0,0),(0,0,h),(0,0,h+l),(w,0,z),(w,0,z),(w,0,z)])):
        c.joint('j'+str(i+1),k,axis,pt,tracks[i],parent='j'+str(i) if i else 'base')
    bx,by,t,dx,dy,hole=base
    c.box('Foot',(-bx/2,-by/2,0),(bx,by,t),FRAME)
    grid(c,'Foot',(-dx,dx),(-dy,dy),0,hole,t)
    waist=h-r*1.8
    c.cyl('Waist',(0,0,t),r*3.1,waist-t,paint)
    c.join_box('Waist',(-bx/2,-r,t),(bx/2,2*r,(waist-t)*.68))
    c.box('Connector panel',(-bx/2-3,-r*.85,t+3),(3,1.7*r,1.1*r),FRAME)
    for ix in (-1,1):
        c.cyl('Port '+str(ix+2),(-bx/2-10,ix*r*.42,t+3+.55*r),.55*r,7,STEEL,'X')
    c.cyl('Azimuth race',(0,0,waist),r*2.7,.20*r,FRAME,'Z','j1')
    c.cyl('Turntable',(0,0,waist+.2*r),r*2.65,.4*r,paint,'Z','j1')
    # The offset cheeks leave the upper link free to move through the
    # vertical center plane. Their end disks share the physical joint axis.
    c.cyl('Shoulder stator',(0,-1.18*r,h),2*r,1.18*r,paint,'Y','j1')
    c.join_box('Shoulder stator',(-.78*r,-1.17*r,h-1.2*r),(1.56*r,1.16*r,1.2*r))
    c.cyl('Shoulder plug',(0,-1.32*r,h),1.55*r,.14*r,accent,'Y','j1')
    holes(c,'Shoulder plug',(0,-1.32*r,h),.1*r,.14*r,r*1.19,6,'Y')
    c.box('Upper arm',(-.78*r,.15*r,h),(1.56*r,1.12*r,l),paint,'j2')
    for i,zz in enumerate((h,h+l)):
        c.join_cyl('Upper arm',(0,.15*r,zz),1.91*r,1.12*r,'Y')
        c.cyl('Hinge '+str(i+1),(0,0,zz),1.65*r,.15*r,FRAME,'Y','j2')
    c.cut('Upper arm',(-.50*r,1.12*r,h+1.1*r),(r,.28*r,l-2.2*r))
    c.cyl('Elbow case',(0,-1.04*r,h+l),1.9*r,1.04*r,paint,'Y','j3')
    c.join_box('Elbow case',(-.70*r,-1.03*r,h+l),(1.45*r,r,s))
    c.join_cyl('Elbow case',(0,-1.04*r,z),1.65*r,1.04*r,'Y')
    c.cyl('Elbow cap',(0,-1.18*r,h+l),1.50*r,.14*r,accent,'Y','j3')
    holes(c,'Elbow cap',(0,-1.18*r,h+l),.11*r,.14*r,r*1.18,6,'Y')
    c.join_box('Elbow case',(.46*r,-.9*r,z-.61*r),(.92*r,.9*r,1.22*r))
    c.join_cyl('Elbow case',(.88*r,0,z),1.44*r,w-2.31*r,'X')
    c.cyl('Roll race',(w-1.43*r,0,z),1.30*r,.15*r,FRAME,'X','j4')
    c.cyl('Roll case',(w-1.28*r,0,z),1.34*r,.38*r,paint,'X','j4')
    c.join_box('Roll case',(w-r,-.71*r,z-.52*r),(r,.71*r,1.04*r))
    c.join_cyl('Roll case',(w,-.71*r,z),1.31*r,.71*r,'Y')
    c.cyl('Pitch cap',(w,-.81*r,z),1.03*r,.1*r,accent,'Y','j4')
    c.cyl('Pitch rotor',(w,0,z),1.34*r,.66*r,paint,'Y','j5')
    od,bore,pcd,tap,thick=flange
    c.join_box('Pitch rotor',(w,.02*r,z-.46*r),(.84*r,.55*r,.92*r))
    c.join_cyl('Pitch rotor',(w+.73*r,0,z),r*1.18,f-.73*r-thick,'X')
    c.ring('Faceplate',(w+f-thick,0,z),od,bore,thick,STEEL,'X','j6')
    holes(c,'Faceplate',(w+f-thick,0,z),tap,thick,pcd,4,'X')
    if micro:
        arm=list(c.parts)
        c.stock_items['unit-'+c.slug]=(*c.stock_items['unit-'+c.slug][:4],arm)
        x=w+f
        c.ring('Adapter',(x,0,z),24,9,4,FRAME,'X','j6')
        holes(c,'Adapter',(x,0,z),3.3,4,15.5,4,'X')
        c.box('Gripper',(x+4,-35,z-10),(34,70,20),FRAME,'j6')
        c.box('Jaw guide',(x+38,-35,z-8),(4,70,16),STEEL,'j6')
        for i,sg in enumerate([-1,1],1):
            key='jaw'+str(i)
            name='Jaw '+str(i)
            c.joint(key,name+' slide','Y',(x+42,sg*26,z),[0,0,-sg*16,-sg*16,-sg*16,0,0],'slider','j6')
            y=26 if sg>0 else -30
            c.box(name,(x+42,y,z-8),(17.1,4,16),TEAL,key)
            for j in (-5,0,5):
                c.hole(name,(x+50,y-1,z+j),1.5 if j else 4,6,'Y')
        c.stock('megp-long-slide','Electric long-stroke gripper','Mecademic MEGP 25LS',
                'Install the supplied adapter on the Meca500 flange. Fit application fingers to the outer surfaces of the jaw bases.',
                specs={'Stroke per jaw':'24 mm','Body width':'70 mm'},seat={'Finger attachment':'M4 and two Ø1.5 locating pins'},
                bodies=[n for n in c.parts if n not in arm])
    return c


def cobot(pair):
    # The flange-frame chain is a vertical upper arm, horizontal forearm
    # and a 90 degree side wrist. Link offsets use the e-Series DH data.
    if pair:
        h,a,b,d,e,f,r=151.85,243.55,213.2,131.05,85.35,92.1,41
        tag=('opposed-handoff','Opposed cobot handoff','Universal Robots UR3e','UR3e six-axis arm',
             'Two opposed elbow arms approach a common horizontal datum. The second arm takes over a part before the first one retracts.',
             'Check access around a transfer fixture for a small cylindrical pin. The opposed bare tool faces approach within 80 mm of each other.',
             'Locate both bases on the same table at the offsets listed. Size the tool projections around the face gap. Add a handoff interlock and independently validate the synchronized trajectories.')
        phases=['Present','Receive','First arm clears','Second arm turns','Return']
        mount='Ø128 · 4 × Ø6.6 on Ø110'
        base,pcd,drill=128,110,6.6
    else:
        h,a,b,d,e,f,r=162.5,425,392.2,133.3,99.7,99.6,49
        tag=('offset-elbow-scan','Offset-wrist inspection sweep','Universal Robots UR5e','UR5e six-axis arm',
             'A six-revolute cobot presents its offset wrist to three inspection faces. Independent wrist tilt, swivel and spin reorient a side-looking sensor.',
             'Compare access to a face, a side pocket and an angled rim of a die casting before fixing the camera bracket.',
             'Bolt the base on its four-hole circle. Locate the camera carrier on the ISO tool interface. Add the lens working distance to the flange transform.')
        phases=['Face view','Sweep left','Tilt to rim','Opposite view','Return']
        mount='Ø149 · 4 × Ø8.4 on Ø132'
        base,pcd,drill=149,132,8.4
    z=h+a
    offset=round(b+f+a*sin(radians(18))+38,3)
    seat={'Base':mount,'Tool face':'ISO 9409-1-50-4-M6 · Ø31.5 register'}
    if pair:
        seat.update({'Base center offsets':f'ΔX {offset*2:.3f} · ΔY {2*d:.2f} mm · second yaw 180°',
                     'Nominal face gap at handoff':'76 mm'})
    c=station(*tag,phases,{'Arm pitches':f'{a} + {b} mm','Base to shoulder':f'{h} mm',
                          'Wrist offsets':f'{d} · {e} · {f} mm'},seat,
              ['6R','dual arm' if pair else 'machine vision','кобот','передача' if pair else 'контроль'],2 if pair else 1)
    for side in range(2 if pair else 1):
        if pair:
            reach=[0,0,18,18,0,0] if side else [0,18,18,0,-6,0]
            yaw=[0,0,0,0,25,0] if side else [0,0,0,0,-19,0]
            tilt=[0,0,0,0,20,0] if side else [0,0,0,0,-23,0]
            tracks=[yaw,reach,[-v for v in reach],tilt,yaw,[0,0,0,0,36,0]]
        else:
            tracks=[[0,-12,-34,5,28,0],[0,28,14,5,17,0],[0,-24,0,20,9,0],
                    [0,-4,-19,17,-11,0],[0,12,32,14,-18,0],[0,5,20,43,-13,0]]
        why='Receiver ' if side else 'Loader '
        mag=-1 if side else 1
        x0,y0=(2*offset,2*d) if side else (0,0)
        def pt(x,y,z):
            return (x0+mag*x,y0+mag*y,z)
        def axis(i):
            return ('b' if side else 'a')+str(i)
        origins=[(0,0,0),(0,0,h),(0,0,z),(b,0,z),(b,d,z),(b,d,z-e)]
        names=('yaw','shoulder','elbow','wrist pitch','wrist yaw','tool roll')
        for i,(title,t,center,values) in enumerate(zip(names,'ZYYYZX',origins,tracks),1):
            v=values if t=='Z' else [u*mag for u in values]
            c.joint(axis(i),why+title,t,pt(*center),v,parent=axis(i-1) if i>1 else 'base')
        before=set(c.parts)
        def rod(n,g,x,y,w,dia,length,ax='Z',color=STEEL):
            c.cyl(why+n,(x+x0,y+y0,w),dia,length,color,ax,axis(g) if g else 'base')
        rod('base',0,0,0,0,base,14,color=TRIM)
        holes(c,why+'base',(x0,y0,0),drill,14,pcd)
        rod('stator',0,0,0,14,2.1*r,h-r-18)
        rod('waist seal',0,0,0,h-r-4,2*r,3,color=FRAME)
        rod('pan',1,0,0,h-r-1,1.8*r,r+1)
        c.join_cyl(why+'pan',(x0,y0-r,h),2*r,d,'Y')
        rod('shoulder cover',1,0,-r-6,h,1.9*r,6,'Y',LIGHT)
        rod('upper arm',2,0,d,h+1.1*r,1.45*r,a-2.2*r)
        for i,height in enumerate((h,z)):
            c.join_cyl(why+'upper arm',(x0,y0+d,height if i==0 else height-1.2*r),1.65*r,1.2*r)
            c.join_cyl(why+'upper arm',(x0,y0+d-r,height),2*r,2*r,'Y')
            rod('outer cap '+str(i),2,0,d+r,height,1.89*r,6,'Y',LIGHT)
            rod('seal '+str(i),2,0,d-r,height,1.78*r,2,'Y',FRAME)
            c.cut(why+'upper arm',(x0-1.1*r,y0+d-r-1,height-1.1*r),(2.2*r,3,2.2*r))
        rod('elbow',3,0,-r,z,2*r,d,'Y')
        rod('elbow cover',3,0,-r-6,z,1.92*r,6,'Y',LIGHT)
        c.join_cyl(why+'elbow',(x0,y0,z),1.34*r,b,'X')
        c.join_cyl(why+'elbow',(x0+b,y0-.78*r,z),1.56*r,1.56*r,'Y')
        rod('wrist cover',3,b,-.78*r-5,z,1.48*r,5,'Y',LIGHT)
        wr=.77*r
        rod('wrist axle',4,b,.78*r,z,1.45*r,d-.78*r+wr,'Y')
        c.join_cyl(why+'wrist axle',(x0+b,y0+d,z-e/2),1.53*r,e/2)
        rod('wrist seal',4,b,d,z-e/2-3,1.42*r,3,color=FRAME)
        rod('wrist turret',5,b,d,z-e-wr,1.53*r,wr+e/2-3)
        c.join_cyl(why+'wrist turret',(x0+b,y0+d,z-e),1.53*r,f-10,'X')
        rod('tool cap',5,b-wr-5,d,z-e,1.26*r,5,'X',LIGHT)
        rod('tool face',6,b+f-10,d,z-e,63,10,'X',FRAME)
        origin=(x0+b+f-10,y0+d,z-e)
        holes(c,why+'tool face',origin,6,10,50,4,'X')
        c.hole(why+'tool face',(origin[0]+6,y0+d,z-e),31.5,5,'X')
        if side:
            for body in c.parts.keys()-before:
                c.rotate(body,180,'Z',(x0,y0,0))
        if pair and not side:
            c.stock_items['unit-'+c.slug]=(*c.stock_items['unit-'+c.slug][:4],list(c.parts))
    return c

def leveler(large):
    # Two planar parallelograms keep the head vertical without applying
    # an independent motor to the wrist tilt. The reference bars are explicit.
    if large:
        tag=('pallet-layer-arm','Level-wrist palletizing arm','ABB IRB 460-110/2.4',
             'Four-axis palletizing robot',
             'An offset shoulder and two coupled link pairs keep the flange horizontal. Only the final rotary table changes the package heading.',
             'Compare an infeed case pickup with a second-layer pallet position. Add a vacuum beam or clamp below the flange.',
             'Use the eight-position base pattern and locate the interface by its Ø80 pilot. The reference bars represent the leveling constraint. Drive the shoulder or elbow to move its reference links.')
        x,h,l,w,k,f,r=260,742.5,945,1025,220,251.5,125
        pattern='8 × Ø30 at R400, paired 15° across the diagonals'
        face='6 × M10 on Ø125, Ø80 pilot'
        s=[0,17,4,9,19,9,0]
        t=[0,36,9,6,24,6,0]
        yaw=[0,0,0,-69,-69,-69,0]
        spin=[0,0,0,159,159,159,0]
        phases=['Lower at infeed','Lift','Swing and quarter turn','Lower to layer','Lift clear','Home']
        color=ORANGE
    else:
        tag=('bench-level-pick','Desktop suction pick arm','DOBOT Magician with suction cup',
             'Parallel-link desktop arm with vacuum tool',
             'The first servo swings the base. A pair of linked arms keeps the suction head vertical during reach and withdrawal.',
             'Move a flat plastic coupon from a raised fixture onto a neighboring platform. The horn turns the coupon through 90°.',
             'Provide a rigid bench and the suction kit with its air pump. Use the pickup and set-down pauses as valve triggers. The feet, tool offset and link profiles are approximate. The reference links follow the shoulder and elbow.')
        x,h,l,w,k,f,r=0,138,135,147,51,95,16
        pattern='158 mm wide bench base, locate by fixture stops'
        face='Vacuum cup on a rotary horn'
        s=[0,19,7,10,21,7,0]
        t=[0,46,15,21,48,20,0]
        yaw=[0,0,0,53,53,53,0]
        spin=[0,0,0,37,37,37,0]
        phases=['Pick','Lift','Turn','Set down','Clear fixture','Return']
        color=ICE
    c=station(*tag,phases,{'Powered axes':'4 · swivel, shoulder, reach, tool yaw',
             'Arm pitches':f'{l} + {w} mm','Shoulder station':f'X {x} · Z {h} mm',
             'Tool center at start':f'X {x+w+k} · Z {h+l-f} mm',
             'Tool center at pickup':f'X {x+l*sin(radians(s[1]))+w*cos(radians(t[1]))+k:.1f} · Z {h+l*cos(radians(s[1]))-w*sin(radians(t[1]))-f:.1f} mm'},
             {'Base':pattern,'Output':face},['palletizer','level wrist','палетайзер','паралелограм'])
    z=h+l
    b=x+w
    d=2.6*r
    c.joint('turn','Column','Z',(0,0,0),yaw)
    c.joint('arm','Shoulder','Y',(x,0,h),s,parent='turn')
    c.joint('bar','Rear follower','Y',(x-d,0,h),s,parent='turn')
    c.joint('pivot','Horizontal datum','Y',(x,0,z),[-q for q in s],parent='arm')
    c.joint('fore','Elbow','Y',(x,0,z),t,parent='pivot')
    c.joint('top','Upper follower','Y',(x,0,z+d),t,parent='pivot')
    c.joint('carry','Level carrier','Y',(b,0,z),[-q for q in t],parent='fore')
    c.joint('tool','Tool yaw','Z',(b+k,0,z),spin,parent='carry')
    if large:
        c.cyl('Foundation',(0,0,0),881,48,FRAME)
        for clock in (37.5,52.5):
            holes(c,'Foundation',(0,0,0),30,48,800,4,'Z',clock)
            holes(c,'Foundation',(0,0,32),53,16,800,4,'Z',clock)
        foot=48
        diameter=664
    else:
        c.box('Controller base',(-79,-79,0),(158,158,36),FRAME)
        for j in range(7):
            c.cut('Controller base',(-59+8*j,-82,7),(4,7,20))
        c.box('Power socket',(-85,-23,7),(6,46,21),TRIM)
        c.hole('Power socket',(-86,0,17),12,5,'X')
        foot=36
        diameter=122
    mid=h-2.7*r
    c.cyl('Column',(0,0,foot),diameter,mid-foot,color)
    c.cyl('Swivel race',(0,0,mid),.94*diameter,.23*r,FRAME,'Z','turn')
    u=mid+.23*r
    c.cyl('Turntable',(0,0,u),.90*diameter,.61*r,color,'Z','turn')
    c.join_box('Turntable',(x-.78*r,-1.2*r,u),(1.56*r,1.20*r,h-u))
    c.join_cyl('Turntable',(x,-1.2*r,h),1.94*r,1.2*r,'Y')
    c.join_box('Turntable',(x-d,r,u),(.8*r,.42*r,h-u))
    c.join_box('Turntable',(x-d,r,h-.4*r),(d,.42*r,.8*r))
    c.cyl('Drive end',(x,-1.4*r,h),1.66*r,.2*r,FRAME,'Y','turn')
    holes(c,'Drive end',(x,-1.4*r,h),.12*r,.2*r,1.27*r,6,'Y')
    def beam(name,group,x0,y0,z0,span,rad,depth,tint,vertical=False):
        c.box(name,(x0-rad if vertical else x0,y0,z0 if vertical else z0-rad),
              (rad*2 if vertical else span,depth,span if vertical else rad*2),tint,group)
        for delta in (0,span):
            c.join_cyl(name,(x0 if vertical else x0+delta,y0,z0+delta if vertical else z0),2*rad,depth,'Y')
    beam('Upper arm','arm',x,0,h,l,.88*r,r,color,True)
    c.cut('Upper arm',(x-.54*r,.86*r,h+1.25*r),(1.08*r,.3*r,l-2.5*r))
    beam('Drive arm','fore',x,-r,z,w,.72*r,r,color)
    c.cyl('Forearm drive',(x,-1.22*r,z),1.82*r,.22*r,FRAME,'Y','fore')
    c.cut('Drive arm',(x+1.2*r,-1.10*r,z-.45*r),(w-2.4*r,.25*r,.9*r))
    beam('Rear tie','bar',x-d,r*1.42,h,l,.25*r,.32*r,TRIM,True)
    beam('Top tie','top',x,1.42*r,z+d,w,.25*r,.32*r,TRIM)
    beam('Bell crank','pivot',x-d,r,z,d,.36*r,.42*r,color)
    c.join_box('Bell crank',(x-.36*r,r,z),(.72*r,.42*r,d))
    c.join_cyl('Bell crank',(x,r,z+d),.72*r,.42*r,'Y')
    beam('Wrist yoke','carry',b,0,z,k,.57*r,r,color)
    c.join_box('Wrist yoke',(b-.34*r,r,z),(.68*r,.42*r,d))
    c.join_cyl('Wrist yoke',(b,r,z+d),.68*r,.42*r,'Y')
    for i,(xp,zp,kp) in enumerate([(x-d,h,'bar'),(x-d,z,'bar'),(x,z+d,'top'),(b,z+d,'top')]):
        c.cyl('Tie cap '+str(i+1),(xp,1.74*r,zp),.37*r,.10*r,STEEL,'Y',kp)
    if large:
        c.join_cyl('Wrist yoke',(b+k,0,z-f+36),181,f-36)
        c.ring('Faceplate',(b+k,0,z-f),160,80,36,TRIM,'Z','tool')
        holes(c,'Faceplate',(b+k,0,z-f),10,36,125,6)
    else:
        c.join_cyl('Wrist yoke',(b+k,0,z-37),26,37)
        c.cyl('Yaw rotor',(b+k,0,z-51),23,14,FRAME,'Z','tool')
        c.cyl('Cup stem',(b+k,0,z-f+10),9,f-61,STEEL,'Z','tool')
        c.join_cyl('Cup stem',(b+k,0,z-f+20),7,17,'Y')
        c.hole('Cup stem',(b+k,5,z-f+20),4,13,'Y')
        c.cone('Vacuum cup',(b+k,0,z-f),22,9,10,TEAL,'tool')
        c.cut_cone('Vacuum cup',(b+k,0,z-f-1),20,5,10)
        c.hole('Vacuum cup',(b+k,0,z-f+6),4,6)
    return c

def redundant():
    c=station('seven-axis-inspection','Redundant elbow inspection arm','Franka Research 3','Seven-axis manipulator',
        'The extra upper-arm roll moves the elbow out of plane while the distal roll and pitch direct a down-facing sensor.',
        'Plan optical inspection around a tall vise jaw. Compare the two elbow positions and reserve the approach space for the camera.',
        'Fit a camera adapter to the tool pattern. The starting elbow is bent 90°. All angles in this study are increments from the displayed pose. Keep the connector end clear of the base support.',
        ['Reach in','Roll around clamp','View side','Clear clamp','Return'],
        {'Axis sequence':'Z · Y · Z · Y · X · Y · Z','Shoulder':'333 mm above base',
         'Link offsets':'316 · 82.5 · 82.5 · 384 · 88 · 107 mm','Flange at home':'X 554.5 · Z 624.5 mm'},
        {'Base':'4 × Ø9 · 160 and 80 mm row spans, 127 mm spacing. Verify dowels separately.',
         'Tool':'ISO 9409-1-A50 · 4 × M6 on Ø50'},['franka','7R','redundant','cobot','сім осей','огляд'])
    j=649
    z=731.5
    a=82.5
    w=a+384
    f=w+88
    points=[(0,0,0),(0,0,333),(0,0,500),(a,0,j),(240,0,z),(w,0,z),(f,0,z)]
    paths=[
        [0,8,16,31,15,0],[0,18,21,17,6,0],[0,-5,-34,-38,-14,0],
        [0,-8,-12,8,-7,0],[0,6,24,19,10,0],[0,-10,-27,2,17,0],[0,-3,-26,-38,-24,0]]
    for i,(t,pt,values) in enumerate(zip('ZYZYXYZ',points,paths),1):
        c.joint('a'+str(i),'Axis '+str(i),t,pt,values,parent='a'+str(i-1) if i>1 else 'base')
    c.box('Mount',(-135,-95,0),(226,190,18),FRAME)
    grid(c,'Mount',[-55],[-80,80],0,9,18)
    grid(c,'Mount',[72],[-40,40],0,9,18)
    c.cyl('Motor',(0,0,18),150,125,ICE)
    c.join_box('Motor',(-122,-59,18),(122,118,92))
    c.box('Connection panel',(-128,-52,27),(6,104,70),TRIM)
    for i in [1,2]:
        c.cyl('Outlet '+str(i),(-144,i*48-72,63),33,16,FRAME,'X')
    c.cyl('Race',(0,0,143),144,13,TEAL,'Z','a1')
    c.cyl('Shoulder housing',(0,0,156),140,83,ICE,'Z','a1')
    c.join_box('Shoulder housing',(-59,-75,215),(118,74,118))
    c.join_cyl('Shoulder housing',(0,-75,333),127,75,'Y')
    c.cyl('Shoulder button',(0,-83,333),94,8,FRAME,'Y','a1')
    c.cyl('Shoulder arc',(0,0,333),127,75,ICE,'Y','a2')
    c.join_box('Shoulder arc',(-58,0,333),(116,75,123))
    c.join_cyl('Shoulder arc',(0,0,433),130,55)
    c.cyl('Roll seal',(0,0,488),125,11,FRAME,'Z','a3')
    c.cyl('Upper housing',(0,0,499),126,71,ICE,'Z','a3')
    c.join_box('Upper housing',(-52,-65,561),(a+52,65,88))
    c.join_cyl('Upper housing',(a,-65,649),118,65,'Y')
    c.cyl('Elbow cover',(a,-74,649),94,9,FRAME,'Y','a3')
    holes(c,'Elbow cover',(a,-74,649),5,9,74,6,'Y')
    c.cyl('Elbow rotor',(a,0,649),118,63,ICE,'Y','a4')
    c.join_box('Elbow rotor',(a-47,0,649),(126,62,82.5))
    c.join_cyl('Elbow rotor',(a,0,z),100,63,'Y')
    c.join_cyl('Elbow rotor',(a+60,0,z),111,77.5,'X')
    c.cyl('Forearm bearing',(220,0,z),108,10,FRAME,'X','a5')
    c.cyl('Forearm',(230,0,z),105,150,ICE,'X','a5')
    c.join_box('Forearm',(371,-58,z-42),(w-371,58,84))
    c.join_cyl('Forearm',(w,-59,z),98,59,'Y')
    c.cyl('Wrist cover',(w,-65,z),78,6,FRAME,'Y','a5')
    c.cyl('Wrist',(w,0,z),97,51,ICE,'Y','a6')
    c.join_box('Wrist',(w,0,z-43),(88,51,83))
    c.join_cyl('Wrist',(f,0,z-90),75,118)
    c.cyl('Tool light',(f,0,z-95),73,5,TEAL,'Z','a6')
    c.ring('Flange',(f,0,z-107),63,31.5,12,TRIM,'Z','a7')
    holes(c,'Flange',(f,0,z-107),6,12,50)
    return c

def wafers(double):
    if double:
        tag=('dual-wafer-swap','Twin radial wafer exchange','Nidec SR8220 standard arm, Z300','Dual radial wafer handler',
             'Two independent radial mechanisms share the swivel and elevator. One retracts before the common stage turns to present the opposite blade.',
             'Study a wafer swap at opposed ports. One blade withdraws a processed wafer and the other advances an incoming wafer after a half turn.',
             'Specify the 300 mm elevator and matched wafer blades. Verify the base template and port datums with the supplier. The two radial transmissions use equivalent folded links. Treat the internal pivots as coordinated outputs.')
        phases=['Reach with A','Raise','Park A','Index to B','Advance B','Lower','Park B','Reset']
        t=[0,0,0,0,180,180,180,180,0]
        dz=[0,0,12,12,97,97,85,85,0]
        sweep=[[0,-44,-44,0,0,0,0,0,0],[0,0,0,0,0,-44,-44,0,0]]
        size=205
        h=467
        info={'Controlled axes':'R1 · R2 · θ · Z','Catalog radial range':'−212 to +321 mm per arm',
              'Nominal lift':'300 mm','Angular range':'340° · position zero 90° before midpoint'}
    else:
        tag=('wafer-turnover','Vacuum blade turnover','Brooks ABM-405-1-F','Single radial arm with flipper',
             'Equal links rotate in opposition to translate the wrist radially. An independent roll bearing flips the vacuum blade after retraction.',
             'Inspect both faces of a small wafer before returning it to the cassette. Allow the full swept diameter around the flipper.',
             'Specify the single vacuum line, flipper option and blade matched to the wafer. Confirm legacy unit availability. Check the controller map, load-port datum and air services. Couple the elbow at twice the opposite input angle.')
        phases=['Enter cassette','Raise','Withdraw','Index','Invert','Return upright','Home']
        t=[0,0,0,0,72,72,72,0]
        dz=[0,0,9,9,118,118,118,0]
        sweep=[[0,-49,-49,0,0,0,0,0]]
        size=133.35
        h=443
        info={'Controlled axes':'R · θ · Z · flip','Link pitch':'5.25 in · 133.35 mm','Nominal lift':'13.3 in · 337.82 mm'}
    info['Blade travel used']=f'{2*size*(cos(radians(64+min(sweep[0])))-cos(radians(64))):.2f} mm'
    c=station(*tag,phases,info,
              {'Mounting':'Bottom mount · illustrative foot holes only, transfer the supplied mounting template',
               'End tooling':'Order the wafer blade with the robot. Profile, offsets and vacuum ports are representative.'},
              ['semiconductor','cylindrical','wafer handling','перенесення пластин'])
    c.joint('lift','Elevator','Z',(0,0,0),dz,'slider')
    c.joint('theta','Common swivel','Z',(0,0,h),t,parent='lift')
    c.box('Foot',(-138,-126,0),(276,252,16),FRAME)
    grid(c,'Foot',(-122,122),(-110,110),0,11,16)
    c.box('Lift cabinet',(-110,-97,16),(220,194,h-83),ICE)
    c.hole('Lift cabinet',(0,0,22),125,h)
    c.box('Service panel',(-85,-104,39),(170,7,145),TRIM)
    for i in range(8):
        c.cut('Service panel',(-72,-106,110+8*i),(144,6,4))
    for i in range(3):
        c.cyl('Drive plug '+str(i+1),(-55+55*i,-120,76),30,16,FRAME,'Y')
    c.ring('Linear guide',(0,0,h-67),170,125,23,FRAME)
    c.cyl('Lift tube',(0,0,66),123,h-88,STEEL,'Z','lift')
    c.cyl('Rotation bearing',(0,0,h-22),149,22,TRIM,'Z','theta')
    if double:
        c.cyl('Upper stage shaft',(0,0,h),48,93,TRIM,'Z','theta')
    for i,values in enumerate(sweep):
        p='B ' if i else 'A '
        g='b' if i else 'a'
        z=h+93*i
        sign=-1 if i else 1
        origin=size*cos(radians(64))*sign
        height=size*sin(radians(64))*sign
        tip=2*origin
        c.joint(g+'1',p+'radial input','Z',(0,0,z),values,parent='theta')
        c.joint(g+'2',p+'elbow follower','Z',(origin,height,z),[-q*2 for q in values],parent=g+'1')
        c.joint(g+'3',p+'blade heading','Z',(tip,0,z),values,parent=g+'2')
        for j,(x,y,angle) in enumerate([(0,0,64),(origin,height,-64)]):
            name=p+'link '+str(j+1)
            plane=z+34*j
            group=g+str(j+1)
            c.box(name,(x,y-34,plane),(size,68,25),ICE if not j else TRIM,group)
            c.join_cyl(name,(x,y,plane),68,25)
            c.join_cyl(name,(x+size,y,plane),68,25)
            if not i and not j and double:
                c.hole(name,(0,0,plane-1),50,27)
            c.cut(name,(x+39,y-21,plane+21),(size-78,42,6))
            c.rotate(name,angle+180*i,'Z',(x,y,plane))
        c.cyl(p+'elbow',(origin,height,z+25),47,9,FRAME,'Z',g+'2')
        c.cyl(p+'bearing',(tip,0,z+59),49,12,STEEL,'Z',g+'3')
        if double:
            name=p+'vacuum blade'
            c.box(name,(tip-25,-30,z+71),(255,60,7),TEAL,g+'3')
            c.cut(name,(tip+56,-13,z+70),(178,26,9))
            for side in (-1,1):
                for step in (98,195):
                    c.hole(name,(tip+step,22*side,z+70),4,9)
            c.rotate(name,180*i,'Z',(tip,0,z))
        else:
            c.box('Flip drive',(tip-27,-27,z+71),(67,54,47),TRIM,g+'3')
            c.joint('flip','Blade inversion','X',(tip+40,0,z+95),[0,0,0,0,0,180,0,0],parent=g+'3')
            c.cyl('Roll flange',(tip+40,0,z+95),43,18,STEEL,'X','flip')
            c.box('Vacuum blade',(tip+58,-23,z+92),(163,46,6),TEAL,'flip')
            c.join_cyl('Vacuum blade',(tip+221,0,z+92),46,6)
            for k in [96,151,206]:
                c.hole('Vacuum blade',(tip+k,0,z+91),5,9)
    return c


def designs():
    yield scara('table')
    yield scara('overhead')
    yield scara('orbit')
    yield compact(False)
    yield compact(True)
    yield cobot(False)
    yield cobot(True)
    yield leveler(True)
    yield leveler(False)
    yield redundant()
    yield wafers(False)
    yield wafers(True)
