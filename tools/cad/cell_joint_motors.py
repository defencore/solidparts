"""Low-speed pin cycloid with replaceable tilt-free output journal. Millimetres."""
from math import cos,sin,pi,dist
from cmath import exp
from cell import Cell

MOTOR='s42p3-40-31-22-2-4p5-5-24-15-0p5-0'
STEEL,BLUE,BLACK,ORANGE,WHITE,TEAL='#94a5b5','#4574aa','#35414b','#e58d30','#d4dbe2','#23958d'


def circle(count,radius,phase=0):
    for i in range(count):
        t=i*2*pi/count+phase
        yield (radius*cos(t),radius*sin(t))


def cycloid():
    # Transform each fixed pin to the moving disc. Offset its path by
    # the radius plus running clearance along the inner unit normal.
    pitch,e,pins,roller=36,1.5,12,3
    boundary=[]
    for k in range(11*32):
        theta=k*2*pi/(11*32)
        a=pitch*exp(1j*theta)
        b=e*exp(1j*theta*pins)
        normal=(a-pins*b)/abs(a-pins*b)
        boundary.append(a-b-(roller+.1)*normal)
    # Check distance to actual chord segments over the entire tooth period.
    edges=[(a,b-a) for a,b in zip(boundary,boundary[1:]+boundary[:1])]
    gap=20
    for k in range(1801):
        t=k*2*pi/(11*1800)
        pin=pitch*exp(1j*t)-e*exp(1j*pins*t)
        for a,v in edges:
            if abs(a-pin)>6:continue
            proj=max(0,min(1,((pin-a)/v).real))
            gap=min(gap,abs(pin-a-v*proj)-roller)
    assert gap>.04,gap
    c=Cell('cycloidal-actuator','Cycloidal joint · 11∶1',
           'A NEMA 17 drives an eccentric bearing. An eleven-lobe disc orbits against twelve steel pins and turns a four-pin output carrier in reverse.',
           'Build a bench prototype of a low-speed camera pan joint or an encoder test axis. The single disc is unbalanced. Add an external support for cantilever loads.',
           'Machine the five custom parts from their separate files. Bolt the motor to the rear plate, press the fixed pins in 5 mm and seat the D-bore eccentric on the flat. '
           'Fit the 6000 in the disc and slide it over the eccentric. Seat the four carrier pins 6.4 mm into the rear of the flange. '
           'Fit the 6808 into the bridge and install the carrier, registering its pins in the Ø8.2 windows. Use a suitable retaining fit or bearing retainer for the axial seats. '
           'Close on four spacers. The narrow tap bores are nominal thread envelopes. Verify fits, axial retention and backlash on samples. '
           'Turn the unpowered shaft through eleven revolutions before attaching tooling. Supply a stepper driver and a rigid base. Bearing races are shown without balls.',
           tags=['cycloidal reducer','cycloid','eccentric','NEMA17','циклоїдальний редуктор','привід суглоба'])
    c.phases=['First quadrant','Half turn','Third quadrant','One input turn']
    c.specs={'Drive':'NEMA 17 · Ø5 D shaft','Input / output':'−11∶1','Output per turn':'−32.727°','Eccentricity':'1.5 mm','Disc':'11 lobes · 352 profile vertices','Pin circle':'12 × Ø6 on Ø72','Minimum nominal pin clearance':f'{gap:.3f} mm','Carrier':'4 × Ø5 on Ø44, Ø8.2 windows'}
    c.seat={'Rear plate':'4 × Ø4.5 through on Ø88, 45° clocking','Motor':'4 × M3 on 31 mm square · Ø22.2 pilot','Tool face':'4 × M4 on Ø28 mm, 45° clocking, 7 mm depth','Axial passage':'Ø12 through flange, motor shaft behind','Bearings':'6000 input · 6808 output'}
    c.covers=['Front bridge','Output carrier','Output inner race','Output outer race']
    c.joint('servo','Motor shaft','Z',(0,0,0),[0,90,180,270,360])
    c.joint('disc','Relative cycloid rotation','Z',(e,0,0),[-k*90*12/11 for k in range(5)],parent='servo')
    c.joint('carrier','Tool rotation','Z',(0,0,0),[-k*90/11 for k in range(5)])
    c.box('Motor body',(-21.15,-21.15,-40),(42.3,42.3,40),BLACK)
    c.join_cyl('Motor body',(0,0,-1),22,3)
    c.hole('Motor body',(0,0,-2),5.3,5)
    c.cyl('Shaft',(0,0,0),5,24,STEEL,group='servo')
    c.cut('Shaft',(-3,2,9),(6,1,16))
    c.use('nema17-stepper',MOTOR,'Select the 40 mm body with a 24 mm projecting shaft and 15 mm long flat.')
    c.ring('Motor plate',(0,0,0),100,22.2,8,BLUE)
    for j,(x,y) in enumerate(circle(4,15.5*2**.5,pi/4)):
        c.hole('Motor body',(x,y,-4.5),3,5)
        c.hole('Motor plate',(x,y,-1),3.4,10)
        c.hole('Motor plate',(x,y,6),6,3)
    for x,y in circle(4,44,pi/4):
        c.hole('Motor plate',(x,y,-1),4.5,10)
    c.use('socket-head-cap','m3-10','Motor screws in Ø6 counterbores, 4 mm engagement.',4)
    for i,(x,y) in enumerate(circle(pins,pitch)):
        c.hole('Motor plate',(x,y,3),6,6)
        c.cyl(f'Fixed roller {i+1}',(x,y,3),6,20,WHITE)
    c.use('dowel-pin','d6-20','Stationary ring pins. Use a lubricated running surface.',12)
    # A milled flat bears against the shaft. The first 9 mm is full-round.
    c.cyl('Eccentric',(e,0,9.25),10,11.5,STEEL,group='servo')
    c.hole('Eccentric',(0,0,9),5.02,12)
    c.join_box('Eccentric',(-1.5,2.01,9.25),(3,.85,11.5))
    # Keep both races explicitly attached to their respective bodies.
    c.ring('Cam inner race',(e,0,12),15,10,8,WHITE,group='servo')
    c.ring('Cam outer race',(e,0,12),26,15.3,8,BLACK,group='disc')
    c.use('ball-bearing','6000','Fit between the eccentric and disc. Seat both races at Z12 to Z20.')
    c.profile('Cycloidal disc',[(e+q.real,q.imag) for q in boundary],12,8,ORANGE,'disc')
    c.hole('Cycloidal disc',(e,0,11),26,10)
    c.cyl('Output carrier',(0,0,21),56,6.8,TEAL,group='carrier')
    c.join_cyl('Output carrier',(0,0,27.5),40,10.5)
    c.hole('Output carrier',(0,0,20),12,19)
    for i,(x,y) in enumerate(circle(4,22)):
        c.hole('Cycloidal disc',(e+x,y,11),8.2,10)
        c.hole('Output carrier',(x,y,20),5,7.5)
        c.cyl('Output pin '+str(i+1),(x,y,9.4),5,18,STEEL,group='carrier')
    for x,y in circle(4,14,pi/4):
        c.hole('Output carrier',(x,y,31),4,8)
    c.use('dowel-pin','d5-18','Press into the rear face on the 44 mm pitch circle.',4)
    c.ring('Front bridge',(0,0,28),100,52,7,BLUE)
    for i,(x,y) in enumerate(circle(4,44)):
        c.hole('Motor plate',(x,y,2),4,7)
        c.ring('Post '+str(i+1),(x,y,8),8,4.5,20,STEEL)
        c.hole('Front bridge',(x,y,27),4.5,9)
        c.hole('Front bridge',(x,y,32),7.5,4)
    # Open windows over the fixed rollers, preserving four full-width webs.
    for x,y in circle(8,37,pi/8):
        c.hole('Front bridge',(x,y,27),15,9)
    c.ring('Output inner race',(0,0,28),45,40,7,WHITE,group='carrier')
    c.ring('Output outer race',(0,0,28),52,45.2,7,BLACK)
    c.use('thin-section-bearing','6808','Retain both races in the front bridge and carrier journal.')
    c.use('round-spacer','m4-20','Separate the bridge from the rear plate at four points.',4)
    c.use('socket-head-cap','m4-30','Fit in recessed seats on the front bridge, 6 mm nominal engagement.',4)
    for slug,name,stock,note in [
        ('back','Motor plate','Aluminium Ø100 × 8','Tap the four cardinal outer holes M4. The diagonal holes secure the joint to its host.'),
        ('cam','Eccentric','Steel Ø10 × 11.5','Wire-cut the D bore 1.5 mm off center. Set the flat 2.01 mm from the motor center.'),
        ('disc','Cycloidal disc','POM Ø72 × 8','Machine the profile about the Ø26 bore. Offset the cutter to the outside and finish the bearing seat to suit the purchased race.'),
        ('carrier','Output carrier','Aluminium Ø56 × 17','Turn the Ø40 journal concentric to the hub. Tap the four front holes M4.'),
        ('bridge','Front bridge','Aluminium Ø100 × 7','Bore the central Ø52 seat to the actual bearing fit.')]:
        c.stock('cycloid-'+slug,name,stock,note,bodies=[name],specs={'Operation':'Custom machining'})
    return c


def designs():
    yield cycloid()
