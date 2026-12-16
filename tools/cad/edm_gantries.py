"""Immersible lower XY stage and dry UV stage with four open timing belts."""
from math import pi, ceil

ALLOY, FRAME, GRIP, SHAFT = '#b0c2cf', '#364b63', '#dc7629', '#93a4b2'
TRACK, LINE, MOTOR, BRONZE = '#202f41', '#bf8538', '#314354', '#97977a'
R, D = 20/pi, 16/pi  # 2 mm pitch radii
HALF = .64           # radial distance to each pitch-band face
Y = 43.


def source(c,key,title,ref,note,qty,bodies,made=True,**seat):
    slug='edm-xy-'+key
    if slug in c.stock_items:return
    c.stock(slug,title,ref,note,qty,seat=seat,bodies=bodies)
    if made:c.machined.add(slug)


def steel(c,name):
    c.parts[name]['material']='Steel'


def frame(c):
    # A submerged free-standing frame. The two front/rear crossbars on
    # each level fix the rail separation without piercing the tank.
    for s in [-1,1]:
        for t in [-1,1]:
            name=('Left' if s<0 else 'Right')+(' forward' if t<0 else ' aft')+' upright'
            c.box(name,(s*263-8,t*143-10,0),(16,20,345),FRAME)
            for z in (70,260):
                for h in (-19,19):
                    c.hole(name,(s*263,t*143-11,z+h),5.4,22,'Y')
            tag='Actuator '+('C' if s<0 else 'D') if t>0 else 'Actuator '+('A' if s<0 else 'B')
            face=330 if t>0 else 260+(34 if s<0 else 48)+16
            for h in (-6,6):
                c.hole(name,(s*263-9,t*143+h,face-3),4.5,18,'X')
            source(c,'post-'+tag[-1].lower(),'Portal corner post '+tag[-1],'316L · 16 × 20 × 345',
                   'Drill the two seat pairs before drilling the motor plate holes. Isolate the ground foot from glass with a full-width pad.',
                   1,[name],Housing='Two Ø5.4 holes on 38 mm centres per level')
    for z in (70,260):
        for y in (-129,130):
            name=('Top' if z>100 else 'Bottom')+(' forward' if y<0 else ' aft')+' stretcher'
            c.box(name,(-173,y-10,z-15),(346,20,30),FRAME)
            for s in (-1,1):
                for h in (-11,11):
                    c.hole(name,(s*173-(13 if s>0 else 1),y,z+h),4,14,'X')
            source(c,'stretcher','Rail spacing bar','316L · 346 × 20 × 30',
                   'Face all four to match. Tap M4 × 12 on the ends and dowel after squaring.',4,[name],
                   End='Two M4 on 22 mm centres')
    c.screws('m5-35',16,'Lock the corner plates to the uprights through the transverse bolt pairs. Recess heads from outside.')
    c.screws('m4-20',8,'Attach each motor plate to its upright with two M4 screws.')
    c.screws('m4-25',16,'Fasten the crossbars to the ends of the corner plates.')


def stage(c,upper):
    tier,z,side,travel,d=('UV',260,'u','v',218) if upper else ('XY',70,'x','y',204)
    w=1 if upper else -1
    anchors={}
    for s,hand in [(-1,'left'),(1,'right')]:
        for t,f,y in [(-1,'front',-164),(1,'back',117)]:
            name=tier+' '+hand+' '+f+' support'
            anchors[s,t]=name
            c.box(name,(173 if s>0 else -271,y,z-26),(98,50,52),FRAME)
            c.cut(name,(255 if s>0 else -272,143*t-10,z-27),(17,20,54))
            for h in (-19,19):
                c.hole(name,(s*263,y-1,z+h),5,52,'Y')
                c.hole(name,(s*263,-165 if t<0 else 152,z+h),5.4,13 if t<0 else 16,'Y')
                c.hole(name,(s*263,-165 if t<0 else 158,z+h),9.5,7 if t<0 else 10,'Y')
            # Side rod seats, radial clamping screws and stretcher attachment.
            c.hole(name,(s*187,-136 if t<0 else 116,z),12,24,'Y')
            c.hole(name,(s*187,126*t,z),4,27)
            for h in (-11,11):
                c.hole(name,(172 if s>0 else -195,130 if t>0 else -129,z+h),4.5,23,'X')
                c.hole(name,(186 if s>0 else -270,130 if t>0 else -129,z+h),8,84,'X')
            if t>0:
                # Rear quills are carried at both ends by shielded bearings.
                x=s*(204+R+D)
                c.hole(name,(x,149,z-27),14,54)
                c.hole(name,(x,149,z+19 if upper else z-27),22,8)
                b=tier+' '+hand+' quill bearing'
                c.ring(b,(x,149,z+19 if upper else z-26),22,8,7,SHAFT)
                steel(c,b)
                source(c,'608','Transmission shaft bearing','S608-2RS · 8 × 22 × 7',
                       'Specify a corrosion-resistant sealed unit approved for the dielectric. Float the dry upper outer race.',4,[b],False,
                       Journal='Ø8 mm',Pocket='Ø22 × 7 mm')
        rod=tier+' '+hand+' wet rail'
        c.cyl(rod,(s*187,-136,z),12,270,SHAFT,'Y')
        steel(c,rod)
        source(c,'rail-270','Portal longitudinal shaft','AISI 304 h6 Ø12 × 270 mm',
               'Match the ground stainless shafts to the wet bushings. Clamp at both ends.',4,[rod],False,
               Centres='374 mm apart')
        name=tier+' '+hand+' rail truck'
        anchors[s,0]=name
        c.box(name,(174 if s>0 else -d-10,20,z-26),(d-164,46,52),GRIP,travel)
        c.hole(name,(s*187,19,z),14,48,'Y')
        for i in (-1,1):
            b=name+' bush '+str(i)
            c.ring(b,(s*187,33+13*i,z),14,12,20,BRONZE,'Y',travel)
            c.hole(name,(173 if s>0 else -200,Y,z+i*15),12,27,'X')
            c.hole(name,(s*180,Y,z-27 if i<0 else z+15),4,12)
        source(c,'bush','Immersion sleeve bearing','igus iglidur H · HSM-1214-20',
               'Press into the finished H7 seat and gauge after fitting. Allow for wet running clearance.',16,[b],False,
               Shaft='Ø12 h6',Housing='Ø14 H7 × 20 mm')
    saddle=tier+' tool saddle'
    c.box(saddle,(-33,22,z-26),(66,40,52),ALLOY,side)
    for i in (-1,1):
        rod=tier+' cross shaft '+str(i)
        c.cyl(rod,(-200,Y,z+15*i),12,400,SHAFT,'X',travel)
        steel(c,rod)
        source(c,'rail-400','Portal transverse shaft','AISI 304 h6 Ø12 × 400 mm',
               'Insert through the end blocks and both saddle liners. Set axes parallel before locking.',4,[rod],False,
               Vertical='30 mm pitch')
        c.hole(saddle,(-34,Y,z+15*i),14,68,'X')
        for s in (-1,1):
            c.hole(saddle,(s*25,21,z+16*i),4,10,'Y')
            b=rod+' sleeve '+str(s)
            c.ring(b,(s*23-10,Y,z+15*i),14,12,20,BRONZE,'X',side)
    c.join_box(saddle,(-33,37,z+26 if upper else z-54),(66,12,28))
    for sign in (-1,1):
        for h in (34,48):
            c.cut(saddle,(-34 if sign<0 else 16,Y-HALF-1.5,z+w*h-3),(18,2*HALF+1.5,6))
            c.hole(saddle,(sign*25,36,z+w*h),3,7,'Y')
            shoe=tier+' belt shoe '+('left ' if sign<0 else 'right ')+str(h)
            c.box(shoe,(sign*24.5-8,Y-HALF-1.5,z+w*h-2.9),(16,1.5,5.8),SHAFT,side)
            steel(c,shoe)
            source(c,'shoe','Saddle belt clamp shoe','316L · 16 × 5.8 × 1.5',
                   'Deburr all four edges. Slip a shoe in front of each belt end to spread the M3 clamping load.',
                   8,[shoe],Slot='6 × 2.78 mm')
    source(c,'saddle','Interchangeable EDM head saddle','Acetal · 66 × 40 × 80',
           'Mirror the saddle vertically for the lower tool. Mill four end slots and tap the M3 belt clamps. Fit pressure shoes under the screws.',
           2,[saddle],Interface='4 × M4 taps on 50 × 32 mm, 9 mm deep',Clamps='Two belt levels at 14 mm pitch')
    for s,name in [(-1,'A' if upper else 'C'),(1,'B' if upper else 'D')]:
        route(c,name,s,w,d,z,side,travel,anchors)
    for (s,t),name in anchors.items():
        if t:
            source(c,'bracket-'+tier.lower()+str(s+1)+str(t+1),name,'Acetal · 98 × 50 × 52',
                   'Fasten the stretcher first. Register on the corner post, tap the inner cheek M5 and lock the rail with an M4 set screw.',1,[name],
                   Rod='Ø12 mm',Post='16 × 20 mm slot')
        else:
            source(c,'truck-'+tier.lower()+str(s+1),name,f'Acetal · {d-164} × 46 × 52',
                   'Press the two H bushings into the through bore. Set the paired idler pin seats normal to the belt planes.',
                   1,[name],Shafts='Ø12 on 30 mm pitch',Bushes='2 × 20 mm')


def rotation(c,key,label,point,drivers,parent='base'):
    for i,(source_key,ratio) in enumerate(drivers):
        axis='belt_'+key+('_frame' if i+1<len(drivers) else '')
        if i+1<len(drivers):c.frames.add(axis)
        c.joint(axis,label+(' reference' if axis in c.frames else ' turn'),'Z',point,
                [v*ratio for v in c.joints[source_key]['values']],parent=parent)
        c.couplings[axis]=source_key
        parent=axis
    return parent

def drive(c,key,s,x,y,z,base,axis):
    wet=key in ('C','D')
    face=330 if wet else z+16
    plate=key+' motor bridge'
    low=abs(x)-23
    c.box(plate,(low if s>0 else -255,y-23,face-6),(255-low,46,6),ALLOY)
    c.hole(plate,(x,y,face-7),22.4,8)
    for dy in (-6,6):
        c.hole(plate,(245 if s>0 else -256,(-143 if not wet else 143)+dy,face-3),4,11,'X')
    name=key+' NEMA 17'
    c.box(name,(x-21.15,y-21.15,face),(42.3,42.3,40),MOTOR)
    c.join_cyl(name,(x,y,face-2),22,2,'Z')
    c.hole(name,(x,y,face-3),5.2,6)
    for dx in [-15.5,15.5]:
        for dy in [-15.5,15.5]:
            c.hole(plate,(x+dx,y+dy,face-7),3.5,8)
            c.hole(name,(x+dx,y+dy,face-1),3,5.5)
    shaft=key+' motor shaft'
    c.cyl(shaft,(x,y,face-24),5,24,SHAFT,'Z',axis)
    steel(c,shaft)
    source(c,'motor','CoreXY stepper · 42 mm','STEPPERONLINE 17HS15-1504S-X1',
           'Mount all four motors on the dry side. Use an isolated driver channel per motor and verify current and torque under load.',
           4,[name,shaft],False,Housing='42.3 × 42.3 × 40 mm',Mount='4 × M3 on 31 mm square')
    source(c,'mount-'+key.lower(),key+' motor seat','316L · 6 mm plate',
           'Clamp to the upright and align the shaft before locking. Register the NEMA pilot on the motor side.',
           1,[plate],Pilot='Ø22.4 mm',Fasteners='4 × M3×10 and 2 × M4×20')
    if wet:
        quill=key+' downshaft'
        c.cyl(quill,(x,y,44),8,260,SHAFT,'Z',axis)
        c.join_cyl(quill,(x,y,z-11),5,44-(z-11),'Z')
        steel(c,quill)
        sleeve=key+' shaft coupler'
        c.cyl(sleeve,(x,y,292),19,26,ALLOY,'Z',axis)
        c.hole(sleeve,(x,y,291),8,14)
        c.hole(sleeve,(x,y,304),5,15)
        for h in (298,312):c.hole(sleeve,(x,y-11,h),3,11,'Y')
        source(c,'quill-'+key.lower(),key+' stepped transmission shaft','AISI 304 · Ø8 h6 × '+str(315-z),
               'Turn the pulley journal concentric with both bearing seats. Grind the Ø8 shoulder and secure the coupling.',
               1,[quill],Root='Ø8 × 260 mm',Tip='Ø5 × '+str(55-z)+' mm')
        source(c,'coupler','Gantry shaft coupling','STEPPERONLINE MP1926-5-8',
               'Locate the compliant coupler above the upper bearing. Allow a 2 mm gap between the shaft ends.',
               2,[sleeve],False,Ends='Ø8 and Ø5',Envelope='Ø19 × 26 mm')
    pulley=key+' 16T drive'
    c.cyl(pulley,(x,y,z-3.7),2*(D-HALF),7.4,LINE,'Z',axis)
    for h in [-4.5,3.5]:c.join_cyl(pulley,(x,y,z+h),13,1,'Z')
    h=z-10.5 if wet else z+4.5
    c.join_cyl(pulley,(x,y,h),13,6,'Z')
    c.hole(pulley,(x,y,z-12),5.02,24)
    c.hole(pulley,(x,y-7,h+3),3,7,'Y')
    source(c,'pulley','16-tooth drive pulley','2GT-16T-5B-6 · double flange',
           'Lock on the 5 mm journal. Fit the boss on the exposed end on the lower stage. Use a stainless wet-duty part for the submerged pair.',
           4,[pulley],False,Pitch='2 mm × 16 teeth, 32 mm per turn',Bore='Ø5 mm',Land='7 mm for 6 mm belt')


def idler(c,key,x,y,z,w,rise,anchor,axis,parent,smooth):
    pulley=key+' pulley'
    c.ring(pulley,(x,y,z-3.7),2*(R-HALF),8,7.4,ALLOY if smooth else LINE,'Z',axis)
    for off in (-4.5,3.5):
        c.join_cyl(pulley,(x,y,z+off),16,1,'Z')
    c.hole(pulley,(x,y,z-5),8,10)
    race=key+' races'
    c.ring(race,(x,y,z-4.5),8,3.05,9,SHAFT,'Z',axis)
    steel(c,race)
    pin=key+' shoulder stud'
    low=min(z-w*(rise+8),z+w*5)
    c.cyl(pin,(x,y,low),3,rise+13,FRAME,'Z',parent)
    c.join_cyl(pin,(x,y,z+5 if w>0 else z-7),5,2,'Z')
    c.hole(anchor,(x,y,z-rise-9 if w>0 else z+rise-1),3,10)
    c.join_cyl(pin,(x,y,z-rise if w>0 else z+4.5),4.2,rise-4.5,'Z')
    source(c,'pin-'+str(rise),f'Idler shoulder stud · {rise:g} offset','316L · Ø5 bar',
           'Secure the M3 end in the carrier. Support the inner race on the integral spacer. Confirm clearance under the head.',
           8,[pin],Offset=f'{rise} mm from carrier to centre',Journal='Ø3 × 9.5 mm')
    source(c,'back-idler' if smooth else 'return-idler','Smooth belt-back idler' if smooth else '20-tooth return idler',
           'Smooth Ø11.45 × 7, Ø3 axle' if smooth else '2GT 20T · 3 mm bearing · 6 mm belt',
           'Select corrosion-resistant hardware with sealed bearings. Match the effective pitch radius of both idlers after measuring the belt.',
           4 if smooth else 12,[pulley,race],False,Pin='Ø3 mm',Pitch='Ø12.732 path',Flanges='Ø16 × 9 mm overall')


def route(c,key,s,w,d,height,xkey,ykey,seats):
    # s describes the side from which the belt leaves the saddle, t the
    # side of the bridge carrying its drive. Second belt mirrors the first.
    t=-w
    z=height+w*(34 if s<0 else 48)
    end=149 if t>0 else -134
    far=-130 if t>0 else 128
    mx=s*(d+R+D)
    p1=(s*d,Y+t*R)
    p2=(-s*d,Y-t*R)
    f1=(s*(d+2*D),far)
    f2=(-s*d,far)
    ratio=lambda n:[(xkey,-t*180/n),(ykey,-s*180/n)]
    spindle=rotation(c,key,key+' CoreXY',(mx,end,z),ratio(16))
    drive(c,key,s,mx,end,z,height,spindle)
    for i,(p,hand,side) in enumerate([(p1,s,0),(p2,-s,0),(f1,s,-t),(f2,-s,-t)]):
        name=key+(' out truck',' in truck',' return elbow',' cross elbow')[i]
        parent=ykey if i<2 else 'base'
        drivers=[(xkey,(1 if i==0 else -1)*t*9)] if i<2 else ratio(20)
        axis=rotation(c,key+str(i),name,(*p,z),drivers,parent)
        idler(c,name,*p,z,w,abs(z-height)-26,seats[hand,side],axis,parent,i==0)

    segments=[]
    color=TRACK if key in ('A','C') else '#285e69'
    def arc(label,p,r,sx,sy,parent='base'):
        name=key+' wrap '+label
        c.ring(name,(*p,z-3),2*(r+HALF),2*(r-HALF),6,color,'Z',parent)
        if sx:c.cut(name,(p[0]+(-10 if sx>0 else 0),p[1]-10,z-4),(10,20,8))
        if sy:c.cut(name,(p[0]-10,p[1]+(-10 if sy>0 else 0),z-4),(20,10,8))
        segments.append(name)
    arc('out',p1,R,s,-t,ykey)
    arc('drive',(mx,end),D,0,t)
    arc('turn',f1,R,s,-t)
    arc('cross',f2,R,-s,-t)
    arc('in',p2,R,-s,t,ykey)
    def line(label,axis,a,b,off,move=None,parent='base'):
        # a fixed relative to parent. b moves with the named input.
        name=key+' belt '+label
        length=abs(a-b)
        k=0 if axis=='X' else 1
        origin=[off-HALF,off-HALF,z-3]
        origin[k]=min(a,b)
        size=[2*HALF,2*HALF,6]
        size[k]=length
        c.box(name,origin,size,color,parent)
        segments.append(name)
        if move:
            sign=1 if b>a else -1
            c.flex.append(dict(body=name,axis=axis,move=move,sign=sign,anchor='min' if sign>0 else 'max'))
            param='Pose'+str(list(c.joints).index(move)+1)
            expr={'length' if k==0 else 'width':f'{length:.12g} mm '+('+' if sign>0 else '-')+' '+param}
            if sign<0:
                base=origin.copy()
                base[k]=f'{origin[k]:.12g} mm + '+param
                expr['corner']=base
            c.parts[name]['cycle_geometry']={0:expr}
            c.covers.append(name)
        return length
    length=pi*D+2*pi*R
    length+=line('out','X',p1[0],16*s,Y,xkey,ykey)
    length+=line('front','Y',end,p1[1],mx-s*D,ykey)
    length+=line('side','Y',end,far,mx+s*D)
    length+=line('back','X',f1[0],f2[0],far-t*R)
    length+=line('return','Y',far,p2[1],p2[0]-s*R,ykey)
    length+=line('in','X',p2[0],-16*s,Y,xkey,ykey)
    raw=ceil((length+40)/10)*10
    source(c,'belt-'+xkey,('Upper' if w>0 else 'Lower')+' CoreXY open belt',f'Gates LL2MR06 · {raw} mm rough cut',
           'Route the smooth back around the first truck pulley. Set matching preload at the saddle slots and trim excess. Verify dielectric compatibility of the wet belts.',
           2,segments,False,Pitch='2 mm',Width='6 mm',Path=f'{length:.2f} mm including the ends in the saddle')


def install(c):
    frame(c)
    for upper in (False,True):stage(c,upper)
    c.screws('m3-10',16,'Secure the four dry stepper motors to their seats.')
    c.use('flat-point-set-screw','m4-12','Recess into the corner blocks to lock each end of the longitudinal rails.',8)
    c.use('flat-point-set-screw','m4-6','Secure the transverse rails in the trucks. Fit from the outer face.',8)
    c.use('flat-point-set-screw','m3-4','Clamp the belt ends against individual shoes and lock each pulley boss.',12)
    c.specs.update({'Portal stroke':'200 × 100 mm XY and UV mechanical envelope',
                    'Motion conversion':'Two open 2 mm pitch belts per level. Each 16-tooth drive advances 32 mm per revolution.',
                    'Motor angles':'Degrees positive about Z. A = 11.25(U+V), B = 11.25(U−V), C = 11.25(Y−X), D = −11.25(X+Y), coordinates in mm.'})
    c.seat.update({'Portal datum':'Head back at Y22. M4 rectangle 50 × 32 mm on Z70 and Z260. Limit taper to the guide aperture.',
                   'Belt preview':'Use Cycle 0 to 100 for variable spans. Use Inside for free drag in SolidCraft to hide spans that depend on the cycle.',
                   'Wet stage':'Have the supplier approve immersed bearings, pulley materials and belt compound. Isolate motors from splash.'})
