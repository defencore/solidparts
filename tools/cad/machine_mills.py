"""A fixed-bridge mill with interchangeable 3-, 4- and 5-axis tooling.

The top of the Y table is Z0. All fixture and spindle dimensions are
relative to this datum, even when the bridge height changes.
"""
from itertools import product

from cell import Cell
from cell_axis import Rail
from cell_tools import milling

FRAME, BEAM, BLUE = '#394e62', '#506b84', '#2784a3'
IRON, SILVER, BLACK = '#869aaa', '#c1cdd6', '#283443'
BRASS, ORANGE = '#cb9e58', '#e57e38'
STEPPER = 's57p3-82-47p14-38p1-1p6-4p8-5p2-8-21-15-0p5-0'
TABLE_HOLES = list(product((-200,-100,100,200), (-75,75)))


def made(c, slug, name, size, note, body, qty=1):
    slug='mill-'+slug
    c.machined.add(slug)
    c.stock(slug,name,size,note,qty,bodies=[body],specs={'Blank':size},seat={'Installation':note})


def stock(c, slug, name, size, note, bodies, qty=1, **specs):
    c.stock('mill-'+slug,name,size,note,qty,bodies=bodies,specs=specs or {'Type':size})


class Way(Rail):
    """u is travel, v is across the rails, w is out from the rail seat.

    The nut and motor centers are at w=1, the support feet at −24,
    and the truck faces at +28. The X and Z stages face the operator.
    """
    def __init__(self,c,axis,origin,parent,path):
        super().__init__(c,axis,origin,{'X':'XZY','Y':'YXZ','Z':'ZXY'}[axis])
        self.sign=1 if axis=='Y' else -1
        self.group=axis.lower()
        self.parent=parent
        self.axis=axis
        self.label={'X':'Bridge traverse','Y':'Work table','Z':'Quill slide'}[axis]
        c.joint(self.group,axis+' '+self.label,axis,self.point(0,0,1),path,'slider',parent)

    def point(self,u,v,w):
        return super().point(u,v,w*self.sign)

    def box(self,name,u,v,w,length,width,height,color,group):
        return super().box(name,u,v,w if self.sign>0 else w+height,length,width,height,color,group)

    def cut(self,name,u,v,w,length,width,height):
        super().cut(name,u,v,w if self.sign>0 else w+height,length,width,height)

    def drill(self,body,u,v,w,d,depth):
        self.hole(body,u,v,w if self.sign>0 else w+depth,d,depth)

    def rail(self,side,length,v,bed,stations):
        """HGR15R mounting section, with four circular races and a relieved sole.

        Catalog installation dimensions are exact. Groove radii and undercuts
        are representative, not grind specifications for manufacturing a rail.
        """
        a=length/2
        guide=self.box('Rail '+side,-a,v-7.5,0,length,15,15,SILVER,self.parent)
        self.cut(guide,-a-1,v-4,-1,length+2,8,1.4)
        for flank in (-1,1):
            self.cut(guide,-a-1,v+flank*6.8-1.45,4,length+2,2.9,4.1)
            for w in (8.1,13.3):
                self.hole(guide,-a-1,v+flank*7.8,w,3.2,length+2,0)
        for u in stations:
            self.drill(guide,u,v,-1,4.5,17)
            self.drill(guide,u,v,9.7,7.5,6)
            self.drill(bed,u,v,-14,4,15)
        return guide

    def truck(self,tag,u,v,plate):
        """HGH15CA on a 26 mm square. The overhanging lips clear the rail
        waist but retain the carriage across the width of the guide."""
        shoe=self.box('Block '+tag,u-19.7,v-17,4.3,39.4,34,23.7,IRON,self.group)
        self.cut(shoe,u-21,v-7.6,7.6,42,15.2,7.5)
        self.cut(shoe,u-21,v-5.5,4,42,11,4)
        self.cut(shoe,u-21,v-6,27.5,42,12,1)
        bodies=[shoe]
        for label,start in [('A',u-30.7),('B',u+19.7)]:
            cap=self.box('Return '+tag+label,start,v-16.7,4.5,11,33.4,22.4,BLUE,self.group)
            self.cut(cap,start-1,v-7.65,4,13,15.3,11.2)
            self.hole(cap,start-1,v,20.3,4,13,0)
            bodies.append(cap)
        for du,dv in product((-13,13),repeat=2):
            x,y=u+du,v+dv
            self.drill(shoe,x,y,23,4,6)
            # M4 × 20 retains 4.5 mm in a 5 mm tapped hole. Both the
            # recessed and the full-height lands of the X saddle are drilled
            # from the front to the same fixed distance from the block face.
            top=76 if self.axis=='X' else 48
            self.drill(plate,x,y,27,4.5,top-26)
            self.drill(plate,x,y,43.5,8,top-42.5)
        return bodies

    def guides(self,length,offset,bed,plate):
        a=length/2
        assert max(abs(t) for t in self.c.joints[self.group]['values']) + 40 + 30.7 < a
        count=1+(length-12)//60
        end=(length-(count-1)*60)//2
        assert 6<=end<=54
        stations=[-a+end+60*i for i in range(count)]
        for side,v in [('L',-offset),('R',offset)]:
            guide=self.rail(side,length,v,bed,stations)
            for i,u in enumerate((-40,40),1):
                shoe=self.truck(side+str(i),u,v,plate)
        sku='hgr15-'+str(length)
        stock(self.c,sku,f'HGR15 profile rail · {length} mm',f'HIWIN HGR15R · H · {length} mm',
              f'Order cut to size, {end} mm from each end to the first hole. Align the {self.axis} pair at {2*offset} mm centers.',
              [guide],2,Mounting='Ø4.5 through, Ø7.5 × 5.3 counterbore',Section='15 × 15 mm',
              Pattern=f'{count} holes on 60 mm pitch, E1 = E2 = {end} mm')
        self.c.orders['mill-'+sku]=f'HIWIN HGR15R4000H (5-001920), cut to {length} mm, E1/E2 {end} mm'
        self.c.screws('m4-20',count*2,
                      f'{self.axis} rails use {2*count} screws with 10.3 mm thread engagement in the bed.')
        if self.axis=='Y':
            stock(self.c,'hgh15','Square guide carriage','HIWIN HGH15CAZAH',
                  'Fit four blocks per axis on paired H-grade rails. Set carriage centers 80 mm apart on each rail.',
                  shoe,12,Height='28 mm including rail',Fixing='4 × M4 × 5 deep on 26 × 26 mm',
                  Envelope='61.4 × 34 mm, 39.4 mm steel body',Preload='ZA')
            self.c.orders['mill-hgh15']='HIWIN HGH15CAZAH (5-001624)'
            self.c.screws('m4-20',48,'Four per carriage. Leave 15.5 mm grip under each Ø8 counterbore.')

    def feed(self,length,plate):
        from machine_feed import install
        self.plate=plate
        drive=self.motor(self.group,'screw input',(0,0,1),5,reverse=True)
        self.c.couplings[self.group]=drive
        install(self,drive,length,3 if self.axis=='Y' else 0)
        self.drill(plate,-17.5,0,27,12,52)

    def bed(self,name,span,width,depth,length,color):
        """Machine a central trough without disturbing the rail datums."""
        plate=self.box(name,span[0],-width/2,-depth,span[1]-span[0],width,depth,color,self.parent)
        self.cut(plate,span[0]-1,-38,-24,span[1]-span[0]+2,76,25)
        self.cut(plate,length/2+2,-38,-30,span[1]-length/2,76,7)
        self.base,self.depth=plate,depth
        return plate


def platform(c,height,x,y,z):
    # A pair of uprights carries a one-piece fixed bridge. Keep the spindle
    # center over the table center, including when swapping rotary fixtures.
    table=Way(c,'Y',(0,0,-48),'base',y)
    base=table.bed('Base',(-235,260),720,54,400,FRAME)
    bridge=Way(c,'X',(0,174,height),'base',x)
    beam=bridge.bed('Cross beam',(-350,350),220,78,500,FRAME)
    for x0,y0 in product((-330,330),(-200,95)):
        c.hole(base,(x0,y0,-103),11,56)
    made(c,'base','Slotted machine bed','720 × 495 × 54 mm · tooling plate',
         'Face both Y rail seats together. Counterbore the eight upright holes from below. Use the four Ø11 outer holes to anchor the bed to a flat bench.',base)
    made(c,'bridge','Slotted bridge beam','700 × 220 × 78 mm · tooling plate',
         'Face the rail lands and mill the screw channel. Bore the Ø15 access wells from the top and finish the Ø9 clearance holes from underneath.',beam)
    for side,x0 in [('Left',-310),('Right',310)]:
        column=side+' column'
        c.box(column,(x0-40,137,-48),(80,115,height-62),BEAM)
        # The bolt line clears the back-drilled motor seat at X = 287.
        # The two accesses face away from the joint at each column end.
        for xp,yp in product((303,335),(215,240)):
            xp=xp if x0>0 else -xp
            c.hole(column,(xp,yp,-49),8,25)
            c.hole(column,(xp,yp,height-134),8,25)
            c.hole(base,(xp,yp,-103),9,56)
            c.hole(base,(xp,yp,-103),15,30)
            c.hole(beam,(xp,yp,height-111),9,27)
            c.hole(beam,(xp,yp,height-85),15,196)
    made(c,'column-'+str(height),'Matched bridge upright',f'80 × 115 × {height-62} mm · tooling plate',
         'Finish as a pair. Tap M8 × 1.25 at both ends on 32 × 25 mm centers. Mirror the second upright so the 15 mm edge margin faces outward.',column,2)
    c.screws('m8-45',16,'Four per upright end. Leave a 25 mm grip below the Ø15 access bores for 20 mm thread engagement.')
    c.box('Fixture plate',(-250,-110,-20),(500,220,20),SILVER,'y')
    for u,v in TABLE_HOLES+list(product((-225,-150,-50,50,150,225),(-75,0,75)))+[(0,-75),(0,75)]:
        c.hole('Fixture plate',(u,v,-15),6,16)
    made(c,'table','M6 modular fixture plate','500 × 220 × 20 mm · 6082-T6',
         'Indicate parallel to Y. Tap M6 × 1 to 15 mm depth on selected 25 mm grid points. Rotary fixture centers are X ±100 and ±200, Y ±75.',
         'Fixture plate')

    table.guides(400,135,base,'Fixture plate')
    table.feed(400,'Fixture plate')

    quill=Way(c,'Z',(0,98,height),'x',z)
    slide=quill.bed('Saddle',(-165,210),176,48,300,BEAM)
    made(c,'saddle','Cross slide saddle','176 × 48 × 375 mm · 6082-T6',
         'Square both sides. Finish the X block seats from the front. Bolt to the X blocks before fitting the Z rails and ball screw.',slide)
    bridge.guides(500,85,beam,slide)
    bridge.feed(500,slide)
    c.box('Head plate',(-88,50,height-149),(176,20,240),BLUE,'z')
    quill.guides(300,65,slide,'Head plate')
    quill.feed(300,'Head plate')
    made(c,'head','Spindle carrier','176 × 20 × 240 mm · 6082-T6',
         'Drill to suit four Z sliders and counterbore the two M6 clamp holes on 60 mm centers from the back before assembly.', 'Head plate')
    c.covers+=['Fixture plate',slide,'Head plate']


def spindle(c,tip):
    """AMB 06082701 mounting envelope. The rear face is 280 mm from
    the nut face and 252.2 / 228.2 mm from the two collar shoulders.
    Reuse the library tool, collet and moving internals. The casing and
    ventilation features approximate the supplier's external envelope.
    """
    face=tip+30
    c.joint('spin','ER16 spindle','Z',(0,0,tip),[90*i for i in range(len(c.phases)+1)],parent='z')
    c.ring('Clamping neck',(0,0,face+27.8),43,16.1,24,SILVER,group='z')
    c.cone('Front bearing',(0,0,face+51.8),48,71.4,18,IRON,'z')
    c.hole('Front bearing',(0,0,face+51),16.1,20)
    c.ring('Fan casing',(0,0,face+69.8),71.4,56,32,BLACK,group='z')
    c.ring('Windings',(0,0,face+101.8),67,44,87,FRAME,group='z')
    c.cyl('Rear cap',(0,0,face+188.8),67,91.2,BLACK,group='z')
    for side in (-1,1):
        for body,z,d,h in [('Front bearing',51.8,33.55,18),('Fan casing',69.8,33.55,32),
                           ('Windings',101.8,30,87),('Rear cap',188.8,30,91.2)]:
            c.cut(body,(d if side==1 else -d-6,-36,face+z-1),(6,72,h+2))
        for k in range(4):
            c.cut('Fan casing',(-23,27 if side==1 else -37,face+74+k*6),(46,10,3))
            c.cut('Rear cap',(-19,26 if side==1 else -35,face+198+k*6),(38,9,3))
    tool=milling()
    # The nose projects 1.8 mm farther than in the short demonstration
    # spindle. Preserve the nut and cutter datums while extending the shaft.
    tool.join_cyl('Rotor',(0,0,198),24,2.8)
    for name in ('Rotor','Impeller','Nut','Collet','Cutter'):
        c.parts[name]=tool.parts[name]
        offset=247.8 if name in ('Rotor','Impeller') else 246
        c._edit(name,'move',axis=[1,0,0],angle=180,translate=[0,0,tip+offset])
    c.covers+=tool.covers
    c.stock('mill-amb-1050','ER16 milling motor · 280 mm','AMB 1050 FME-P · 06082701',
            'Order the 230 V ER16 motor. Keep the balanced nut and substitute the listed 6 mm collet for the supplied 8 mm collet.',
            bodies=['Clamping neck','Front bearing','Fan casing','Windings','Rear cap','Rotor','Impeller','Nut'],
            specs={'Motor':'1050 W','Length':'280 mm to nut face','Body envelope':'67.1 × 71.4 mm'},
            seat={'Collar':'Ø43 × 24 mm','Nut face to collar':'27.8 mm','Tool system':'ER16'})
    c.orders['mill-amb-1050']='AMB 1050 FME-P 230 V · 06082701'
    c.purchases.extend(r for r in tool.purchases if r['item'] in ('er16-collet-six','trim-cutter-six'))


def head(c,tip):
    spindle(c,tip)
    mount='Split neck mount'
    middle=tip+69.8
    c.box(mount,(-40,-38,middle-9.5),(80,88,19),ORANGE,'z')
    c.hole(mount,(0,0,middle-10.5),43.05,21)
    c.cut(mount,(-1,-39,middle-10.5),(2,40,21))
    c.hole(mount,(-41,-30,middle),5.5,41,'X')
    c.hole(mount,(0,-30,middle),5,24,'X')
    c.cut(mount,(-41,-39,middle-10.5),(27,15,21))
    for x in (-30,30):
        c.hole(mount,(x,30,middle),6,21,'Y')
        c.hole('Head plate',(x,49,middle),6.6,22,'Y')
        c.hole('Head plate',(x,62,middle),11,9,'Y')
    made(c,'clamp43','Split Euro neck clamp','80 × 88 × 19 mm · 6082-T6',
         'Bore Ø43.05 before cutting the 2 mm slit. Tap the right ear M5. Center the 19 mm band on the 24 mm neck.',mount)
    c.screws('m6-25',2,'Recess both rear mounting heads for a 12 mm grip through the head plate.')
    c.screws('m5-30',1,'Cross screw for the split neck mount. Verify bottom clearance before tightening.')


def coupon(c):
    name='Setup blank'
    c.box(name,(-120,-90,0),(240,180,12),BRASS,'y')
    for u,v in product((-100,100),(-75,75)):
        c.hole(name,(u,v,-1),6.6,14)
        c.hole(name,(u,v,5),11,8)
    made(c,'blank','Four-hole setup blank','240 × 180 × 12 mm · POM',
         'Drill Ø6.6 on a 200 × 150 mm rectangle and recess Ø11 × 7 mm to keep the screw heads below the surface.',name)
    c.screws('m6-16',4,'Mount the example blank directly to the tapped fixture plate.')


def fixture(c,count):
    """Mount the independent fixture as a descendant of the work table.

    The fixture has its own exploded BOM in the catalog. Keeping its original
    names makes individual drive and seating instructions usable here too.
    """
    from machine_fixtures import indexer, trunnion
    rotary=indexer() if count==4 else trunnion()
    c.use(rotary.slug,'default','Mount the complete rotary fixture on eight M6 positions. Its own parts list includes the attachment screws.')
    stops=[0,0,1,1,2,3,4,4,0]
    for key,j in rotary.joints.items():
        c.joint(key,j['name'],j['axis'],j['origin'],[j['values'][i] for i in stops],
                j['kind'],'y' if j['parent']=='base' else j['parent'])
    for name,part in rotary.parts.items():
        assert name not in c.parts,name
        if part['group']=='base':
            part['group']='y'
        c.parts[name]=part
    c.couplings.update(rotary.couplings)
    c.covers+=rotary.covers
    if count==4:
        # Center drill at the outboard end. The longitudinal flat tracks the
        # first machining setup as the index motor turns the shaft.
        name='Indexed shaft'
        c.cyl(name,(-40,0,90),24,165,BRASS,group='spindle')
        c.cut_cone(name,(-40,0,250),.91,7.837,6)
        c.rotate(name,90,'Y',(-40,0,90))
        c.cut(name,(-15,10,76),(122,5,28))
        made(c,'shaft-blank','Indexing example shaft','Ø24 × 165 mm · POM',
             'Center drill the right end to suit the live point. Grip 20 mm in the jaws. The longitudinal flat identifies the initial angular datum.',name)
    else:
        name='Flanged blank'
        c.cyl(name,(0,0,150),72,12,BRASS,group='turntable')
        c.join_cyl(name,(0,0,161),36,61)
        c.cut(name,(-20,14,178),(40,6,45))
        for x,y in product((-20,20),repeat=2):
            c.hole(name,(x,y,149),6.6,14)
        made(c,'boss-blank','Flanged indexing blank','Ø72 × 72 mm · POM',
             'Turn a Ø36 post leaving a 12 mm base. Drill four Ø6.6 holes on a 40 mm square. The milled flat shows C rotation.',name)
        c.screws('m6-20',4,'Fix the flanged blank to the C faceplate with 8 mm thread engagement.')


def mill(count):
    title,work,range_x,tip,rotary,cycle={
        3:('Fixed-bridge XYZ mill','Face and pocket flat polymer parts or tooling boards.',
           (-135,135),76,'Clamp a 240 × 180 × 12 mm setup plate directly to the table.',
           ['Clear blank','Approach','Trace long side','Cross feed','Trace opposite side','Retract','Park table','Return to datum']),
        4:('Four-axis indexing mill','Index a shaft for flats, cross holes and features on opposite faces.',
           (-5,85),166,'The X-axis chuck rotates a Ø24 shaft in 90° steps. Lock the live center before machining and retract only after lifting the head.',
           ['Lift clear','Index 90°','Approach flat','Traverse and index','Retract and unwind','Release center','Park table','Seat center']),
        5:('Five-axis trunnion mill','Orient a short flanged part for angled holes or access to neighboring faces.',
           (-35,35),286,'A tilts the cradle about X. C rotates the work about the local table normal. Both rotary inputs remain independent of XYZ.',
           ['Lift clear','Tilt cradle','Approach first face','Rotate C','Coordinate A and C','Level the cradle','Park table','Return to datum'])
    }[count]
    travel=range_x[1]-range_x[0]
    c=Cell('cnc-mill-'+str(count),title,
           'A fixed bridge carries the X saddle and Z spindle. The Y table moves the work. '+rotary,work,
           'Drive any XYZ screw one turn for 5 mm of positive stage travel. Positive Y moves the part toward the bridge, so relative tool motion is reversed. '
           'The study is a slowed air pass. The shaft and collet rotate as one. XYZ limits retain clearance over the illustrated blank. '
           'Set actual offsets, tool reach and limits for the intended work. BK and BF bearing cages orbit with the screw. Ball spin, internal rail returns and the helical screw race are omitted. The holes show nominal thread diameters. '
           'Confirm stiffness, preload and mount details before fabrication. Supply controls, limit switches and a Z holding device.',
           ['CNC','TBI','SFNU01605-4','SFU1605','HGR15','HGH15CA','ER16',str(count)+'-axis','фрезерний верстат','ЧПК','фрезер', {3:'XYZ',4:'четверта вісь',5:'п’ятиосьовий'}[count]])
    c.phases=cycle
    c.covers=[]
    c.couplings={}
    c.machine=dict(area=f'{travel} × 180 × 120 mm',drive='TBI SFNU01605-4 · NEMA 23',application=f'{count}-axis milling')
    c.specs={'XYZ study span':c.machine['area'],'Spindle':'AMB 1050 FME-P · ER16 · Ø6 cutter',
             'Tool tip above table':f'{tip-60}–{tip+60} mm','Mechanical X range':'−135 to +135 mm',
             'Study X limits':f'{range_x[0]} to +{range_x[1]} mm','Linear input':'5 mm/rev · 40 full steps/mm'}
    c.seat={'Fixture plate':'500 × 220 × 20 mm, selected M6 positions on 25 mm grid',
            'Guides':'HIWIN HGR15R lengths X500, Y400, Z300 mm','Spindle neck':'Ø43 × 24 mm','Blank':rotary}
    c.steps=[
        'Face the bed and upright ends. Bolt the bridge onto the matched pair and indicate the cross beam parallel to the table.',
        'Align one rail per axis, then use the carriages to set its twin. Set Y at 270 mm, X at 170 mm and Z at 130 mm centers.',
        'Seat each screw between the fixed and floating supports. Align its carrier throughout the stroke before tightening the flange and motor.',
        'Fit the table, X saddle and head plate in that order. Tram the spindle and measure the fitted tool projection.',
        rotary,
        'Check both travel extremes with the spindle disabled. Establish work zero separately from the study datum.']
    x1,x2=range_x
    x=[0,x1,x1,x2,x2,x1,0,0,0] if count==3 else [0,x1,x1,0,x2,x2,0,x1,0]
    y=[0,90,65,65,-65,-65,-90,0,0] if count==3 else [0,90,20,0,0,-20,-90,0,0]
    z=[0,60,-60,-60,-60,30,60,30,0] if count==3 else [0,60,30,-60,-60,60,60,30,0]
    platform(c,tip+185,x,y,z)
    head(c,tip)
    if count==3:
        coupon(c)
    else:
        fixture(c,count)
    from machine_mill_services import install
    install(c,tip)
    return c


def designs():
    for count in (3,4,5):
        yield mill(count)
