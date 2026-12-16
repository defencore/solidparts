"""Robot process tools. Published interfaces and illustrative internal geometry.
The wrist datum is at the rear. Local +Z points out towards the process.
"""
from math import cos, sin, radians, pi
from cell import Cell

AL = '#acbac7'
DARK = '#354456'
BLACK = '#202c38'
STEEL = '#798c9c'
BLUE = '#247cb5'
TEAL = '#198e91'
ORANGE = '#df7631'
GOLD = '#ba8a46'
RED = '#bc4141'
WHITE = '#dae1e6'
BC50 = 'ISO 9409-1-50-4-M6'


def pcd(c, body, p, d, z, length, n=4, offset=45, center=(0, 0)):
    for i in range(n):
        a = radians(offset+360*i/n)
        c.hole(body, (center[0]+p*.5*cos(a), center[1]+p*.5*sin(a), z), d, length)


def wrist(c, name='Wrist plate', z=0, d=70, h=10):
    c.cyl(name, (0, 0, z), d, h, STEEL)
    pcd(c, name, 50, 6.6, z-1, h+2)
    c.hole(name, (0, 0, z-1), 31.6, 3.5)
    c.hole(name, (25, 0, z-1), 6, 6)


def panel_head():
    c = Cell('panel-vacuum-head', 'Four-cup panel lifter',
             'Four independently sprung vacuum posts take up height differences across a sheet.',
             'Transfer a smooth 300 × 220 mm acrylic panel from a stack to a jig. All four lips must seal inside the outline.',
             'Machine a 220 × 170 × 10 mm aluminum plate to the hole pattern shown. Fit the posts with their nuts and screw the cups onto the lower threads. '
             'The two rows seat successively on a slightly tilted panel. Plunger travel is shown relative to the wrist. Springs, flexible lips, locknut flats and threads use rigid envelopes. '
             'Provide flexible vacuum lines with room for the moving stems, individual check valves, a monitored supply and a load-rated wrist interface. Validate holding force on the actual surface.',
             tags=['vacuum', 'EOAT', 'sheet transfer', 'Schmalz', 'вакуумний захват', 'присоски'])
    c.specs.update({'Cup spacing':'160 × 110 mm', 'Cup diameter':'80 mm', 'Plunger travel':'25 mm per post',
                    'Working compression':'15–18 mm', 'Unloaded lip plane':'Z = 102.4 mm'})
    c.seat.update({'Wrist':BC50, 'Post holes':'4 × Ø20.5 at X ±80 and Y ±55 mm', 'Supply':'4 × G1/8 female'})
    c.phases = ['First contact', 'Seat all cups', 'Hold vacuum', 'Release', 'Unload stems']
    c.box('Carrier', (-110,-85,0), (220,170,10), STEEL)
    pcd(c,'Carrier',50,6.6,-1,12)
    c.hole('Carrier',(0,0,-1),31.6,3.5)
    c.hole('Carrier',(25,0,-1),6,6)
    for x in (-42,42):
        c.hole('Carrier',(x,0,-1),40,12)
    for i, (x,y) in enumerate([(-80,-55),(80,-55),(-80,55),(80,55)],1):
        c.hole('Carrier',(x,y,-1),20.5,12)
        group = 'post'+str(i)
        travel = 18 if i<3 else 15
        c.joint(group,'Plunger '+str(i),'Z',[x,y,30],[0, -3 if i<3 else 0, -travel, -travel, -3 if i<3 else 0, 0],kind='slider')
        # The G1/4 thread projects 8.5 mm into the female cup fitting.
        a = ' '+str(i)
        c.ring('Guide'+a,(x,y,-10),20,13.5,40,GOLD)
        c.ring('Retainer'+a,(x,y,-8),26,20.1,8,DARK)
        c.ring('Clamp'+a,(x,y,10),26,20.1,8,DARK)
        c.ring('Stem'+a,(x,y,-10),13.15,6,86,AL,group=group)
        c.ring('Stop'+a,(x,y,61.5),17,13.2,6,GOLD,group=group)
        c.ring('Seat'+a,(x,y,67.5),19,13.3,13,STEEL,group=group)
        c.cone('Skirt'+a,(x,y,80.5),23,80,21.9,BLACK,group=group)
        c.hole('Skirt'+a,(x,y,79.5),6,24)
        c.cut_cone('Skirt'+a,(x,y,85),9,78,18.4)
    c.stock('fste-25-vg','Nonrotating spring plunger','Schmalz FSTE G1/4-AG 25 VG · 10.01.02.00570',
            'Use the M20 × 1.5 mount and supplied nut pair. Adjust all four unloaded heights together.',
            qty=4,bodies=['Guide 1','Retainer 1','Clamp 1','Stem 1','Stop 1'],
            specs={'Stroke':'25 mm','Height':'86 mm'},seat={'Cup':'G1/4 male','Vacuum':'G1/8 female'})
    c.stock('suf-80-nbr','Flat suction cup with nipple','Schmalz SUF 80 NBR-55 G1/4-IG · 10.01.01.14064',
            'One cup per post. Allow Ø87.1 mm for each loaded lip.',qty=4,bodies=['Seat 1','Skirt 1'],
            specs={'Height':'34.9 mm','Lip':'Ø80 mm'},seat={'Port':'G1/4 female'})
    c.stock('vacuum-carrier-blank','Vacuum head plate stock','EN AW-6082 T6 · 220 × 170 × 10 mm',
            'Buy a rectangular blank. Machine the four post holes, central wrist pattern and two reliefs to the included model.',bodies=['Carrier'],
            specs={'Finished size':'220 × 170 × 10 mm'}, seat={'Wrist':BC50})
    return c


def destacker():
    c = Cell('vacuum-sheet-separator','Vacuum sheet separator',
             'A vacuum-actuated piston reaches for the top sheet, seals and retracts to peel up one corner.',
             'Pick a veneer sheet at a corner before the robot starts a full transfer. Pair with a second pickup when the sheet needs support.',
             'Mount vertically above the stack. Connect vacuum to the head and fit the male-thread cup to the rod. Set the stack surface within the 28 mm reach. '
             'The study represents the self-reversing lift after the lip seals. Confirm separation with a double-sheet sensor. Port locations and the internal valve are schematic.',
             tags=['sheet feeder','Schmalz','vacuum','розділення листів','вакуумний циліндр'])
    c.specs.update({'Lift stroke':'28 mm','Cup diameter':'30 mm','Actuation':'Vacuum and return spring'})
    c.seat.update({'Housing':'Ø50 mm','Cylinder mount':'M8, check port orientation','Cup thread':'G1/8','Hose connection':'G1/8'})
    c.phases=['Reach sheet','Seal lip','Peel away','Hold sheet','Vent']
    c.covers=['Barrel', 'Gland']
    c.joint('rod','Vacuum piston','Z',[0,0,67],[0,28,28,0,0,0],kind='slider')
    c.cyl('Head',(0,0,0),50,16,BLUE)
    c.hole('Head',(0,0,-1),8,13)
    c.hole('Head',(0,-26,8),9.73,12,axis='Y')
    c.ring('Barrel',(0,0,16),48,32,41,AL)
    c.ring('Gland',(0,0,57),50,14.3,10,BLUE)
    c.ring('Piston',(0,0,17),31.8,4,9,DARK,group='rod')
    c.ring('Hollow rod',(0,0,26),14,4,43,STEEL,group='rod')
    c.hole('Hollow rod',(0,0,60),9.8,10)
    c.ring('Nipple',(0,0,61.5),9.7,4,7.5,GOLD,group='rod')
    c.ring('Adapter',(0,0,69),14,4,7,AL,group='rod')
    c.cone('Lip',(0,0,76),14,30,10.7,BLACK,group='rod')
    c.hole('Lip',(0,0,75),4,14)
    c.cut_cone('Lip',(0,0,79),5,29,8.7)
    c.stock('hs-28-32','Self-retracting vacuum lift cylinder','Schmalz HS 28-32 G1/8-IG · 10.01.07.00001',
            'Connect the vacuum port on the head. The cup is a separate order.',bodies=['Head','Barrel','Gland','Piston','Hollow rod'],
            specs={'Stroke':'28 mm','Extended length':'97 mm'},seat={'Vacuum and cup':'G1/8 female'})
    c.stock('suf-30-nbr','Small flat vacuum cup','Schmalz SUF 30 NBR-55 G1/8-AG · 10.01.01.14088',
            'Screw the 7.5 mm male thread into the piston rod.',bodies=['Nipple','Adapter','Lip'],
            specs={'Cup diameter':'30 mm','Lip offset':'17.7 mm'},seat={'Connection':'G1/8 male'})
    return c


def magnetic():
    c = Cell('magnetic-blank-transfer','Switchable magnetic blank picker',
             'A double-acting piston moves a permanent magnet toward or away from the pole face. A section through the housing shows the magnetic carriage.',
             'Lift a perforated steel stamping where vacuum cups cannot maintain a seal.',
             'Use the intact commercial head. Mount the four rear holes to a wrist plate and connect the two valve lines. '
             'Confirm pickup and release on the intended steel thickness, coating and air gap. The cutaway, internal travel and flux path are illustrative. No force model is implied.',
             tags=['MHM','magnetic gripper','магнітний захват','штампування'])
    c.specs.update({'Piston bore':'32 mm','Envelope':'50 × 50 × 63 mm','Actuation':'Double-acting air','Section travel shown':'24 mm'})
    c.seat.update({'Rear pattern':'4 × M5 on 38 mm square','Pneumatics':'2 × 1/8 ports, specify thread when ordering'})
    c.phases=['Engage magnet','Hold blank','Retract magnet','Blank released']
    c.covers=['Cylinder']
    c.joint('magnet','Magnet piston','Z',[0,0,12],[0,24,24,0,0],kind='slider')
    c.box('Manifold',(-25,-25,0),(50,50,12),STEEL)
    for x in (-19,19):
        for y in (-19,19):
            c.hole('Manifold',(x,y,-1),5,11)
    c.box('Cylinder',(-25,-25,12),(50,50,42),AL)
    c.hole('Cylinder',(0,0,11),32,44)
    c.cut('Cylinder',(-13,-26,11),(26,20,44))
    for z in (19,47):
        c.hole('Cylinder',(13,0,z),9.73,14,axis='X')
    c.cyl('Backing',(0,0,13),31.2,4,BLUE,group='magnet')
    c.cyl('Seal',(0,0,17),31.45,2,BLACK,group='magnet')
    c.cyl('Magnet',(0,0,19),30,10,RED,group='magnet')
    c.cyl('Pole carrier',(0,0,54),49,6,STEEL)
    c.ring('Outer pole',(0,0,60),40,28,3,DARK)
    c.cyl('Inner pole',(0,0,60),22,3,AL)
    c.stock('mhm32d-head','Magnetic gripper','SMC MHM-32D',
            'Order the assembled head. The piston and magnet shown through the section are captive.',
            specs={'Bore':'32 mm'},seat={'Mount':'4 × M5 on 38 mm square'})
    return c


def changer():
    c = Cell('qc11-docking','Pneumatic tool exchange coupling',
             'A wrist-side pilot seats into the tool plate and six service passages meet at the parting plane.',
             'Exchange a vacuum end effector and a gauging probe at a fixed tool rack.',
             'Mount the master with its original cover and supplied screws. Locate the tool plate by its Ø25 recess. '
             'The axial movement represents the robot approaching a supported tool, viewed in wrist coordinates. '
             'The actuator stays inside the master. The lock balls and seals are omitted. Provide the rack, valve and positive lock confirmation before lifting.',
             tags=['automatic tool changer','ATI','швидкозміна','заміна інструменту'])
    c.specs.update({'Coupled height':'36.1 mm','Pilot reach':'12.5 mm','Approach shown':'32 mm','Utilities':'6 pneumatic passages'})
    c.seat.update({'Master':'4 × M3 on Ø40 mm, Ø45 boss','Tool':'4 × M5 on Ø40 mm, Ø25 recess','Pneumatic ports':'M5'})
    c.phases=['Align pilot','Seat plates','Coupled','Undock','Clear rack']
    c.joint('tool','Docking approach','Z',[0,0,47.5],[0,-20,-32,-32,-18,0],kind='slider')
    c.cyl('Master',(0,0,0),50,15.5,ORANGE)
    c.cyl('Boss',(0,0,-3),45,3,AL)
    pcd(c,'Master',40,3.4,-1,18)
    pcd(c,'Boss',40,3.4,-4,5)
    c.ring('Pilot',(0,0,15.5),21,10,10,DARK)
    c.cone('Lead',(0,0,25.5),21,18,2.5,AL)
    c.hole('Lead',(0,0,25),10,4)
    c.cyl('Receiver',(0,0,47.5),50,20.6,STEEL,group='tool')
    c.hole('Receiver',(0,0,46.5),21.3,14)
    c.hole('Receiver',(0,0,62.9),25,7)
    pcd(c,'Receiver',40,5,60.1,9)
    for i,angle in enumerate((0,65,115,180,245,295)):
        x,y = 17*cos(radians(angle)),17*sin(radians(angle))
        c.hole('Master',(x,y,9),5,8)
        c.hole('Receiver',(x,y,46.5),5,8)
        c.ring('Seal '+str(i+1),(x,y,14.5),4.75,3,1,BLACK)
    for y in (-7,7):
        c.hole('Master',(-26,y,7),5,9,axis='X')
    c.stock('qc11-master','Locking master plate','ATI 9120-011M-000-000',
            'Attach the master to a compatible robot adapter with the supplied mounting set.',bodies=['Master','Boss','Pilot','Lead']+['Seal '+str(n) for n in range(1,7)],
            specs={'Stack height':'15.5 mm'},seat={'Bolt circle':'4 × M3 on Ø40 mm'})
    c.stock('qc11-tool','Interchangeable tool plate','ATI 9120-011T-000-000',
            'One receiver per tool. Locate the tool with the central register and manufacturer dowel pattern.',bodies=['Receiver'],
            specs={'Stack height':'20.6 mm'},seat={'Bolt circle':'4 × M5 on Ø40 mm'})
    return c


def indicator():
    c = Cell('robot-datum-probe','Touch-trigger datum probe',
             'A hinged ruby stylus deflects on a bore wall and reseats between touches.',
             'Locate a cast housing in a machine-tending fixture before loading. Opposed X touches establish the bore center.',
             'Fit the matched probe-ready shank, M4 stylus and radio interface. Calibrate the ball center after installation. '
             'Deflection is exaggerated for visibility. The hinge and shank are layout references. The actual trigger and deceleration distances must be measured.',
             tags=['Renishaw','touch probe','датчик дотику','вимірювання','контроль отворів'])
    c.specs.update({'Body':'Ø63 × 76 mm','Ball':'Ø6 mm','Stylus length':'50 mm','Indicated deflection':'±6°'})
    c.seat.update({'Rear':'Probe-ready shank, select for spindle','Stylus thread':'M4','Nominal tip center':'Z = 126 mm'})
    c.phases=['Touch left wall','Reseat','Touch right wall','Return to center']
    c.covers=['Sensor housing', 'Front bezel', 'Nose', 'Boot']
    c.joint('tip','Stylus deflection','Y',[0,0,70],[0,-6,0,6,0])
    c.cyl('Shank datum',(0,0,0),63,20,AL)
    c.hole('Shank datum',(0,0,-1),25,13)
    pcd(c,'Shank datum',48,5,-1,11)
    c.cyl('Radio window',(0,0,20),62,22,BLACK)
    c.cyl('Sensor housing',(0,0,42),63,15,AL)
    c.cyl('Front bezel',(0,0,57),59,4,DARK)
    c.cone('Nose',(0,0,61),56,25,15,STEEL)
    c.hole('Nose',(0,0,65),16,12)
    c.ring('Boot',(0,0,66),15.8,11,9,BLACK)
    c.cyl('Trigger seat',(0,0,67),8,9,AL,group='tip')
    c.hole('Trigger seat',(0,0,70),4.05,7)
    c.cyl('Thread',(0,0,70),4,6,STEEL,group='tip')
    c.cyl('Stylet base',(0,0,76),7,7,AL,group='tip')
    c.cyl('Ceramic',(0,0,83),4,42,WHITE,group='tip')
    c.sphere('Ruby',(0,0,126),6,RED,group='tip')
    c.hole('Ruby',(0,0,122),4.01,3)
    c.stock('rmp60-probe','Radio touch probe body','Renishaw RMP60',
            'Fit the compatible radio receiver and system-specific shank separately. Confirm the rear attachment with the supplier.',
            bodies=['Shank datum','Radio window','Sensor housing','Front bezel','Nose','Boot','Trigger seat'],
            specs={'Case':'Ø63 × 76 mm'},seat={'Stylus':'M4'})
    c.stock('m4-ruby-50','Ceramic stylus with ruby tip','M4 · Ø6 mm ruby · 50 mm length',
            'Choose a probe-compatible straight stylus. Length is measured to the ball center.',bodies=['Thread','Stylet base','Ceramic','Ruby'],
            specs={'Ball':'Ø6 mm','Length':'50 mm'},seat={'Mount':'M4'})
    return c


def pump():
    c = Cell('metered-liquid-dose','Positive-displacement dosing module',
             'A motorized syringe draws through one port and discharges through the other after the rotary valve changes position.',
             'Feed a traversing dispensing tip on an automated fill station. A 30 mm metering stroke displaces 5 mL nominally.',
             'Install the pump on the cell frame or on the moving head after checking its mass. Connect the reservoir and tip to opposite valve ports. '
             'Supply 24 VDC and a serial controller. Prime and calibrate with the working fluid. The barrel is sectioned, the seal clearance is exaggerated and the valve marker indicates routing. '
             'The rear mounting features and port clocking are illustrative. Confirm against the ordered pump revision.',
             tags=['Tecan','liquid handling','syringe pump','дозатор','шприцевий насос'])
    c.specs.update({'Metering stroke':'30 mm','Nominal displacement':'5 mL per stroke','Drive':'Ball screw and selector motor','Control':'RS-232 / RS-485'})
    c.seat.update({'Space allowance':'46 × 115 × 127 mm, excluding tubing','Ports':'1/4-28','Supply':'24 VDC'})
    c.phases=['Aspirate','Switch to outlet','Dispense','Return to inlet']
    c.covers=['Drive','Barrel']
    c.couplings={'plunger':'screw'}
    c.principle+=' The section shows a representative 5 mm lead screw and nut. Rotate the input one turn for 5 mm of carriage movement. The selector has its own actuator.'
    c.joint('screw','Metering screw','Z',[0,6,5],[0,-2160,-2160,0,0])
    c.joint('plunger','Metering carriage','Z',[0,-14,38],[0,-30,-30,0,0],kind='slider')
    c.joint('valve','Port selector','Y',[0,-22,108],[0,0,90,90,0])
    c.box('Drive',(-22.25,0,0),(44.5,83.8,127),DARK)
    c.cut('Drive',(-8,-1,5),(16,14,46))
    for x in (-16,16):
        for z in (7,120):
            c.hole('Drive',(x,74,z),4,12,axis='Y')
    for n in range(5):
        c.cut('Drive',(19,12+n*10,58),(5,4,55))
    c.box('Valve block',(-17,-24,91),(34,24,34),WHITE)
    c.hole('Valve block',(-18,-14,108),6.35,36,axis='X')
    c.hole('Valve block',(0,-14,90),6.35,11)
    c.cyl('Selector',(0,-28,108),25,4,BLUE,axis='Y',group='valve')
    c.cut('Selector',(-2,-29,109),(4,3,13))
    c.box('Carriage',(-6,-23,38),(12,35,8),STEEL,group='plunger')
    c.hole('Carriage',(0,6,37),10,10)
    c.ring('Ball nut',(0,6,38),10,6.2,8,TEAL,group='plunger')
    c.cyl('Screw shaft',(0,6,5),6,46,GOLD,group='screw')
    c.cut('Screw shaft',(2.2,5.4,4),(2,1.2,48))
    c.box('Screw index',(2.2,5.45,5),(.65,1.1,46),BLACK,group='screw')
    c.hole('Drive',(0,6,50),10,13)
    c.cyl('Motor shaft',(0,6,51),9.8,12,STEEL,group='screw')
    # Five millilitres over a 30 mm stroke fixes the effective bore.
    bore = (4*5000/(30*pi))**.5
    c.ring('Barrel',(0,-14,52),18,bore,36,WHITE)
    c.cut('Barrel',(-5,-24,51),(10,6,38))
    c.ring('Collar',(0,-14,88),17,3,3,GOLD)
    c.ring('Stem',(0,-14,91),6.3,3,6,AL)
    c.cyl('Metering rod',(0,-14,46),8,37,AL,group='plunger')
    c.cyl('Piston seal',(0,-14,83),bore-.24,5,TEAL,group='plunger')
    c.stock('xc-metering-pump','Programmable three-port pump','Tecan Cavro XC · 20738291',
            'Use the polymer non-distribution valve with the serial controller board. Specify the syringe separately.',
            bodies=['Drive','Valve block','Selector','Carriage'],specs={'Travel':'30 mm'},seat={'Connection':'1/4-28'})
    c.stock('xc-glass-syringe','Glass metering syringe','Tecan XC 5 mL · 20729936',
            'Couple the glass barrel to the center valve port and the plunger to the drive carriage.',
            bodies=['Barrel','Collar','Stem','Metering rod','Piston seal'],specs={'Capacity':'5 mL'},seat={'Valve':'1/4-28'})
    return c


def floating_wrist():
    c = Cell('xy-insertion-compensator','Floating assembly wrist',
             'Two lateral degrees of freedom and a small rotation let a tooling plate follow a lead-in chamfer.',
             'Insert a keyed connector into a fixture when the gripped housing has small lateral and yaw errors.',
             'Install the compensation unit between the robot and the connector gripper. Unlock during alignment, unload the springs after insertion and center before locking. '
             'The two guided slides illustrate the available compliance. The actual centering springs, lock and output fastener pattern require the manufacturer drawing.',
             tags=['SCHUNK','XY compensation','insertion','компенсатор','встановлення роз’ємів'])
    c.specs.update({'Housing':'Ø65 × 48 mm','Lateral compliance':'±2.5 mm','Rotation allowance':'±12°','Example offset':'1.8 × 1.2 mm and 7°'})
    c.seat.update({'Robot side':BC50,'Tool side':'AGE-XY-050 tool adapter','Lock':'Pneumatic'})
    c.phases=['Locate feature','Correct yaw','Follow lead in','Seat connector','Unload']
    c.joint('x','Lateral X','X',[0,0,18],[0,1.8,1.8,1.8,1.8,0],kind='slider')
    c.joint('y','Lateral Y','Y',[0,0,26],[0,0,0,-1.2,-1.2,0],kind='slider',parent='x')
    c.joint('yaw','Yaw correction','Z',[0,0,36],[0,0,7,7,7,0],parent='y')
    wrist(c,d=65,h=10)
    c.cyl('Lock body',(0,0,10),65,8,BLUE)
    c.hole('Lock body',(0,-34,14),5,12,axis='Y')
    c.cut('Lock body',(-24,-7,15),(48,14,4))
    c.cyl('X carrier',(0,0,18.1),59,8,AL,group='x')
    c.join_box('X carrier',(-20,-6.8,15.1),(40,13.6,4))
    c.cut('X carrier',(-7,-24,23),(14,48,4))
    c.cyl('Y carrier',(0,0,26.2),59,8,DARK,group='y')
    c.join_box('Y carrier',(-6.8,-20,23.1),(13.6,40,4))
    c.ring('Bearing',(0,0,34.2),41,28.2,3.8,AL,group='y')
    c.cyl('Bearing hub',(0,0,34.2),28,4.0,STEEL,group='yaw')
    c.cyl('Output plate',(0,0,38.2),59,9.8,BLUE,group='yaw')
    pcd(c,'Output plate',40,5,39.5,10)
    c.hole('Output plate',(0,0,45),22,4)
    c.cut('Output plate',(-1,-31,44),(2,15,5))
    c.stock('age-xy-050','Locking XY compensation unit','SCHUNK AGE-XY-050 · 324450',
            'Use the purchased unit with integrated return springs. Select the gripper adapter for the actual tooling.',
            specs={'XY':'±2.5 mm','Yaw':'±12°'},seat={'Wrist':BC50})
    return c


def screwdriver():
    c = Cell('retracting-screwdriver','Retracting electric screwdriver',
             'The shank advances through a fixed guide. Rotation starts after the bit reaches the work.',
             'Seat a captive M4 cover screw on an electronics enclosure. One turn follows a 0.7 mm pitch.',
             'Use the OnRobot mounting kit and matched bit system. Align the spindle with the tapped hole, set the axial feed and verify the torque program on the joint. '
             'The first 50 mm illustrates free travel. The final turn advances 0.7 mm. The housing, bit carrier and connector outlines are schematic. Screw presenter and controller are separate.',
             tags=['OnRobot','automatic screwdriver','викрутка','закручування гвинтів'])
    c.specs.update({'Shank stroke':'55 mm','Programmed reach':'50.7 mm','Pitch':'0.7 mm per turn','Housing reference':'308 × 86 × 114 mm'})
    c.seat.update({'Tool connection':'OnRobot Quick Changer','Wrist adapter':BC50,'Bit':'Match driver insert to screw recess'})
    c.phases=['Extend shank','Engage','Half turn','Seat screw','Withdraw']
    c.covers=['Feed body', 'Guide']
    c.joint('reach','Shank feed','Z',[0,0,203],[0,45,50,50.35,50.7,0],kind='slider')
    c.joint('spin','Bit rotation','Z',[0,0,300],[0,0,0,180,360,360],parent='reach')
    wrist(c,d=76,h=10)
    c.cyl('Quick connector',(0,0,10),76,15,ORANGE)
    c.box('Driver',(-43,-43,25),(86,114,132),DARK)
    for i in range(5):
        c.cut('Driver',(-32,-44,50+11*i),(64,4,5))
    c.box('I O connector',(-20,41,157),(40,25,12),STEEL)
    c.hole('I O connector',(0,53,162),14,9)
    c.cyl('Motor nose',(0,0,157),80,31,AL)
    c.ring('Feed body',(0,0,188),55,32,65,BLUE)
    c.ring('Guide',(0,0,253),40,23,55,DARK)
    c.ring('Carriage',(0,0,191),31.8,14.1,10,AL,group='reach')
    c.ring('Sleeve',(0,0,201),21.8,14.1,65,STEEL,group='reach')
    c.cyl('Spindle',(0,0,191),13.95,80,DARK,group='spin')
    c.cyl('Socket',(0,0,271),17,16,GOLD,group='spin')
    c.cut('Socket',(-3,-10,274),(6,4,10))
    c.cyl('Bit',(0,0,287),6.35,13,AL,group='spin')
    c.box('Blade',(-2.7,-.65,300),(5.4,1.3,4),BLACK,group='spin')
    c.stock('or-screwdriver-set','Electric screwdriver package','OnRobot Screwdriver · Quick Changer kit',
            'Order the screwdriver kit with wrist coupling and a matched insert for M4 screws.',
            specs={'Shank stroke':'55 mm'},seat={'Wrist adapter':BC50})
    return c


def edge_follower():
    c = Cell('radial-deburring-spindle','Compliant edge deburring spindle',
             'A pneumatic spindle pivots inside a compliant body while the burr turns about its own moving centerline.',
             'Follow a molded housing perimeter with a small cylindrical burr, allowing for variation in the flash line.',
             'Use the rear dovetail mount with the BC50 adapter. Supply separate regulated air circuits for the motor and radial compliance. '
             'The example shows approximately 3 mm collet deflection in one plane over one slowed revolution. The internal centering ring and flutes are simplified. Check the actual tool projection and spindle limits.',
             tags=['ATI','deburring','floating spindle','зняття задирок','шпиндель'])
    c.specs.update({'Wrist adapter':'ATI 9005-50-6080','Spindle':'340 W air motor','Rear face to collet':'226.4 mm','Illustrated tilt':'±0.79°'})
    c.seat.update({'Mount':BC50,'Collet':'1/4 inch','Motor hose':'10 mm OD','Compliance hose':'4 mm OD'})
    c.phases=['Load edge','Follow edge','Opposite side','Center tool']
    c.covers=['Body']
    c.joint('float','Radial compliance','Y',[0,0,8.7],[0,.79,0,-.79,0])
    c.joint('spin','Burr spindle','Z',[0,0,226.4],[0,90,180,270,360],parent='float')
    wrist(c,name='Dovetail',z=-14,d=83,h=14)
    c.ring('Body',(0,0,0),83.1,44,112,ORANGE)
    c.cut('Body',(-45,28.6,-1),(90,18,114))
    for x in (-24.1,24.1):
        for z in (9.5,86):
            c.hole('Body',(x,20.6,z),5,10,axis='Y')
    c.hole('Body',(0,-44,31),10,14,axis='Y')
    c.hole('Body',(0,-44,80),4,12,axis='Y')
    c.ring('Nose seal',(0,0,112),67,32,6,BLACK)
    c.cyl('Air motor',(0,0,3),38.7,100,DARK,group='float')
    c.cyl('Spindle barrel',(0,0,103),25.4,87.5,AL,group='float')
    c.cone('Transition',(0,0,190.5),25.4,16,12,DARK,group='float')
    c.cyl('Rotor',(0,0,202.5),15,12.5,STEEL,group='spin')
    c.ring('Collet',(0,0,215),15.9,6.4,11.4,BLACK,group='spin')
    c.cut('Collet',(-10,-9,216),(20,2.5,9))
    c.cyl('Shank',(0,0,215),6.35,32,AL,group='spin')
    c.cyl('Burr',(0,0,247),9.5,16,STEEL,group='spin')
    pcd(c,'Burr',10,1.7,246,18,9,0)
    c.stock('rc340-deburr','Radially compliant air spindle','ATI 9150-RC-340',
            'Order the air spindle with its standard 1/4 inch collet.',
            bodies=['Body','Nose seal','Air motor','Spindle barrel','Transition','Rotor','Collet'],
            specs={'Overall length':'226.4 mm','Motor':'340 W'},seat={'Collet':'Ø6.35 mm'})
    c.stock('rc340-adapter','Style A rear dovetail adapter','ATI 9005-50-6080',
            'Use the adapter kit with its supplied alignment hardware. Dovetail form is represented by its mounting envelope.',
            bodies=['Dovetail'],seat={'Mount':BC50})
    c.stock('cylindrical-rotary-burr','Cylindrical carbide burr','Ø9.5 × 16 mm head · 1/4 inch shank',
            'Choose the cut and speed rating for the material and motor. Adjust the tip position for the actual stickout.',
            bodies=['Shank','Burr'],seat={'Shank':'Ø6.35 mm'})
    return c


def sander():
    c = Cell('orbital-finisher','Orbital finishing head',
             'A 2.5 mm eccentric carries a perforated pad. Its floating bearing isolates the pad from direct spindle rotation.',
             'Sand a flat composite panel with a robot following overlapping passes. Reserve perimeter clearance for the orbit and extraction line.',
             'Mount the sander with the quick coupling and route dust extraction to the moving head. Align the disc with the pad holes. '
             'The study isolates one orbit with pad orientation held constant to show eccentric motion. Free pad spin varies under load. Housing and dust routing are schematic.',
             tags=['OnRobot','orbital sander','orbital','орбітальне шліфування','полірування'])
    c.specs.update({'Pad diameter':'127 mm','Orbit':'Ø5 mm','Swept diameter':'132 mm','Backing height':'9.5 mm'})
    c.seat.update({'Mount':'OnRobot Quick Changer with BC50 adapter','Disc':'127 mm hook and loop, match hole pattern'})
    c.phases=['Quarter orbit','Half orbit','Three quarters','Full orbit']
    c.covers=['Skirt']
    c.joint('ecc','Eccentric drive','Z',[0,0,152],[0,90,180,270,360])
    c.joint('bearing','Floating pad bearing','Z',[2.5,0,172],[0,-90,-180,-270,-360],parent='ecc')
    wrist(c,d=80,h=12)
    c.cyl('Changer',(0,0,12),78,16,ORANGE)
    c.cyl('Motor',(0,0,28),87,79,DARK)
    for j in range(4):
        c.cut('Motor',(-25,-44,41+j*11),(50,5,5))
    c.cone('Shroud',(0,0,107),87,116,32,STEEL)
    c.ring('Skirt',(0,0,139),116,92,28,BLACK)
    c.cyl('Eccentric',(0,0,139),54,19,ORANGE,group='ecc')
    c.cyl('Crank pin',(2.5,0,158),24,11,AL,group='ecc')
    c.cyl('Backing plate',(2.5,0,169),127,5,DARK,group='bearing')
    c.cyl('Foam',(2.5,0,174),127,4.5,BLACK,group='bearing')
    c.cyl('Abrasive',(2.5,0,178.5),127,.8,GOLD,group='bearing')
    for body in ('Backing plate','Foam','Abrasive'):
        pcd(c,body,80,10,168,14,8,0,(2.5,0))
    c.stock('orbital-sander-kit','Electric orbital sanding package','OnRobot Sander · 5 inch backing pad',
            'Use the tool with its standard backing plate and robot-specific mounting kit.',
            bodies=['Wrist plate','Changer','Motor','Shroud','Skirt','Eccentric','Crank pin','Backing plate','Foam'],
            specs={'Orbit diameter':'5 mm'},seat={'Wrist':BC50})
    c.stock('abrasive-127','Perforated sanding disc','Ø127 mm · hook and loop',
            'Match the hole pattern to the actual pad. Select grit for the coating.',bodies=['Abrasive'],seat={'Backing':'Hook and loop'})
    return c


def milling():
    c = Cell('er16-trimming-head','ER16 trimming spindle',
             'A bearing-supported rotor drives an ER16 tool from a fixed 43 mm clamping neck.',
             'Mount on a rigid Cartesian robot for trimming thermoformed plastic. Check the swept nut against raised edges.',
             'Clamp only the 43 mm collar in a split mount and fit a matched collet. Set tool length from the actual assembly. '
             'The animation is a single slowed revolution. The motor shell and flute relief are approximate. Provide a rigid carriage, speed control, enclosure and chip extraction.',
             tags=['AMB','milling','routing','обрізка','фрезерний шпиндель','ER16'])
    c.specs.update({'Spindle':'1050 W','Tool':'Ø6 mm two-flute cutter','Example projection':'30 mm','Drive':'Electric'})
    c.seat.update({'Clamp':'Ø43 mm Euro neck','Chuck':'ER16','Shank':'6 mm'})
    c.phases=['Quarter turn','Half turn','Three quarters','Full turn']
    c.joint('spin','Collet rotation','Z',[0,0,195],[0,90,180,270,360])
    c.cyl('Rear cap',(0,0,0),66,32,BLACK)
    c.cyl('Windings',(0,0,32),69,87,BLUE)
    for angle in range(0,360,45):
        x,y = 32*cos(radians(angle)),32*sin(radians(angle))
        c.hole('Windings',(x,y,31),7,89)
    c.cyl('Fan casing',(0,0,119),75,32,DARK)
    for i in range(4):
        c.cut('Fan casing',(-24,-39,124+i*6),(48,8,3))
    c.cone('Front bearing',(0,0,151),75,48,18,AL)
    c.cyl('Clamping neck',(0,0,169),43,21,STEEL)
    c.covers=['Windings','Fan casing','Front bearing','Clamping neck']
    c.principle+=' Hide the motor shell to see the rotor, shaft and cooling impeller rotating with the tool. Rotor and fan dimensions illustrate the working principle.'
    c.hole('Windings',(0,0,31),44,89)
    c.hole('Fan casing',(0,0,118),56,34)
    c.hole('Front bearing',(0,0,150),16.1,20)
    c.hole('Clamping neck',(0,0,168),16.1,23)
    c.cyl('Rotor',(0,0,190),24,9,AL,group='spin')
    c.join_cyl('Rotor',(0,0,35),16,156)
    c.join_cyl('Rotor',(0,0,37),42,78)
    for angle in range(0,360,30):
        x,y=21*cos(radians(angle)),21*sin(radians(angle))
        c.hole('Rotor',(x,y,36),3,80)
    c.ring('Impeller',(0,0,128),54,16,3,GOLD,group='spin')
    for angle in range(0,360,60):
        c.join_box('Impeller',(9,-1,130),(17,2,12))
        c.rotate('Impeller',60)
    c.ring('Nut',(0,0,199),28,18,17,DARK,group='spin')
    for y in (-15,12):
        c.cut('Nut',(-16,y,198),(32,3,19))
    c.ring('Collet',(0,0,199),17.9,6.05,17,STEEL,group='spin')
    c.cyl('Cutter',(0,0,199),6,47,AL,group='spin')
    for x in (-2.7,2.7):
        c.hole('Cutter',(x,0,230),3,18)
    c.stock('fme-1050-p','Electric milling motor','AMB 1050 FME-P 230 V · 06082701',
            'Specify the ER16 version with integrated 43 mm clamping collar.',
            bodies=['Rear cap','Windings','Fan casing','Front bearing','Clamping neck','Rotor','Impeller','Nut'],
            specs={'Motor':'1050 W'},seat={'Clamp':'43 mm'})
    c.stock('er16-collet-six','Spring collet','ER16 · 6 mm',
            'Seat in the retaining nut before mounting to the spindle. Collet slots and taper are simplified.',
            bodies=['Collet'],seat={'Bore':'Ø6 mm'})
    c.stock('trim-cutter-six','Two-flute end mill','Ø6 × 16 mm · 6 mm shank',
            'A 47 mm long cutter is shown with 30 mm free projection. Match speed rating to the spindle.',
            bodies=['Cutter'],seat={'Shank':'Ø6 mm'})
    return c


def z_compliance():
    c = Cell('axial-seat-compensator','Axial seating compensator',
             'A guided tool plate takes up height error during a vertical seating operation. A pneumatic lock holds it for transfer.',
             'Seat a plastic lid on a varying stack height. The example uses 6 mm of the available 8 mm travel.',
             'Fit between robot and lid tooling. Release the lock for the seating move, unload, then relock. '
             'Independent guide columns show the axial degree of freedom. The internal spring and locking piston are omitted. Verify the tool-side adapter and lock sequence for the selected hardware.',
             tags=['SCHUNK','compliance','Z compensation','осьовий компенсатор','посадка кришки'])
    c.specs.update({'Envelope':'64 × 64 × 53 mm','Available stroke':'8 mm','Example compression':'6 mm','Return':'Spring'})
    c.seat.update({'Robot side':BC50,'Tool side':'AGE-Z 2 size 50 adapter','Lock':'Compressed air'})
    c.phases=['Unlock','Preload','Seat lid','Unload','Lock']
    c.covers=['Housing']
    c.joint('z','Axial compliance','Z',[0,0,42],[0,0,-2,-6,0,0],kind='slider')
    c.box('Housing',(-32,-32,0),(64,64,32),BLUE)
    pcd(c,'Housing',50,6.6,-1,12)
    c.hole('Housing',(0,0,-1),31.6,3.5)
    c.hole('Housing',(25,0,-1),6,6)
    c.hole('Housing',(0,-33,17),5,10,axis='Y')
    c.hole('Housing',(0,0,9),22.3,25)
    c.cyl('Center guide',(0,0,19),22,23,STEEL,group='z')
    for n,(x,y) in enumerate(((24,0),(-24,0),(0,24),(0,-24)),1):
        c.hole('Housing',(x,y,21),9.2,12)
        c.cyl('Guide '+str(n),(x,y,30),9,12,AL,group='z')
    c.box('Tool plate',(-31,-31,42),(62,62,11),DARK,group='z')
    pcd(c,'Tool plate',50,6,44,10)
    c.hole('Tool plate',(0,0,49),31.6,5)
    c.stock('age-z2-050','Spring return Z compensation unit','SCHUNK AGE-Z 2-050-1 · 324453',
            'Use the locking version. Payload, moment and return force depend on the attached tooling.',
            specs={'Travel':'8 mm'},seat={'Mount':BC50})
    return c


def printhead():
    c = Cell('dual-filament-printhead','Dual-drive filament printhead',
             'A pair of opposed hobbed wheels feeds filament toward the hot end. A cutaway exposes both wheels and their retraction motion.',
             'Mount a direct-drive printhead on a small Cartesian robot for conformal bead deposition on curved parts.',
             'Use the 1.75 mm direct kit with its motor, fan and temperature controller. The feed is computed at a nominal 3.875 mm rolling radius. '
             'The cycle shows a prime and matching retract. Calibrate feed with the fitted hobs. The section omits the front cover, gearing, tensioner and wiring. Verify the mounting slot positions on the actual kit.',
             tags=['E3D','Revo','3D printing','extruder','3D друк','екструдер'])
    c.specs.update({'Filament':'Ø1.75 mm','Nozzle':'0.4 mm','Prime and retract':'12 mm','Drive':'Opposed feed wheels'})
    c.seat.update({'Mount':'M3 T-slot hardware','Nominal mounting plate':'5 mm','Heater':'24 V configuration'})
    c.phases=['Prime','Dwell','Retract','Ready']
    angle = 180*12/(pi*3.875)
    c.covers=['Drive housing']
    c.joint('feed','Filament travel','Z',[0,0,0],[0,12,12,0,0],kind='slider')
    c.cyl('Filament',(0,0,-32),1.75,73,ORANGE,group='feed')
    c.box('Stepper',(-21,9,0),(42,22,42),DARK)
    c.box('Drive housing',(-21,-10,0),(42,19,42),STEEL)
    c.cut('Drive housing',(-14,-11,13),(28,20,16))
    c.hole('Drive housing',(0,0,-1),2.2,44)
    # Open C rails for the two T-nuts, with a narrow mouth for the screws.
    for x in (-15,15):
        c.cut('Stepper',(x-3.1,26,-1),(6.2,2.8,44))
        c.cut('Stepper',(x-1.7,27,-1),(3.4,6,44))
    for side,key in ((-1,'left'),(1,'right')):
        x=4.75*side
        a=side*angle
        c.joint(key,key.title()+' hob','Y',[x,0,21],[0,a,a,0,0])
        c.cyl(key.title()+' shaft',(x,-6,21),3,15,AL,axis='Y',group=key)
        c.ring(key.title()+' hob',(x,-5,21),7.75,3.05,10,GOLD,axis='Y',group=key)
        c.hole(key.title()+' hob',(x,-6,23.7),1.2,5,axis='Y')
    c.ring('Inlet',(0,0,-6),8,2.2,6,BLACK)
    c.ring('Heat break',(0,0,42),6,2.1,22,AL)
    for i in range(4):
        c.ring('Fin '+str(i+1),(0,0,42+3*i),19,6.05,1.5,DARK)
    c.ring('Heater',(0,0,57),16,6.1,7,BLACK)
    c.cone('Nozzle',(0,0,64),8,1,5,GOLD)
    c.hole('Nozzle',(0,0,63),.4,7)
    c.stock('hemera-xs-kit','Direct drive extrusion kit','E3D Revo Hemera XS · 24 V · 1.75 mm',
            'Select the complete direct-drive kit with heater, nozzle, fan and supplied M3 T-nuts.',
            bodies=[name for name in c.parts if name!='Filament'],specs={'Nozzle':'0.4 mm'},seat={'Mount':'M3 T-nuts'})
    c.stock('polymer-feedstock','Polymer filament','Ø1.75 mm thermoplastic',
            'The short segment is a sample of a continuous feed from a spool. Choose polymer to suit the substrate.',
            bodies=['Filament'],specs={'Diameter':'1.75 mm'},seat={'Feed path':'1.75 mm extruder'})
    return c


def filer():
    c = Cell('compliant-air-file','Reciprocating slot finisher',
             'A pneumatic file slides along its own axis while a compliant joint permits a small lateral deflection.',
             'Finish the parallel walls of an injection-molded slot where a rotary burr would round the inside corners.',
             'Bolt the side flat to a matching plate and connect separate air supplies for drive and compliance. '
             'Fit the flat file with a 5 mm shank. The study slows two reciprocations and shows a small tool lean. '
             'The compliance mechanism, hose ends and file teeth are simplified. Confirm file reach and mounting datums with the supplier.',
             tags=['ATI','filing','reciprocating tool','пневмонапилок','обробка пазів'])
    c.specs.update({'Stroke':'5 mm','Shown deflection':'0.9°','Housing OD':'109.2 mm','Chuck travel from housing':'127.6–132.6 mm'})
    c.seat.update({'Side mount':'4 × M6, depth 9 mm','File shank':'Ø5 mm, insertion 18 mm','Hoses':'10 mm drive and 4 mm compliance'})
    c.phases=['Advance','Return','Advance under load','Unload']
    c.joint('lean','Radial float','X',[0,0,11.1],[0,.9,.9,.9,0])
    c.covers=['Cylinder', 'Nose', 'Nose guide']
    c.joint('stroke','File stroke','Z',[0,0,246.3],[0,5,0,5,0],kind='slider',parent='lean')
    c.ring('Cradle',(0,0,0),109.2,60,118.7,ORANGE)
    c.cut('Cradle',(-60,40.6,-1),(120,20,121))
    for x in (-31.8,31.8):
        for z in (11.1,88.9):
            c.hole('Cradle',(x,31.6,z),6,12,axis='Y')
    c.hole('Cradle',(0,-56,71),4,16,axis='Y')
    c.ring('Seal',(0,0,118.7),96,60,5,BLACK)
    c.cyl('Cylinder',(0,0,0),50.8,177.8,STEEL,group='lean')
    c.hole('Cylinder',(0,0,-1),10,14)
    c.cone('Nose',(0,0,177.8),50.8,27,20,DARK,group='lean')
    c.ring('Nose guide',(0,0,197.8),26,14.2,18,AL,group='lean')
    c.cyl('Slider',(0,0,198),14,30,STEEL,group='stroke')
    c.ring('Chuck',(0,0,228),18,5.05,18.3,BLACK,group='stroke')
    c.hole('Chuck',(0,-10,236),4,10,axis='Y')
    c.cyl('File shank',(0,0,228.3),5,29,AL,group='stroke')
    c.box('Flat file',(-5,-2,257.3),(10,4,60),STEEL,group='stroke')
    for i in range(12):
        c.cut('Flat file',(-6,-2.5,263+4*i),(12,1,1))
    c.stock('crt12-file','Pneumatic reciprocating tool','ATI 9150-CRT-12-5',
            'Specify the 5 mm chuck. The rectangular file in the standard set is shown. Replacement reference 3710-50-1459.',
            specs={'Stroke':'5 mm'},seat={'Mount':'4 × M6 on side flat'})
    return c


def designs():
    yield panel_head()
    yield destacker()
    yield magnetic()
    yield changer()
    yield indicator()
    yield pump()
    yield floating_wrist()
    yield screwdriver()
    yield edge_follower()
    yield sander()
    yield milling()
    yield z_compliance()
    yield printhead()
    yield filer()
