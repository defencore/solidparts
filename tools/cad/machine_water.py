"""Wire EDM wet zone, gravity return, pump, filtration and conductivity branch.

Datums in mm. The moving fixture passes between the opposed stationary jets.
All liquid connections have a through path. The tank water surface remains
below the dry slide base. Hydraulic set points belong to the process supplier.
"""
from itertools import product
from math import dist

PP, BLUE, DI, DARK = '#e6ecf0','#1a83b5','#238e82','#37495b'
STEEL, BRASS, WASTE = '#9badbd','#d6a65c','#98684e'


def make(c,key,title,stock,note,bodies,count=1,**seat):
    slug='edm-'+key
    c.machined.add(slug)
    c.stock(slug,title,stock,note,count,bodies=bodies,seat=seat)


def conduit(c,name,path,od,bore,color,branches=()):
    """One manifold of straight hollow runs with bored corner blocks."""
    corners=path[1:-1]
    edges=list(zip(path,path[1:]))+list(branches)
    r=od/2
    def tube(a,b,cut):
        dim,=[i for i in range(3) if a[i]!=b[i]]
        origin=list(min(a,b))
        if cut:origin[dim]-=1
        draw=c.hole if cut else c.join_cyl
        draw(name,origin,bore if cut else od,dist(a,b)+(2 if cut else 0),'XYZ'[dim])
    def elbow(point,first):
        args=(name,tuple(x-r-1 for x in point),(od+2,)*3)
        if first:c.box(*args,color)
        else:c.join_box(*args)
    elbow(corners[0],True)
    for a,b in edges:
        tube(a,b,False)
        if b in corners[1:]:elbow(b,False)
    for a,b in edges:tube(a,b,True)
    return name


def wet_zone(c):
    # Fixed trough behind the table opening. The lower cartridge passes
    # through a dry standpipe. Its flooded region is outside the Ø16 seal.
    tray='Drain pan'
    c.box(tray,(-103,-103,145),(160,184,30),STEEL)
    c.cut(tray,(-100,-100,148),(154,178,28))
    c.hole(tray,(0,0,144),16.4,5)
    c.hole(tray,(-78,-80,144),24,5)
    c.hole(tray,(0,-104,158),12,5,'Y')
    for x in (-18,18):
        c.hole(tray,(x,29,144),4.5,5)
        c.hole('Lower die arm',(x,29,136),4,10)
    c.screws('m4-10',2,'Retain the drain pan on the lower arm. Seal the heads and the lower register.')
    make(c,'drain-pan','Wire cut drain pan','316L · 160 × 184 × 30 mm',
         'Keep a 3 mm clearance below the entire fixture stroke. Seal the jet inlet and cartridge. Fit a removable strainer above the outlet.',
         [tray],Drain='Ø24 at X−78 Y−80',Mount='2 × Ø4.5 on 36 mm centers')
    c.covers.append(tray)
    c.hole('Base plate',(-78,-80,-23),26,27)
    c.ring('Waste downpipe',(-78,-80,-257),24,20,405,WASTE)
    make(c,'drain','Gravity drain','316L Ø24 × 2 tube · 405 mm',
         'Seal to the pan, route through the bed and discharge over the settling compartment. Keep the return vented.',
         ['Waste downpipe'],Bore='Ø20 mm',Service='Pull the pipe before removing the carriage deck')
    # Flush radially into the annulus around the guide, then axially through
    # the tip. Four mm of pilot separates the feed from the dry side.
    for tag,lo,hi,port in [('Lower',148,177,158),('Upper',206,280,268)]:
        nozzle=tag+' flush head'
        c.cyl(nozzle,(0,0,lo),26,hi-lo,PP)
        c.join_cyl(nozzle,(0,-18,port),14,10,'Y')
        c.hole(nozzle,(0,0,lo-1),5,hi-lo+2)
        if tag=='Lower':
            c.hole(nozzle,(0,0,147),16,27)
            c.hole(nozzle,(0,0,152),20,22)
            c.cut_cone(nozzle,(0,0,173),20,5,3)
        else:
            c.hole(nozzle,(0,0,257),16,24)
            c.hole(nozzle,(0,0,252),20,24)
            c.cut_cone(nozzle,(0,0,208),5,20,45)
        c.hole(nozzle,(0,-19,port),6,12,'Y')
        # The contact is transverse to the wire, behind the diamond seat.
        # Only the window at the bore exposes the carbide to the strand.
        z=156 if tag=='Lower' else 275
        y=3.625
        for body in (nozzle,tag+' guide cartridge'):
            c.hole(body,(-16,y,z),8.2,32,'X')
        bush=tag+' contact insulator'
        c.ring(bush,(-14,y,z),8.2,7,28,DARK,'X')
        c.hole(bush,(0,0,z-5),3,10)
        c.ring(tag+' carbide contact',(-11,y,z),7,.7,22,STEEL,'X')
        c.covers.extend([bush,tag+' guide cartridge'])
        c.covers.append(nozzle)
        make(c,tag.lower()+'-jet',tag+' coaxial flushing nozzle',f'PEEK · Ø26 × {hi-lo} mm with side boss',
             'Seal the Ø16 guide pilot. Match the concentric outlet to the part thickness and confirm equal jet alignment with the process supplier.',
             [nozzle],Inlet='Ø6 via radial boss',Exit='Ø5 on X0 Y0',Tip=f'Z{hi if tag=="Lower" else lo} mm')
    c.stock('edm-contact','Wire feed contact','Mitsubishi X054D125H03 · Ø7 / 0.7 × 22 mm',
            'Fit a matched pair in sealed, isolated holders. The study shows the tangent position. Have the process integrator verify contact preload, seals and insulation.',2,
            bodies=['Upper carbide contact'],seat={'Bearing surface':'Tangent to the Ø0.25 strand at Y0.125'})
    make(c,'insulator','Contact sleeve','PEEK Ø8.2 × 28 mm',
         'Bore through the sleeve at the wire axis. Retain and seal both ends with the matched contact holder.',
         ['Upper contact insulator'],2,Bore='Ø7 mm with Ø3 wire window')
    c.specs['Flushing']='Stationary opposed jets at Z177 and Z206. Fixture top Z194. Allow clearance for clamps and a thin coupon.'
    c.seat['Wet zone']='Jet flushing with gravity drainage. Keep the X/Y stack dry with fitted splash screens, seals and a machine enclosure.'


def pedestal(c):
    floor='Service base'
    c.box(floor,(-230,-105,-490),(585,310,18),DARK)
    for x,y in product((-215,340),(-90,190)):
        post=f'Support {x} {y}'
        c.box(post,(x-14,y-14,-472),(28,28,450),STEEL)
        for z in (-473,-40):c.hole(post,(x,y,z),8,19)
        c.hole(floor,(x,y,-491),9,20)
    make(c,'service-base','Water system base plate','585 × 310 × 18 mm',
         'Drill all four support seats in one setup. Add external diagonal bracing and anchor to a rigid cabinet.',
         [floor],Grid='555 × 280 mm')
    make(c,'service-post','Bed support post','28 mm square stainless bar × 450 mm',
         'Match all four posts. Tap both ends M8 on center.',[post],4,Tap='M8 × 18 deep')
    c.screws('m8-30',4,'Fix the lower posts through the 18 mm plate.')
    c.screws('m8-40',4,'Clamp the EDM bed to the posts through the 25 mm plate.')
    reservoir(c)


def reservoir(c):
    tank='Settling tank'
    c.box(tank,(-196,-97,-472),(260,274,254),BLUE)
    c.cut(tank,(-191,-92,-467),(250,264,251))
    c.join_box(tank,(-45,-92,-468),(5,264,142))
    cap='Reservoir cover'
    c.box(cap,(-196,-97,-218),(260,274,5),DARK)
    for x,y,d in [(-78,-80,27),(0,0,23),(36,114,17),(12,75,22),(0,145,26)]:
        c.hole(cap,(x,y,-219),d,7)
    c.hole(cap,(-156,135,-219),12,7)
    make(c,'settler','Baffled return and suction tank','5 mm PP sheet · 260 × 274 × 254 mm',
         'Weld the partition liquid-tight. Return to the left chamber, skim across the weir to the suction side. Clean out trapped fines separately.',
         [tank],Weir='Z−326 mm',Volume='About 12 L at Z−280 mm, before equipment displacement')
    make(c,'tank-cover','Vented reservoir cover','260 × 274 × 5 PP',
         'Keep the vent clear. Provide split grommets around the removable pipes and probes.',[cap],Vent='Ø12 mm')
    c.covers.extend([tank,cap])
    c.cyl('Level stem',(0,145,-363),8,145,STEEL)
    c.join_cyl('Level stem',(0,145,-224),25,23)
    c.join_cyl('Level stem',(0,145,-365),18,5)
    c.joint('level','Suction chamber float','Z',(0,145,-308),[0,10,6,-8,-20,-8,0],'slider')
    c.ring('Level float',(0,145,-308),34,9,28,PP,group='level')
    c.stock('edm-float','Reservoir float switch','Vertical PP reed switch · 150 mm stem',
            'Specify a compatible level switch and independent low suction protection. Verify trip and reset heights in both chambers.',
            seat={'Bore':'Ø26 at X0 Y145','Function':'Fill permissive and low-level alarm on the pump side'},bodies=['Level stem','Level float'])
    c.quoted.add('edm-float')
    c.cyl('Conductivity cell',(12,75,-334),12,117,PP)
    c.join_cyl('Conductivity cell',(12,75,-222),21,28)
    for x in (9,15):c.join_cyl('Conductivity cell',(x,75,-346),3,13)
    c.stock('edm-conductivity','Dielectric conductivity and temperature sensor','HM Digital PSC-54 · EC controller and sensor',
            'Use the supplied sensor with a mating adapter on the clean side. Include the panel meter and cable. Check calibration in the working range.',
            seat={'Panel':'96 × 48 × 100 mm controller outside the wet bay','Port':'½ NPT adapter, confirm actual probe insertion'},
            bodies=['Conductivity cell'])

def circulation(c):
    # A flooded axial inlet feeds a radial wheel. The motor is on the dry
    # side of the containment cup. A magnetic rotor shares the impeller axis.
    housing='Pump casing'
    c.cyl(housing,(0,-23,-390),76,46,BLUE,'Y')
    c.hole(housing,(0,-24,-390),26,48,'Y')
    c.hole(housing,(0,-17,-390),68,35,'Y')
    c.join_cyl(housing,(0,0,-359),22,21)
    c.hole(housing,(0,0,-358),14,21)
    c.join_box(housing,(-26,-18,-448),(52,36,22))
    c.join_box(housing,(-34,-27,-467),(68,54,20))
    for x in (-27,27):
        c.hole(housing,(x,0,-468),5.5,22)
        c.hole('Settling tank',(x,0,-473),5.5,7)
    c.cyl('Pump motor',(0,23,-390),63,97,DARK,'Y')
    c.join_cyl('Pump motor',(0,18,-390),24,6,'Y')
    c.joint('flush','Dielectric pump rotor','Y',(0,0,-390),[120*i for i in range(len(c.phases)+1)])
    wheel='Flush impeller'
    c.cyl(wheel,(0,11,-390),60,4,BRASS,'Y','flush')
    c.join_cyl(wheel,(0,-6,-390),14,23,'Y')
    for i in range(6):
        c.join_box(wheel,(8,-12,-391.5),(21,24,3))
        c.rotate(wheel,60,'Y',(0,0,-390))
    strainer='Intake screen'
    c.cyl(strainer,(0,-59,-390),58,36,STEEL,'Y')
    c.hole(strainer,(0,-55,-390),52,34,'Y')
    for x in range(-20,21,5):
        c.cut(strainer,(x-1,-60,-404),(2,6,28))
    c.stock('edm-flush-pump','Flooded dielectric pump with strainer','Magnetic-drive circulation unit · 14 mm discharge',
            'Select a water-compatible sealed drive by the measured head at both jets with a loaded cartridge. Specify relief, low-level trip and an inlet screen. Check inlet submergence.',
            bodies=[housing,'Pump motor',wheel,strainer],seat={'Foot':'Two Ø5.5 on 54 mm centers, seal the fasteners',
            'Service':'Removable screen and wet end','Rotor':'Independent input, positive about Y in the study'})
    c.quoted.add('edm-flush-pump')
    c.covers.extend([housing,strainer])
    c.screws('m5-30',2,'Fit the pump foot with sealed washers and captive nuts beneath the tank. Provide access through the bench.')
    for x in (-27,27):c.hole('Service base',(x,0,-491),16,20)
    c.orders['hex-nut','m5']='ISO 4032 M5'
    c.use('hex-nut','m5','Retain both pump feet from below through the service holes.',2)


def treatment(c,bolt='m6-40'):
    # Inlet feeds the annular dirty side. Central tube returns filtrate to
    # the right port. The second housing has a separate low-flow takeoff.
    for x,tag,size,length in [(145,'Particle',60.5,251),(303,'Resin',68,248)]:
        cap,bowl,element=tag+' head',tag+' sump',tag+' element'
        c.cyl(cap,(x,0,-101),130,52,DARK)
        c.join_cyl(cap,(x-65,0,-75),30,130,'X')
        c.hole(cap,(x-66,0,-75),19,34,'X')
        c.hole(cap,(x-41,0,-102),16,32)
        c.hole(cap,(x-7,0,-75),19,73,'X')
        c.hole(cap,(x,0,-102),19,34)
        c.cyl(bowl,(x,0,-360),122,259,BLUE)
        c.hole(bowl,(x,0,-352),110,252)
        for z in (-340,-114):
            c.join_cyl(bowl,(x,0,z),128,8)
            c.hole(bowl,(x,0,z-1),110,10)
        c.ring(element,(x,0,-101-length),size,24,length,PP if tag=='Particle' else BRASS)
        if tag=='Particle':
            c.stock('edm-filter-body','Pentek cartridge housing','Pentair 150067 · Standard 10',
                    'Use two complete housings with their seals, caps and support brackets. Allow front access for bowl withdrawal. Confirm cap tapping and matching adapters.',
                    2,bodies=[cap,bowl],specs={'Overall':'Ø130 × 311 mm'},seat={'Inlet and outlet':'¾ NPT','Center spacing':'158 mm'})
            c.stock('edm-sediment','Sediment cartridge','Pentek P1 · 155225-43',
                    'Full flow after the strainer. Monitor differential pressure. Check the rating against actual particulate loading.',
                    specs={'Nominal filtration':'1 µm','Size':'Ø60.5 × 251 mm'}, bodies=[element])
        else:
            c.ring('Resin end seal',(x,0,-352),size,24,3,DARK)
            c.stock('edm-polisher','Mixed bed deionizing cartridge','Pentek PCF1-10MB · 155273-43',
                    'Fit on the metered side stream only. Check end seal compression and track conductivity in the clean compartment.',
                    specs={'Cartridge':'Ø68 × 248 mm','Suggested flow':'0.95 L/min'},bodies=[element,'Resin end seal'])
        c.covers.extend([cap,bowl])
        plate=tag+' bracket'
        c.box(plate,(x-44,-38,-49),(88,76,27),STEEL)
        for v,w in product((-24,24),(-24,24)):
            c.hole(plate,(x+v,w,-50),6.6,29)
            c.hole('Base plate',(x+v,w,-23),6,14)
    make(c,'filter-bracket','Filter mounting bridge','88 × 76 × 27 mm',
         'Match drill the supplier bracket to the blank. Drill the deck pattern from below without breaking into the slide mounts.',
         [plate],2,Pattern='4 × Ø6.6 on 48 mm centers')
    c.screws(bolt,8,'Attach the filter bridges to the underside of the base before installing the caps.')


def headers(c):
    line=conduit(c,'Pump discharge',[(0,0,-338),(0,0,-75),(80,0,-75)],20,14,BLUE)
    # Full-flow tee and a replaceable metering device in the polishing leg.
    tee=conduit(c,'Clean tee',[(210,0,-75),(224,0,-75),(238,0,-75)],18,12,DI,
                [((224,0,-75),(224,-38,-75))])
    c.hole(tee,(217,1,-75),4,10,'Y')
    c.ring('Metering insert',(230,0,-75),12,3,7,BRASS,'X')
    make(c,'metering-orifice','Replaceable polishing restrictor','Ø12 × 7 mm PP',
         'Start with a pilot bore and qualify the final restrictor against measured flow through the resin. A bore alone does not regulate pressure.',
         ['Metering insert'],Bore='Ø3 mm pilot')
    # Measurement ports terminate on the backs of the two headers.
    c.hole(line,(56,1,-75),4,12,'Y')
    indicators=[]
    for x,tag in [(56,'Upstream'),(217,'Downstream')]:
        name=tag+' pressure tap'
        # Clearance to housing determines the available radial space.
        c.ring(name,(x,10,-75),6,3,66,BRASS,'Y')
        indicators.append(name)
    c.box('Filter differential switch',(46,76,-88),(184,25,26),DARK)
    for x in (56,217):c.hole('Filter differential switch',(x,75,-75),3,12,'Y')
    c.stock('edm-pressure','Two-port filter differential monitor','Differential transmitter with remote taps',
            'Use compatible impulse lines across the particle housing. Confirm port, gauge range and change limit against pump and filter data.',
            bodies=['Filter differential switch',*indicators],seat={'Span':'Upstream and filtrate headers','Display':'Remote high differential alarm'})
    c.quoted.add('edm-pressure')
    loop=conduit(c,'Resin return',[(368,0,-75),(390,0,-75),(390,114,-75),(36,114,-75),(36,114,-248)],16,10,DI)
    return line,tee,loop


def header_parts(c,line,tee,loop):
    make(c,'pump-tube','Pump outlet riser','PP Ø20 × 3 mm',
         'Connect to the left filter inlet. Retain the high-side tap and fit a service union at the cap.',[line],Bore='14 mm')
    make(c,'splitter','Clean water takeoff','PP Ø18 × 3 tubing and tee',
         'Feed the jets from the branch. Use a metering valve at the second cap inlet. Keep the low-side tap upstream of the restriction.',
         [tee],Bore='12 mm')
    make(c,'di-return','Polishing return','PP Ø16 × 3 tubing',
         'Join the resin outlet to the vented clean compartment. Confirm actual flow with a low-flow meter and avoid siphoning.',
         [loop],Bore='10 mm')


def plumbing(c):
    line,tee,loop=headers(c)
    supply=conduit(c,'Jet distributor',[(224,-38,-75),(224,-136,-75),(0,-136,-75),(0,-136,158),(0,-136,268),(0,-18,268)],10,6,DI,
                 [((0,-136,158),(0,-18,158))])
    for z,tag in [(158,'Lower'),(268,'Upper')]:
        # Integral valve bosses tapped from above. A conical needle enters
        # the branch without intersecting the lower wall of the gallery.
        # Beyond both the front pan wall and the Y stroke of the fixture.
        valve_y=-117
        c.join_cyl(supply,(0,valve_y,z+2),12,12)
        c.hole(supply,(0,valve_y,z+1),5,14)
        needle=tag+' flow trim'
        c.cone(needle,(0,valve_y,z-1),.8,5,5,BRASS)
        c.join_cyl(needle,(0,valve_y,z+3.5),4.5,17)
        c.join_cyl(needle,(0,valve_y,z+20),14,5)
        c.cut(needle,(-8,valve_y-.6,z+23),(16,1.2,3))
    make(c,'jet-needle','Flush flow trim needle','Ø14 mm brass blank',
         'Fit a sealed stem and lockable trim at each nozzle branch. Qualify trim settings using measured flows.',
         [needle],2,Seat='Ø5 mm valve boss, 5 mm tapered tip')
    header_parts(c,line,tee,loop)
    make(c,'jet-feed','Dual flush manifold','PP Ø10 × 2 tubing',
         'Feed both stationary nozzles from a common header. Fit independent trimming valves, verify flow and keep both sprays concentric with the wire.',
         [supply],Bore='6 mm',Branches='Z158 and Z268 mm')


def install(c):
    c.tags.extend(['dielectric','filter','flushing','насос','фільтрація','деіонізація','промивання','вода'])
    wet_zone(c)
    pedestal(c)
    circulation(c)
    treatment(c)
    plumbing(c)
    c.specs.update({'Return':'Vented Ø20 gravity drain → settling weir → screened pickup',
                    'Main circuit':'Pump → 1 µm nominal sediment element → upper and lower jets',
                    'Side circuit':'Filtered tee → controlled mixed bed → clean chamber → EC and temperature check'})
    c.seat['Process equipment']='Fit a matched EDM generator, isolating contacts, guarded wet cell and motion controller with gap feedback. Confirm materials and seals before wet testing.'
    c.principle+=(' The pump turns independently of wire transport. Use the feed and dancer controls to inspect the wire train. '
                  'Pump rotation demonstrates the mechanical drive. Flow, gap voltage, debris removal, wire bow and surface finish require physical tests.')
    c.steps.extend(['Isolate the wet zone from the slides and contacts. Route the open drain to the settling chamber and check overflow containment.',
                    'Fit the strainer and both cartridges. Connect the sediment outlet to the nozzle tee and the metered resin leg to the clean side.',
                    'With process energy isolated, leak-test the circuit. Measure both nozzle flows, filter pressure drop, return capacity, conductivity, temperature and low-level trips.',
                    'Commission with the machine integrator. Use measured tension and gap feedback. Inhibit discharge on feed loss, wire break, poor flushing or dielectric alarms. Inspect a test cut before accepting a finish.'])
