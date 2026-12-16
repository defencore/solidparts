"""Robot external axes and rotary actuators, measured in mm and degrees.

The installation datums in the individual records take precedence over generic
envelopes. A positioner is procured as a machine, including its own motors,
gear units, bearings and internal hardware. Do not derive a drilling drawing
or a load rating from a cell layout.
"""
from math import acos, cos, pi, sin, tan
from cell import Cell

CAST, CAP, DARK, BRIGHT = '#d85b24', '#435364', '#273342', '#c0c9d1'
STEEL, GOLD, BLUE = '#8295a8', '#dc9422', '#267e9f'
BASE = 'base'
PLAN = ('The base, drives and fixture holes are layout envelopes. Transfer the anchor and fixture patterns '
        'from the approved machine drawing. Provide the workholding, compatible external-axis controller, '
        'cable set and cell guarding. Check the loaded sweep, inertia and offset moment separately.')


def product(slug, title, description, task, setup, tags, stock, name, code, order, details, mounting):
    c = Cell(slug, title, description, task, setup, tags=tags)
    c.specs.update(details)
    c.seat.update(mounting)
    c.stock(stock, name, code, order, specs=details, seat=mounting)
    return c


def inside(c, covers, links, explanation):
    """Keep the installed envelope distinct from the example section."""
    c.covers = covers
    c.couplings = links
    c.principle += ' '+explanation
    c.principle += ' Hide '+', '.join(covers)+'.' if covers else ' Hide the surrounding bearing housings to inspect the shafts.'
    c.principle += ' Internal shapes and drive layouts illustrate the operating principle only. Confirm the production design with the supplier.'


def wheel(c, name, y, z, thickness, module, teeth, clock, bore, color, group):
    """Low-poly involutes with relieved tips and backlash for demonstration."""
    r = teeth*module/2
    pressure = pi/9
    base = r*cos(pressure)
    start = max(base, r-1.23*module)
    end = r+.83*module
    side = []
    for i in range(4):
        rad = start+(end-start)*i/3
        a = acos(min(1,base/rad))
        width = (pi/2-.125)/teeth + tan(pressure)-pressure - (tan(a)-a)
        side.append((rad,width))
    if start > r-1.23*module:
        side.insert(0,(r-1.23*module,side[0][1]))
    outline = []
    for k in range(teeth):
        center = clock+2*pi*k/teeth
        for sign,flank in ((-1,side),(1,reversed(side))):
            for rad,half in flank:
                az = center+sign*half
                outline.append([rad*cos(az),y+rad*sin(az)])
    c.profile(name,outline,z,thickness,color,group)
    c.hole(name,(0,y,z-1),bore,thickness+2)
    if teeth >= 40:
        circle(c,name,(0,y,z-1),r+bore*.5,(r-bore*.5)*.42,thickness+2,5)


def spindle(c, output, at, end, outside, bore, housings):
    """Expose each actuator's output shaft on its own independent joint."""
    if not getattr(c,'covers',[]):
        inside(c,[],{},'Drive the illustrated coupling shafts independently. A shaft and its bolted output move one to one. The upstream motor reduction is not modeled.')
    j=c.joints[output]
    key='shaft_'+output
    axis='X' if j['axis'][0] else 'Z'
    c.joint(key,j['name']+' shaft',axis,at,j['values'],parent=j['parent'])
    c.couplings[output]=key
    i='XYZ'.index(axis)
    depth=end-at[i]
    start=list(at)
    start[i]-=1
    for case in housings:
        c.hole(case,start,outside+3,depth+2,axis)
        if case not in c.covers:
            c.covers.append(case)
    body=j['name']+' coupling'
    c.ring(body,at,outside,bore,depth,GOLD,axis,key)
    # A longitudinal keyway makes rotation visible even at a bare shoulder.
    corner=list(start)
    corner[(i+1)%3]+=outside*.46
    corner[(i+2)%3]-=outside*.04
    size=[outside*.08]*3
    size[i]=depth+2
    c.cut(body,corner,size)


def circle(c, name, origin, pcd, diameter, depth, count, axis='Z', offset=0):
    a = 'XYZ'.index(axis)
    for i in range(count):
        angle = 2*pi*(i/count + offset/360)
        p = list(origin)
        p[(a+1)%3] += round(pcd*.5*cos(angle), 8)
        p[(a+2)%3] += round(pcd*.5*sin(angle), 8)
        c.hole(name, p, diameter, depth, axis=axis)


def anchor(c, name, center, size, hole, edge, group=BASE):
    x, y, z = center
    w, d, t = size
    c.box(name, (x-w/2, y-d/2, z), size, CAP, group=group)
    for i in (-1, 1):
        for j in (-1, 1):
            c.hole(name, (x+i*(w/2-edge), y+j*(d/2-edge), z-1), hole, t+2)


def pallet(c, name, center, diameter, bore, depth, group, count=8, axis='Z'):
    """Faceplate with a radial clocking mark. Circle is a fixture example."""
    x, y, z = center
    c.ring(name, center, diameter, bore, depth, BRIGHT, axis=axis, group=group)
    start = (x-1,y,z) if axis=='X' else (x,y,z-1)
    circle(c,name,start,.76*diameter,diameter*.04,depth+2,count,axis,180/count)
    if axis=='Z':
        c.cut(name,(x+diameter*.4,y-diameter*.012,z+depth*.7),
              (diameter*.11,diameter*.024,depth*.4))
    else:
        c.cut(name,(x-1,y+diameter*.4,z-diameter*.012),
              (depth+2,diameter*.11,diameter*.024))


def vertical_base(c, z, bore, output):
    c.joint('motor','Indexer pinion','Z',(0,300,z-84),[-3*v for v in c.joints[output]['values']])
    inside(c,['Servo','Reduction case','Bearing rim','Pedestal','Foundation'],{output:'motor'},
           'Inspect the underside. In this illustrative final stage a 15-tooth pinion drives the 45-tooth hollow output in reverse. The upstream servo gearhead is simplified.')
    anchor(c,'Foundation',(0,0,0),(660,620,36),26,50)
    c.hole('Foundation',(0,0,-2),bore,40)
    c.ring('Pedestal',(0,0,36),436,bore,z-170,CAST)
    c.ring('Reduction case',(0,0,z-134),510,bore,105,CAP)
    c.ring('Bearing rim',(0,0,z-29),488,155,29,STEEL)
    # External drive and terminal on the back of the pedestal.
    c.join_box('Pedestal',(-95,190,62),(190,30,z-200))
    c.join_box('Pedestal',(-115,-228,92),(230,50,z-262))
    c.box('Service cover',(-93,-237,105),(186,9,z-290),CAP)
    c.box('Servo',(-80,220,96),(160,160,z-230),DARK)
    c.box('Motor terminal',(-40,380,121),(80,103,88),STEEL)
    c.join_box('Reduction case',(-92,210,z-134),(184,185,104))
    c.hole('Reduction case',(0,0,z-120),470,78)
    c.hole('Reduction case',(0,0,z-43),155,16)
    c.hole('Reduction case',(0,300,z-120),170,78)
    c.hole('Reduction case',(0,300,z-135),63,18)
    c.hole('Servo',(0,300,115),110,z-247)
    c.cyl('Motor rotor',(0,300,116),108,z-254,BRIGHT,group='motor')
    c.cyl('Gearhead spindle',(0,300,z-138),60,82,STEEL,group='motor')
    wheel(c,'Servo pinion',300,z-116,60,10,15,-pi/2+pi/15,60,GOLD,'motor')
    wheel(c,'Table wheel',0,z-116,60,10,45,pi/2,bore,BLUE,output)
    c.ring('Table spindle',(0,0,z-56),150,bore,56,STEEL,group=output)


def rotary_dial():
    c = product('fixture-dial','Vertical fixture turntable',
        'A powered faceplate indexes a nest around a fixed vertical axis. The center passage carries fixture services.',
        'Keep a robot camera fixed while presenting the four sides of a valve body for inspection.',
        'Put the work datum over the spindle and align the camera to the first dwell. This cycle uses an unrestricted table with no hose bundle across the rotary joint. '+PLAN,
        ['rotary indexer','four station','поворотний стіл','зовнішня вісь','позиціонер'],
        'kp1-v500','Vertical servo positioner','KUKA KP1-V500',
        'Specify the vertical floor unit without a turning-range-limited energy supply for this continuous cycle.',
        {'Process':'Four 90° indexes with an inspection dwell after each index','Axis':'Vertical servo'},
        {'Face height':'705 mm','Through passage':'60 mm','Nest':'Centered above the vertical datum'})
    c.joint('dial','Fixture rotation','Z',(0,0,661),[0,90,90,180,180,270,270,360,360])
    c.phases=['Index side two','Inspect','Index side three','Inspect','Index side four','Inspect','Return home','Inspect']
    vertical_base(c,661,60,'dial')
    pallet(c,'Index plate',(0,0,661),540,60,44,'dial')
    circle(c,'Index plate',(0,0,660),288,18,46,4)
    return c


def load_changer():
    c = product('station-changer','Two-station pallet exchange',
        'A servo swings two opposed work plates through half a turn. Both nests remain level throughout the exchange.',
        'Alternate two 1,200 × 800 mm fixtures between robotic seal dispensing and a separate pallet transfer station.',
        'Clear the table before each transfer. Move through −180° and reverse to unwind the energy supply. '
        'The twin decks represent the recommended work plates. Include them with the station order. '+PLAN,
        ['pallet change','shuttle table','роботизована комірка','зміна палет'],
        'kp1-v2t500','Twin work plate changer','KUKA KP1-V2T500 D2080',
        'Order the electrical station changer with two matching work plates or specify the equivalent decks separately.',
        {'Change':'180° out and back','Station pitch in layout':'900 mm'},
        {'Work plate':'2 × 1,200 × 800 mm','Deck elevation':'719 mm','Deck sweep in layout':'Ø2,081 mm before tooling'})
    c.joint('change','Station exchange','Z',(0,0,559),[0,0,-90,-180,-180,-90,0])
    c.phases=['Process A','Clear station A','Locate B','Process B','Clear station B','Locate A']
    vertical_base(c,559,100,'change')
    c.ring('Exchange hub',(0,0,559),510,100,30,CAST,group='change')
    for i,side in enumerate(('A','B')):
        x = (2*i-1)*340
        c.box('Runner '+side,(x-80,-800,589),(160,1600,85),CAST,group='change')
    c.box('Bridge',(-260,-150,589),(520,300,85),CAP,group='change')
    c.hole('Bridge',(0,0,587),100,90)
    for i,side in enumerate(('A','B')):
        y = (2*i-1)*450
        name = 'Work plate '+side
        c.box(name,(-600,y-400,674),(1200,800,45),STEEL if i else BRIGHT,group='change')
        for dx in (-510,-170,170,510):
            for dy in (-320,0,320):
                c.hole(name,(dx,y+dy,672),22,49)
    return c


def support(c, side, x, z, axis, back=False, y=0, group=BASE, deck=0, tag=''):
    """Stand with a driven (+X) or following (−X) plate. x marks the load plane."""
    s = 1 if back else -1
    w = 220 if back else 310
    mid = x+s*(100+w/2)
    body = tag+side
    c.box(body+' stand',(mid-w/2,y-198,deck),(w,396,z+175-deck),CAST,group=group)
    # Shallow access hatch on the visible face.
    c.box(body+' hatch',(mid-w*.37,y-212,deck+45),(w*.74,14,min(z-deck-75,400)),CAP,group=group)
    c.hole(body+' stand',(mid-w/2-1,y,z),95,w+2,axis='X')
    c.ring(body+' bearing',(x+min(s*100,s*35),y,z),348,90,65,CAP,axis='X',group=group)
    pallet(c,body+' flange',(x-35 if s<0 else x,y,z),315,90,35,axis,axis='X')
    if not back:
        c.box(body+' reducer',(mid-w/2-80,y-155,z-165),(80,310,330),DARK,group=group)
        c.cyl(body+' motor',(mid-w/2-238,y,z),185,158,STEEL,axis='X',group=group)
    return mid


def planetary(c, label, x, z, carrier):
    """Coaxial sun with three planets. PCDs 80 / 80 / 240, ring held."""
    x -= 410
    phases=c.joints[carrier]['values']
    c.joint('sun','Sun shaft','X',(x,0,z),[4*q for q in phases])
    inside(c,[label+' reducer',label+' motor',label+' stand',label+' bearing','Fixed annulus'],
           {carrier:'sun'},'Drive Sun shaft one revolution to advance the carrier 90 degrees. The three satellite centers orbit at the carrier speed. Each satellite turns −270 degrees relative to the carrier. The example planetary set shows pitch cylinders with a small display clearance and timing holes. Gear teeth and earlier reduction stages are omitted.')
    c.hole(label+' motor',(x-230,0,z),128,152,'X')
    c.hole(label+' reducer',(x-81,0,z),50,10,'X')
    c.hole(label+' reducer',(x-74,0,z),281,70,'X')
    c.hole(label+' reducer',(x-5,0,z),95,6,'X')
    c.cyl('Servo rotor',(x-229,0,z),125,145,GOLD,'X','sun')
    c.cyl('Input shaft',(x-84,0,z),45,53,BRIGHT,'X','sun')
    c.ring('Fixed annulus',(x-72,0,z),280,240.2,43,DARK,'X')
    c.ring('Sun wheel',(x-71,0,z),79.8,45,40,GOLD,'X','sun')
    c.hole('Sun wheel',(x-72,30,z),10,43,'X')
    c.cyl('Planet carrier',(x-27,0,z),210,20,BLUE,'X',carrier)
    c.hole(label+' bearing',(x+309,0,z),92,67,'X')
    c.ring('Output quill',(x-7,0,z),90,60,390,BRIGHT,'X',carrier)
    for i in range(3):
        a=i*2*pi/3
        y, dz=80*cos(a), z+80*sin(a)
        key='planet'+str(i+1)
        title='Planet '+str(i+1)
        c.joint(key,title+' spin','X',(x,y,dz),[-3*q for q in phases],parent=carrier)
        c.couplings[key]='sun'
        c.cyl(title+' pin',(x-71,y,dz),24,44,BRIGHT,'X',carrier)
        c.ring(title,(x-71,y,dz),79.8,24.4,40,STEEL,'X',key)
        c.hole(title,(x-72,y+23,dz),14,42,'X')


def cantilever():
    c = product('cantilever-headstock','Cantilever spindle positioner',
        'One powered horizontal faceplate holds a short fixture with no tailstock in the robot approach path.',
        'Present three faces of a small pump housing for robotic deflashing with access to the free end.',
        'Fasten the nest at X = 0, extending into +X. Keep the center of mass close to the supported end. '
        'The shaft rotates +120°, crosses center to −120° and returns. '+PLAN,
        ['robot headstock','horizontal axis','консольний позиціонер','горизонтальна вісь'],
        'kp1-h500','Horizontal cantilever servo unit','KUKA KP1-H500-2',
        'Select the 840 mm load-center option and a fixture interface matching the delivered spindle.',
        {'Operation':'Three presentation angles','Drive':'Horizontal servo spindle'},
        {'Axis height':'840 mm','Support':'Single end','Reference face':'X = 0 mm'})
    c.joint('spindle','Cantilever axis','X',(0,0,840),[0,120,120,0,-120,-120,0])
    c.phases=['Present second face','Traverse edge','Cross center','Present third face','Traverse edge','Unload']
    anchor(c,'Foot',(-295,0,0),(610,660,46),26,51)
    support(c,'Drive',0,840,'spindle',deck=46)
    planetary(c,'Drive',0,840,'spindle')
    c.box('Power cabinet',(-358,198,84),(209,87,292),STEEL)
    return c


def head_tail():
    c = product('bridge-trunnion','Headstock and tailstock rotator',
        'A powered headstock and coaxial passive support carry opposite ends of a long fixture. The two flanges track together through the workpiece.',
        'Rotate a 1,250 mm fixture carrying a tubular frame so a robot can dress both longitudinal seams.',
        'Locate the fixture on the drive end and follow it with the tailstock. The animation assumes a rigid fixture between the faces. '
        'A bare passive end will not turn with the motor. '+PLAN,
        ['trunnion','tailstock','turning jig','бабка','кантувач','рама'],
        'irbp-l300','Long-span fixture positioner','ABB IRBP L-300',
        'Specify the 1,250 mm installation with both uprights, the matched tailstock, drive and base beam.',
        {'Operation':'Half-turn between seams','Output':'One powered spindle and one follower'},
        {'Face gap':'1,250 mm','Axis height':'950 mm','Fixture ends':'X = ±625 mm'})
    c.joint('turn','Fixture roll','X',(0,0,950),[0,0,90,180,180,90,0])
    c.phases=['Process seam one','Clear near edge','Roll to seam two','Process seam two','Roll back','Reset']
    anchor(c,'Tie beam',(0,0,0),(2240,554,113),25,45)
    support(c,'Driven',-625,950,'turn',deck=113)
    support(c,'Follower',625,950,'turn',True,deck=113)
    planetary(c,'Driven',-625,950,'turn')
    # Keep the customer's example fixture out of the purchased part.
    sku='irbp-l300'
    c.stock_items[sku]=(*c.stock_items[sku][:-1],list(c.parts))
    c.ring('Sample fixture tube',(-625,0,950),210,185,1250,BLUE,'X','turn')
    c.join_box('Sample fixture tube',(-530,-17,1050),(1060,34,12))
    c.principle += ' The example tube and seam stand in for the customer fixture. Supply the two end connections separately.'
    c.box('Cable trough',(-600,-247,113),(1200,74,58),STEEL)
    return c


def tilt_table():
    c = product('tilt-turn-table','Servo tilt and turn positioner',
        'A tilting cradle carries its own rotary worktable between two bearing pedestals. The second axis moves with the first.',
        'Tilt a circular lid toward a sealing robot, trace an arc around the flange, then tip away for interior access.',
        'Locate the joint at the center of the 800 mm face. Its height is 220 mm above the tilt pivot at home. '
        'Include that offset in the tool path as the cradle tips. '+PLAN,
        ['rotary tilting','external axis','двовісний позиціонер','нахил','поворот'],
        'kp2-hv1100','Two-axis cradle positioner','KUKA KP2-HV 1100 HW',
        'Request the 800 mm faceplate and coordinate both servo axes with the robot controller.',
        {'Tilt example':'−35° to +65°','Table rotation':'−90° to +90°'},
        {'Tilt axis elevation':'865 mm','Face elevation':'1,085 mm','Face diameter':'800 mm'})
    c.joint('tip','Cradle tilt','X',(0,0,865),[0,65,65,65,0,-35,-35,0])
    c.joint('roll','Worktable','Z',(0,0,1085),[0,0,90,0,0,0,-90,0],parent='tip')
    c.phases=['Tip toward robot','Follow first arc','Reverse arc','Level','Tip away','Process inside edge','Reset']
    anchor(c,'Base',(0,0,0),(1200,790,80),28,53)
    for i,n in enumerate(('Drive','Support')):
        x = 2*i-1
        c.box(n+' tower',(x*518-82,-255,80),(164,510,938),CAST)
        c.ring(n+' bearing',(min(x*436,x*369),0,865),304,100,67,CAP,axis='X')
        c.box(n+' cover',(x*518-61,-274,187),(122,19,372),STEEL)
    c.box('Tilting bridge',(-369,-210,763),(738,420,204),DARK,group='tip')
    c.hole('Tilting bridge',(0,0,762),140,206)
    c.ring('Table reducer',(0,0,967),656,140,63,CAST,group='tip')
    c.ring('Rotary bearing',(0,0,1030),660,140,15,CAP,group='tip')
    pallet(c,'Rotary platter',(0,0,1045),800,140,40,'roll',12)
    circle(c,'Rotary platter',(0,0,1044),390,24,42,8)
    spindle(c,'tip',(-580,0,865),-369,132,68,['Drive tower','Drive bearing'])
    spindle(c,'roll',(0,0,969),1045,190,140,['Table reducer','Rotary bearing'])
    return c


def drop_arm():
    c = product('drop-arm-positioner','L-arm turnover positioner',
        'The outboard platter orbits a horizontal pivot on a rigid drop arm. An independent spindle rotates the platter about its normal.',
        'Place a gearbox cover on the low plate, then raise and tip it to reach a recessed gasket track from below.',
        'Program the work offset relative to the moving platter center. In this layout it hangs 550 mm below the roll axis. '
        'Keep the rear wall outside the arm sweep. '+PLAN,
        ['skyhook','L positioner','overhung','перекидач','поворотно-підйомний'],
        'kp2-sv1100','Swivel-arm servo positioner','KUKA KP2-SV1100 HW',
        'Order the swivel and rotary axes together. Confirm the actual arm offset and fixture layout for the selected configuration.',
        {'Turnover':'120° swing','Plate motion':'90° trim during turnover'},
        {'Load plane at home':'700 mm','Layout pivot height':'1,250 mm','Layout eccentricity':'550 mm'})
    c.joint('swing','Drop arm','X',(0,0,1250),[0,60,120,120,120,60,0])
    c.joint('trim','Plate alignment','Z',(0,0,700),[0,0,90,90,0,0,0],parent='swing')
    c.phases=['Raise fixture','Orient gasket seat','Apply seal','Unwind plate','Lower','Unload']
    anchor(c,'Sole',(-692,0,0),(820,970,90),32,70)
    c.box('Upright',(-932,-310,90),(360,620,1360),CAST)
    c.box('Service cover',(-881,-330,238),(254,20,508),CAP)
    c.cyl('Swivel case',(-572,0,1250),400,112,DARK,axis='X')
    c.cyl('Swivel drive',(-1096,0,1250),290,164,STEEL,axis='X')
    c.box('Swing plate',(-460,-176,450),(130,352,966),CAP,group='swing')
    c.box('Offset arm',(-330,-176,450),(570,352,127),CAST,group='swing')
    c.hole('Offset arm',(0,0,449),80,129)
    c.ring('Planetary hub',(0,0,577),424,80,85,DARK,group='swing')
    pallet(c,'Turn plate',(0,0,662),590,80,38,'trim')
    spindle(c,'swing',(-1060,0,1250),-460,164,80,['Swivel drive','Upright','Swivel case'])
    spindle(c,'trim',(0,0,581),662,136,80,['Planetary hub'])
    return c


def twin_exchange(horizontal=False):
    if horizontal:
        c = product('barrel-fixture-exchange','Horizontal barrel fixture exchanger',
            'Two pairs of faceplates orbit a lengthwise shaft. Each pair can clock a fixture independently after the barrel stops.',
            'Present opposite sides of seat-frame rails to a joining robot where a horizontal carousel would sweep into the next bay.',
            'Check the entire barrel orbit against the floor, especially the fixture at its lowest point. '
            'The counterbearings follow the fixtures. This layout uses a small tool envelope and 1,140 mm station spacing. '+PLAN,
            ['ferris wheel','H2H','кантувач двостанційний','горизонтальний обмін'],
            'kp3-h2h500','Horizontal double trunnion','KUKA KP3-H2H500',
            'Select the 1,600 mm face spacing. Specify both driven stations and the common barrel drive.',
            {'Change axis':'Horizontal X','Independent roll axes':'Two, parallel to the exchange axis'},
            {'Face spacing':'1,600 mm','Loading height':'1,019 mm','Arrangement':'Back-to-back fixtures'})
        h,offset = 1019,570
        c.joint('swap','Barrel turnover','X',(0,0,h),[0,0,0,90,180,180,180,90,0])
        for s,label in [(-1,'Motor'),(1,'Bearing')]:
            x = s*1360
            anchor(c,label+' foot',(x,0,0),(500,910,85),27,52)
            c.box(label+' upright',(x-155,-244,85),(310,488,h+85),CAST)
            c.box(label+' panel',(x-113,-263,243),(226,19,425),CAP)
            c.cyl(label+' race',(min(s*1205,s*1000),0,h),344,205,DARK,axis='X')
            c.box(label+' rocker',(min(s*1000,s*900),-770,h-186),(100,1540,372),CAP,group='swap')
        c.cyl('Exchange servo',(-1730,0,h),264,215,STEEL,axis='X')
        c.box('Torque beam',(-900,-120,h-120),(1800,240,240),CAST,group='swap')
    else:
        c = product('twin-trunnion-carousel','Twin trunnion carousel',
            'A vertical exchange table carries two independent roll fixtures between powered heads and following tailstocks.',
            'Clock long crossmembers for a welding robot, then swap the entire fixture to an adjacent handling station.',
            'Set up both 1,600 mm fixture spans about their own roll centers. Restore both roll datums before slewing. '
            'The opposed tailstocks follow the rigid work holders. '+PLAN,
            ['V2H','twin trunnion','карусель','двомісний позиціонер'],
            'kp3-v2h500','Twin horizontal fixture carousel','KUKA KP3-V2H500-2',
            'Specify 1,600 mm face spacing and 950 mm insert height with two rotary fixture modules.',
            {'Change axis':'Vertical Z','Independent roll axes':'Two horizontal spindles'},
            {'Face spacing':'1,600 mm','Insert height':'950 mm','Layout station pitch':'1,500 mm'})
        h,offset = 950,750
        c.joint('swap','Carousel exchange','Z',(0,0,210),[0,0,0,90,180,180,180,90,0])
        anchor(c,'Floor base',(0,0,0),(1450,1110,65),31,82)
        c.cyl('Central yaw drive',(0,0,65),907,108,CAST)
        c.cyl('Slew bearing',(0,0,173),862,37,DARK)
        c.box('H carrier',(-1200,-235,210),(2400,470,130),CAP,group='swap')
        for s,label in [(-1,'Infeed'),(1,'Return')]:
            c.box(label+' beam',(s*1050-225,-1000,340),(450,2000,98),STEEL,group='swap')
    c.phases=['Clock station A','Retract A','Exchange A','Locate B','Clock station B','Retract B','Exchange B','Locate A']
    for s,label,angles in [(-1,'A',[0,135,0,0,0,0,0,0,0]),(1,'B',[0,0,0,0,0,-105,0,0,0])]:
        y = offset*s
        c.joint(label,'Fixture '+label+' spindle','X',(0,y,h),angles,parent='swap')
        for side,name in [(-1,'Drive'),(1,'Idle')]:
            if horizontal:
                c.ring(name+' seat '+label,(min(side*900,side*830),y,h),300,72,70,CAST,axis='X',group='swap')
                pallet(c,name+' face '+label,(min(side*830,side*800),y,h),290,72,30,label,6,axis='X')
                c.hole(('Motor rocker' if side<0 else 'Bearing rocker'),
                       (min(side*1000,side*900)-1,y,h),72,102,axis='X')
                if side < 0:
                    c.cyl('Geared servo '+label,(-1170,y,h),208,170,CAST,axis='X',group='swap')
            else:
                support(c,name+label,800*side,h,label,back=side==1,y=y,group='swap',deck=438)
    if horizontal:
        spindle(c,'swap',(-1710,0,h),-1000,148,60,['Exchange servo','Motor upright','Motor race'])
    else:
        spindle(c,'swap',(0,0,70),210,240,90,['Central yaw drive','Slew bearing'])
    for s,label in [(-1,'A'),(1,'B')]:
        if horizontal:
            spindle(c,label,(-1140,s*offset,h),-830,100,72,
                    ['Geared servo '+label,'Motor rocker','Drive seat '+label])
        else:
            spindle(c,label,(-1420,s*offset,h),-835,128,90,
                    ['Drive'+label+' '+name for name in ('motor','reducer','stand','bearing')])
    return c


def twin_tilt():
    c = product('dual-tilt-exchange','Five-axis dual tilt exchange',
        'The common vertical indexer transports two complete tilt and turn modules. Both local spindle frames follow their own tilt bearings.',
        'Process a valve block from the top and the side, then exchange it with a second nest for robotic removal.',
        'Use horizontal decks for transfer. Tip only the active nest after the exchange finishes. '
        'Mount each fixture above the through-bore and check clearance with the opposing station. '+PLAN,
        ['five axis','dual tilt','кантувач','пʼятиосьовий позиціонер'],
        'kp5-v2h2v500','Five-axis exchange positioner','KUKA KP5-V2H2V500 HW',
        'Order the two tilt modules, both powered platters and common rotary indexer as a complete positioner.',
        {'Motion':'Shared 180° index and two independent tilt and turn stations','Tip positions':'0° and 90°'},
        {'Loading height':'863 mm','Bore':'60 mm','Fixture radius class':'400 mm'})
    c.joint('swap','Index carrier','Z',(0,0,224),[0,0,0,0,90,180,180,180,180,90,0])
    c.phases=['Raise A','Turn A','Level A','Swap A','Locate B','Raise B','Turn B','Level B','Swap B','Locate A']
    anchor(c,'Fixed base',(0,0,0),(1090,1300,51),28,57)
    c.cyl('Index reducer',(0,0,51),847,125,CAST)
    c.cyl('Thrust bearing',(0,0,176),880,48,DARK)
    c.box('Station spine',(-510,-1155,224),(1020,2310,95),CAP,group='swap')
    for s,label in [(-1,'A'),(1,'B')]:
        y = s*690
        tilt,turn = 'tip'+label,'turn'+label
        tip_values=[0]*11
        tip_values[1 if s==-1 else 6]=-s*90
        tip_values[2 if s==-1 else 7]=-s*90
        spin_values=[0]*11
        spin_values[2 if s==-1 else 7]=s*90
        c.joint(tilt,'Tilt '+label,'X',(0,y,708),tip_values,parent='swap')
        c.joint(turn,'Spindle '+label,'Z',(0,y,863),spin_values,parent=tilt)
        for j,name in [(-1,'Head '),(1,'Tail ')]:
            x = j*422
            c.box(name+label,(x-82,y-141,319),(164,282,501),CAST,group='swap')
            c.cyl(name+'pivot '+label,(min(j*340,j*280),y,708),211,60,STEEL,axis='X',group='swap')
        c.box('Cradle '+label,(-280,y-150,640),(560,300,136),DARK,group=tilt)
        c.hole('Cradle '+label,(0,y,639),60,138)
        c.ring('Bearing '+label,(0,y,776),405,60,57,CAST,group=tilt)
        pallet(c,'Worktable '+label,(0,y,833),500,60,30,turn)
    spindle(c,'swap',(0,0,55),224,240,90,['Index reducer','Thrust bearing'])
    for s,label in [(-1,'A'),(1,'B')]:
        spindle(c,'tip'+label,(-480,s*690,708),-280,100,50,['Head '+label,'Head pivot '+label])
        spindle(c,'turn'+label,(0,s*690,779),833,116,60,['Bearing '+label])
    return c


def roll_bed():
    c = Cell('pipe-roller-bed','Powered pipe turning rolls',
        'A drive bed turns a cylindrical workpiece while a second idler bed supports the far end. The four rollers turn together under a round load.',
        'Keep the weld seam under a stationary robot torch while rotating a cylindrical shell about its longitudinal axis.',
        'Align the two beds and set spacing to suit the shell. Here a Ø750 mm shell would touch Ø250 mm rollers on 600 mm centers. '
        'Its axis would be 400 mm above the roller centers. One full shell turn requires three reverse roller turns without slip. '
        'The example shows one roller revolution and assumes contact at the idlers. Provide the workpiece, axial restraint and a compatible speed command. '
        'The adjustable mount, motors and bases are schematic. Verify both bed drawings, shell support and balance with the supplier.',
        tags=['pipe rotator','welding rolls','роликовий обертач','трубний кантувач'])
    c.specs.update({'Roller diameter':'250 mm','Example workpiece':'Ø750 mm shell, supplied by user','Example shaft speed ratio':'Shell −1/3 of roller speed'})
    c.seat.update({'Roller pitch in layout':'600 mm','Bed spacing in layout':'1,300 mm','Shell center in layout':'690 mm above floor'})
    c.phases=['Start rotation','Track seam','Track seam','Finish arc']
    for side,kind,sku in [(-1,'Drive','GK05D'),(1,'Idler','GK05I')]:
        x=side*650
        names=set(c.parts)
        anchor(c,kind+' base',(x,0,0),(348,1510,94),22,32)
        for r,letter in [(-1,'A'),(1,'B')]:
            y=r*300
            name=kind+' '+letter
            group=kind.lower()+letter
            c.joint(group,name+' roller','X',(x,y,290),[0,90,180,270,360])
            for k,title in [(-1,' inner'),(1,' outer')]:
                stem=name+title
                c.box(stem,(x+k*95-17,y-97,94),(34,194,264),GOLD)
                c.hole(stem,(x+k*95-19,y,290),52,38,axis='X')
            c.cyl(name+' axle',(x-120,y,290),50,240,STEEL,axis='X',group=group)
            c.ring(name+' hub',(x-66,y,290),176,50,132,BRIGHT,axis='X',group=group)
            circle(c,name+' hub',(x-67,y,290),124,26,134,4,axis='X')
            c.ring(name+' tyre',(x-65,y,290),250,176,130,DARK,axis='X',group=group)
            if side<0:
                c.box(name+' gearbox',(x-253,y-116,160),(133,232,265),CAP)
                c.cyl(name+' motor',(x-442,y,277),173,189,BLUE,axis='X')
        c.stock('roll-'+sku.lower(),'Pipe '+kind.lower()+' bed','ESAB '+sku,
                'Order the powered twin roller bed with both geared drives.' if side<0 else
                'Install the matched passive roller bed parallel to the drive bed.',
                specs={'Rollers':'2 × Ø250 mm','Tread':'Polyurethane'},seat={'Support':'Level bed with adjustable wheel centers'},
                bodies=[n for n in c.parts if n not in names])
    c.joint('shell','Pipe rotation','X',(0,0,690),[0,-30,-60,-90,-120])
    c.ring('Sample shell',(-740,0,690),750,720,1480,STEEL,'X','shell')
    c.cut('Sample shell',(-741,362,686),(1482,18,8))
    c.box('Seam tracker',(-739,362,686),(1478,12,8),GOLD,group='shell')
    c.couplings={key:'driveA' for key in ['driveB','idlerA','idlerB','shell']}
    c.principle += ' Drive A roller by 360 degrees and follow the gold seam through −120 degrees. The example tube is work stock and moves the two unpowered rollers by friction.'
    return c


def wrist():
    c = product('strain-wave-wrist','Hollow strain-wave wrist joint',
        'An integrated servo, strain-wave reduction and output bearing drive a compact wrist flange around a continuous cable passage.',
        'Rotate the gripper on a transfer arm to match an asymmetric tray pocket without twisting the upstream link.',
        'Center the joint on the arm register and locate the tool by the output pilot. Route a flexible service loop through the axis. '
        'Specify the matching servo amplifier and encoder harness. The winding, strain-wave internals and connectors are simplified. '
        'Confirm the suffix, screw depths, heat path and radial load on the selected actuator.',
        ['wrist roll','servo joint','harmonic drive','хвильовий редуктор','зап’ястя робота'],
        'fha-17c-100','Hollow servo joint cartridge','Harmonic Drive FHA-17C-100-US250',
        'Select the 100 ratio hollow actuator with the matching feedback interface and amplifier.',
        {'Reduction':'100 to 1','Example excursion':'−90° to +90°'},
        {'Through bore':'18 mm','Support flange':'Ø128 mm, 6 × Ø5.6 on Ø118 mm','Tool face':'6 × M5, 8 mm deep on Ø60 mm','Pilot':'Ø25 H7'})
    output=[0,45,90,90,0,-90,-90,0]
    c.joint('wave','Wave generator','Z',(0,0,61),[-100*q for q in output])
    c.joint('roll','Wrist roll','Z',(0,0,78),output)
    inside(c,['Servo barrel','Heat spreader','Arm flange','Reducer case','Circular spline','Flex cup'],
           {'roll':'wave'},'Drive Wave generator by one turn. The oval cam carries the engagement zones around the fixed circular spline. The tool moves −3.6 degrees. The flex cup shows a rigid clearance envelope. Elastic deformation and spline teeth are omitted.')
    c.phases=['Clock tool','Align key','Place','Release','Reorient','Collect','Home']
    c.ring('Encoder cover',(0,0,0),106,18,8,DARK)
    c.ring('Servo barrel',(0,0,8),108,61,43,BLUE)
    c.ring('Motor rotor',(0,0,8.2),60,18,42.6,CAP,group='wave')
    c.cut('Motor rotor',(27,-2,8),(5,4,44))
    c.ring('Rotor shaft',(0,0,50.8),36,18,5.2,BRIGHT,group='wave')
    c.ring('Heat spreader',(0,0,51),107,68,6,CAP)
    c.ring('Arm flange',(0,0,57),128,68,6.6,BRIGHT)
    circle(c,'Arm flange',(0,0,56),118,5.6,9,6)
    c.ring('Reducer case',(0,0,63.6),105,61,8.9,STEEL)
    c.hole('Reducer case',(0,0,63),68,3)
    c.ring('Circular spline',(0,0,56),66.9,60.5,10,STEEL)
    c.ring('Flex cup',(0,0,56.2),60,54.4,11.8,BLUE,group='roll')
    oval=[(27*cos(i*pi/32),24*sin(i*pi/32)) for i in range(64)]
    c.profile('Oval cam',oval,56,10,GOLD,'wave')
    c.hole('Oval cam',(0,0,55),18,12)
    c.hole('Oval cam',(20,0,55),5,12)
    c.ring('Output seal',(0,0,72.5),97,71,2.2,DARK)
    c.ring('Tool flange',(0,0,68),70,18,10,BRIGHT,group='roll')
    c.hole('Reducer case',(0,0,68),70.3,6)
    c.hole('Tool flange',(0,0,72.5),25,7)
    circle(c,'Tool flange',(0,0,70),60,5,9,6,offset=30)
    c.cut('Tool flange',(30,-1,77),(6,2,2))
    for k,x in enumerate((-14,14)):
        c.box('Harness '+str(k+1),(x-9,-62,3),(18,14,19),CAP)
        c.hole('Harness '+str(k+1),(0,0,-1),108.2,25)
        c.hole('Harness '+str(k+1),(x,-63,12.5),8,6,axis='Y')
    return c


def index_stage():
    c = product('optical-index-stage','Hollow optical indexing stage',
        'An offset stepper drives a cross-roller turntable. The open center leaves a clear path to a fixed backlight.',
        'Index a small connector tray in 60° increments above a fixed inspection window while a robot sorts parts.',
        'Mount on a rigid plate with a relief below the motor. Align the backlight to the through axis. '
        'Locate the nest on the table datum and home the drive before indexing. The package motor, casting and switch features '
        'are simplified. Verify relief, dowels and driver suffix against the chosen revision.',
        ['hollow rotary actuator','inspection dial','stepper','індексатор','поворотна платформа'],
        'dg130r-hollow','Hollow stepper table package','Oriental Motor DG130R-ARAC2-3',
        'Specify the 130 mm cross-roller table package. Add a home sensor and a nest separately.',
        {'Index spacing':'60°','Stations':'Six stops per revolution'},
        {'Mounting flange':'130 mm square','Base holes':'4 × Ø9 on 110 mm square','Tool holes':'6 × M5, depth 8 mm','Center opening':'Ø62 mm'})
    index=[0,60,60,120,120,180,180,240,240,300,300,360,360]
    c.joint('pinion','Stepper shaft','Z',(0,-75,18),[-4*v for v in index])
    c.joint('index','Station angle','Z',(0,0,37),index)
    inside(c,['Cross roller housing','Driven register','Output ring','Stepper stator'],
           {'index':'pinion'},'Drive Stepper shaft −240 degrees for one 60 degree index. The example uses a 15-tooth pinion and a 60-tooth hollow wheel at 75 mm centers. The 4 to 1 example illustrates external gear mesh, independent of the specified motor package ratio.')
    c.phases=[phase for k in (2,3,4,5,6,1) for phase in ('Index '+str(k),'Inspect '+str(k))]
    anchor(c,'Support flange',(0,0,0),(130,130,12),9,10)
    c.hole('Support flange',(0,0,-1),62,14)
    c.ring('Cross roller housing',(0,0,12),128,62,14,CAP)
    c.ring('Driven register',(0,0,26),108,62,2,STEEL,group='index')
    c.ring('Output ring',(0,0,28),114,62,9,BRIGHT,group='index')
    c.hole('Output ring',(0,0,34),92,4)
    circle(c,'Output ring',(0,0,29),104,5,9,6,offset=30)
    circle(c,'Output ring',(0,0,31),104,5,7,2)
    c.box('Gear extension',(-33,-105.2,0),(66,40.2,12),CAP)
    c.join_box('Cross roller housing',(-33,-105.2,12),(66,62,12))
    c.box('Motor pilot',(-30,-105,-6),(60,60,6),BRIGHT)
    c.box('Stepper stator',(-30,-105,-56),(60,60,50),DARK)
    c.hole('Stepper stator',(0,-75,-57),37,52)
    c.hole('Gear extension',(0,-75,-1),13,14)
    c.hole('Motor pilot',(0,-75,-7),13,8)
    c.hole('Cross roller housing',(0,0,13),124.8,14)
    c.hole('Cross roller housing',(0,-75,11),35,15)
    c.cyl('Stepper rotor',(0,-75,-55),36,48,STEEL,group='pinion')
    c.cut('Stepper rotor',(15,-77,-56),(4,4,52))
    c.cyl('Stepper spindle',(0,-75,-7),12,30,BRIGHT,group='pinion')
    wheel(c,'Stepper pinion',-75,14,9,2,15,pi/2+pi/15,12,GOLD,'pinion')
    wheel(c,'Index gear',0,14,9,2,60,-pi/2,62,BLUE,'index')
    c.ring('Gear pilot',(0,0,23),72,62,3,STEEL,group='index')
    for x in (-29,29):
        for y in (-104,-46):
            c.cut('Stepper stator',(x-3,y-3,-57),(6,6,52))
    c.box('End bell',(-30,-105,-63.6),(60,60,7.6),CAP)
    c.box('Connector',(-15,-115,-60),(30,10,16),BLUE)
    # A radial scribe off the repeated mount holes makes the index visible.
    c.cut('Output ring',(50,10,36),(9,2,2))
    return c


def vane():
    c = product('vane-tool-inverter','Pneumatic vane tool inverter',
        'A double-acting rotary vane sweeps a keyed shaft between two end positions. The drive body stays fixed on the robot bracket.',
        'Flip a lightweight inspection mirror from its parked side to the reverse face of a camera mount.',
        'Clamp the keyed output hub near the bearing. Supply a directional valve, metered air lines, end sensors and a balanced mirror bracket. '
        'Use the mechanical end settings for positioning. Mid-sweep samples are transit positions. '
        'The body and ports are schematic. Check actual end-stop energy, side load and mounting dimensions before use.',
        ['vane motor','flip unit','пневмоповоротник','лопатевий привод'],
        'dsr-16-180','Pneumatic semi-rotary vane drive','Festo DSR-16-180-P · 11910',
        'Procure the double-acting keyed shaft unit with the matching bracket and line fittings.',
        {'Sweep':'180° out and back','Actuation':'Double-acting compressed air'},
        {'Output':'Ø10 mm shaft','Key':'3 × 3 × 18 mm','Shaft end':'M3','Body':'Side bracket, verify pitch on drawing'})
    sweep=[0,0,90,180,180,90,0]
    c.joint('rotor','Pneumatic vane','X',(0,0,33),sweep)
    c.joint('flip','Vane shaft','X',(0,0,33),sweep)
    inside(c,['Vane case','Bearing cover'],{'flip':'rotor'},
           'Apply the 0 to 180 degree sweep at Pneumatic vane. Air acts across the radial blade against the fixed divider. The hub and keyed shaft turn together.')
    c.phases=['Park','Start inversion','Reach stop','Inspect','Return','Park']
    c.cyl('Vane case',(0,0,33),46,30,STEEL,axis='X')
    c.join_box('Vane case',(0,-22,0),(30,44,27))

    for side in (-1,1):
        name = 'Mount foot '+('A' if side<0 else 'B')
        c.box(name,(0,side*30.5-8.5,0),(30,17,6),CAP)
        c.hole(name,(15,side*30,-1),5.5,8)
    c.hole('Vane case',(-1,0,33),38,32,'X')
    c.cyl('Rear cap',(-8.8,0,33),42,8.8,DARK,axis='X')
    c.cyl('Stop adjuster',(-16.8,0,33),26,8,BLUE,axis='X')
    c.cyl('Bearing cover',(30,0,33),36,4,CAP,axis='X')
    c.hole('Bearing cover',(29,0,33),10.2,6,'X')
    c.cyl('Vane hub',(0.15,0,33),14,29.7,GOLD,'X','rotor')
    c.join_box('Vane hub',(.2,6,31.6),(29.6,12.8,2.8))
    c.box('Chamber divider',(.1,-1.25,14.1),(29.8,2.5,11.8),CAST)
    c.ring('Shaft pilot',(34,0,33),24,10.2,2.5,BRIGHT,axis='X')
    c.cyl('Output',(29.85,0,33),10,29.15,BRIGHT,axis='X',group='flip')
    c.hole('Output',(49,0,33),3,11,axis='X')
    c.cut('Output',(39.5,-1.5,36),(18,3,3))
    c.box('Parallel key',(39.5,-1.5,36),(18,3,3),GOLD,group='flip')
    for sign in (-1,1):
        c.hole('Vane case',(15,sign*6,-1),5,21)
    return c


def air_table():
    c = product('rack-pinion-transfer','Pneumatic quarter-turn transfer',
        'Opposed racks rotate a compact drilled platen through 90°. The two travel stops set the pick and place positions.',
        'Swing a suction head between perpendicular conveyor lanes. At 80 mm radius the two pickup points are about 113 mm apart.',
        'Set the stops for 0° and 90° and support the arm on the table pilot. Keep air tubing clear during the swing. '
        'Supply the pick arm, suction head, valve, sensors and flow controls. The rack cylinders, port details and stop screws are simplified. '
        'Confirm bolt locations, inertia and cushion setting from the selected drawing.',
        ['rack and pinion','swing table','поворотний пневмостіл','рейковий привод'],
        'msq10a-rotary','Rack and pinion rotary table','SMC MSQ10A',
        'Specify the basic type with adjustment bolts. Select auto switches and fittings separately.',
        {'Configured travel':'90°','Actuation':'Two pneumatic racks'},
        {'Table diameter':'46 mm','Air connection':'M5 × 0.8','Passage':'Ø7 mm','Table fixing':'4 × M5, depth 6 mm'})
    angle=[0,0,45,90,90,45,0]
    stroke=[a*pi/18 for a in angle]
    c.joint('piston','Air piston A','X',(0,-14,13),stroke,'slider')
    c.joint('opposed','Air piston B','X',(0,14,13),[-v for v in stroke],'slider')
    c.joint('swing','Platen angle','Z',(0,0,35.5),angle)
    inside(c,['Rack housing','Bearing register','Swing table'],{'swing':'piston','opposed':'piston'},
           'Drive Air piston A through 15.708 mm. The second piston returns the same distance as the module 1, 20-tooth pinion turns 90 degrees.')
    c.specs['Example piston travel']='5π mm per quarter turn'
    c.phases=['Pick','Leave feed','Reach discharge','Release','Clear discharge','Return']
    c.box('Rack housing',(-46,-25,0),(92,50,27),STEEL)
    c.hole('Rack housing',(0,0,-1),7,30)
    c.hole('Rack housing',(0,0,8),23,10)
    c.hole('Rack housing',(0,0,17),12.4,12)
    wheel(c,'Hollow pinion',0,9,8,1,20,pi/20,7,GOLD,'swing')
    c.ring('Output spindle',(0,0,17),12,7,12,BRIGHT,group='swing')
    for sign,group,label in [(-1,'piston','A'),(1,'opposed','B')]:
        # 14 rack teeth, centered on the mean piston position. Opposite
        # tangency points of the even pinion both start with a tooth gap.
        c.hole('Rack housing',(-47,sign*14,13),15,94,axis='X')
        points = []
        for i in range(-9,5):
            for dx,h in ((-1,-1.25),(-1,.83),(1,.83),(1,-1.25)):
                points.append([sign*(-i*pi-dx*(pi/4-.0625-h*tan(pi/9))),sign*(10-h)])
        points.extend([[-sign*4.5*pi,sign*17],[sign*9.5*pi,sign*17]])
        c.profile('Piston rack '+label,points,9,8,BLUE,group)
        c.cyl('Pressure face '+label,(sign*(9.5*pi+1.5)-1.5,sign*14,13),14.6,3,GOLD,axis='X',group=group)
    for k,x in enumerate((-35,35)):
        c.hole('Rack housing',(x,0,-1),6.8,30)
        c.hole('Rack housing',(x,0,21),11,8)
        c.hole('Rack housing',(x,-26,12),5,8,axis='Y')
        c.cyl('Rack end '+str(k+1),(46,14*(2*k-1),13),18,3,CAP,axis='X')
        c.cyl('Stop nut '+str(k+1),(-51,14*(2*k-1),13),15,5,DARK,axis='X')
        c.cyl('Stop screw '+str(k+1),(-60,14*(2*k-1),13),8,9,BRIGHT,axis='X')
    c.ring('Bearing register',(0,0,27),42,12.4,2,CAP)
    c.ring('Swing table',(0,0,29),46,7,6.5,BRIGHT,group='swing')
    c.hole('Swing table',(0,0,34.2),12,2)
    circle(c,'Swing table',(0,0,29.5),32,5,7,4,offset=45)
    c.cut('Swing table',(17,-.8,34),(7,1.6,2))
    return c


def designs():
    yield tilt_table()
    yield drop_arm()
    yield rotary_dial()
    yield load_changer()
    yield cantilever()
    yield head_tail()
    yield twin_exchange()
    yield twin_exchange(True)
    yield twin_tilt()
    yield roll_bed()
    yield wrist()
    yield index_stage()
    yield vane()
    yield air_table()
