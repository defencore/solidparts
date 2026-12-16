"""Serial T8 module assemblies. Run with optional item IDs to regenerate and test.

The frames below are expressed at the output mounting plane, in millimetres.
Each moving occurrence is a rigid group of purchased units attached to one
output flange. Tapped holes, adapter fasteners and electronics are simplified.
"""
from collections import Counter
import json
import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from configure_pairs import read, write
from enclosure_parts import box, drill, round_bar
import module_links
from motion import ROOT, Part, run

HERE = ROOT.parent / 'robotics'
HUB, MOTOR, BLACK, SILVER = '#ced4db', '#cb6636', '#414d61', '#74879d'
STUDY = 'Coordinated cycle'
STEPS = 48
# One link symbol between consecutive axes. Tubes run along local +X and
# are clocked about that axis. Bracket outer faces are 36.85 and 65 mm out.
TURNS = {'P': 0, 'X': 90, 'F': 180}
CAPTIONS = {'P': 'parallel', 'X': 'quarter turn', 'F': 'opposed', 'B': 'outside elbow'}


def station(link, tube=150):
    if link == 'B':
        return [0, -84.85, 65], 90
    twist = TURNS[link]
    a = math.radians(twist)
    return [tube+25, round(-71*math.sin(a), 5), round(23+71*math.cos(a), 5)], twist


def phase(settings, angle):
    home, sweep, delay = settings
    return home+sweep*math.sin(math.radians(angle+delay))


def fk(frames, cycle, adjustments=None):
    """World mount frames. SolidCraft joint.create uses world-space at assembly time."""
    def mix(x,y,angle):
        c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        return ([c*a+s*b for a,b in zip(x,y)], [-s*a+c*b for a,b in zip(x,y)])
    origin, x, y, z = [0,0,0], [1,0,0], [0,1,0], [0,0,1]
    result = []
    for i,f in enumerate(frames):
        u,v,w = f['origin']
        origin = [p+a*u+b*v+c*w for p,a,b,c in zip(origin,x,y,z)]
        y,z = mix(y,z,f['twist'])
        ref = dict(point=origin, x=x, z=z)
        x,y = mix(x,y,phase(f['law'],cycle)+(adjustments[i] if adjustments else 0))
        result.append((ref,[x,y,z,origin]))
    return result


def parameter(p, name, value, note='', unit='deg'):
    p.add('parameters.add', name=name, expression=str(value), unit=unit, favorite=bool(note),
          **({'comment': note} if note else {}))


def shift(p, who, delta, turn=0, axis='X'):
    opt = dict(axis=[int(a == axis) for a in 'XYZ'], angle=turn) if turn else {}
    p.add('solid.move', name=who+' register '+str(len(p.steps)), bodies=[who], translate=delta, **opt)


def ring(p, who, z, d, h, center=False):
    # Eight M5 threads at 45 degree intervals. Alternate clearance pattern
    # on the bracket kits. Use nominal thread envelopes in the hubs.
    for i in range(8):
        a = math.radians(22.5+45*i)
        drill(p, who, [17.5*math.cos(a), 17.5*math.sin(a), z], d, h, who+f' bolt {i+1}')
    if center:
        drill(p, who, [0, 0, z], 15, h, who+' cable passage')


def back(p, who, z, d, h):
    for x in (-24, 24):
        for y in (-20, 20):
            drill(p, who, [x, y, z], d, h, who+f' mount {x} {y}')


def housing(p, who):
    # Local rear datum z=0. Reserve the full 126.98 x 74 mm body, including
    # the connector tail. The flange turns inside the shallow front register.
    round_bar(p, who, [0,0,0], 74, 46)
    box(p, who, [0,-37,0], 71, 74, 46, who+' controller')
    box(p, who, [69,-31,3], 20.98, 62, 40, who+' connector')
    for i in (-1, 1):
        box(p, who, [83, i*14-8, 10], 9, 16, 25, who+f' socket {i}', 'cut')
    drill(p, who, [0,0,-1], 'Passage', 49, who+' wiring bore')
    drill(p, who, [0,0,37.8], 47.4, 10, who+' rotary register')
    back(p, who, -1, 5, 10)
    for i in range(4):
        box(p, who, [31+9*i,-30,44], 4, 60, 3, who+f' cooling channel {i}', 'cut')
    p.finish(who, MOTOR, material='Aluminum')


def flange(p, who):
    round_bar(p, who, [0,0,-10], 47, 10)
    drill(p, who, [0,0,-11], 'Passage', 12, who+' cable bore')
    ring(p, who, -8, 5, 9)
    box(p, who, [10,-1,-1], 15, 2, 2, who+' index', 'cut')
    p.finish(who, HUB, material='Aluminum')


def foot(p, who):
    box(p, who, [-46,-33,-5], 92, 66, 5)
    drill(p, who, [0,0,-6], 'Opening', 7, who+' cable path')
    back(p, who, -6, 5.5, 7)
    for x in (-38.1, 38.1):
        for y in (-25.4, 25.4):
            drill(p, who, [x,y,-6], 6.86, 7, f'Rail position {x} {y}')
    p.finish(who, BLACK, material='Aluminum')


def elbow(p, who):
    box(p, who, [-27,-36.85,0], 54, 63.85, 5)
    ring(p, who, -1, 5.5, 7)
    drill(p, who, [0,0,-1], 'Opening', 7, who+' feedthrough')
    box(p, who, [-30,-36.85,4], 60, 5, 88, who+' vertical plate')
    drill(p, who,[0,-38,65], 'Opening', 8, who+' outlet', 'Y')
    for x in (-24, 24):
        for y in (-20, 20):
            drill(p, who,[x,-38,65+y], 5.5, 8, who+f' mount {x} {y}', 'Y')
    p.finish(who, BLACK, material='Aluminum')


def tube_link(p, who, length, detailed=True):
    # 32 x 29 mm stock. A through drill makes both opposed index holes.
    round_bar(p, who, [0,0,0], 32, length, axis='X')
    drill(p, who, [-1,0,0], 'TubeID', length+2, who+' ID', 'X')
    for n in range(length//25 if detailed else 0):
        x = 12.5+25*n
        drill(p, who, [x,0,-17], 2.025, 34, who+f' index Z{n}', 'Z')
        drill(p, who, [x,-17,0], 2.025, 34, who+f' index Y{n}', 'Y')
    p.finish(who, SILVER, material='Aluminum')


def adapter(p, who, output):
    # A tube clamp is supplied as a complete kit. The envelope unites both
    # halves and omits the package hardware. The seat and tube touch at Ø32.
    backedge = 24 if output else 30
    box(p, who, [-backedge,-25,0], 35.5+backedge, 50, 3.8)
    if output:
        ring(p, who, -1, 5.5, 6, True)
    else:
        back(p, who, -1, 5.5, 6)
        drill(p, who, [0,0,-1], 15, 6, who+' wiring')
    box(p, who, [12.5,-24,3.7], 23, 48, 39.3, who+' clamp')
    drill(p, who, [12,0,23], 'TubeOD', 24, who+' seat', 'X')
    for x in (17.5,30.5):
        for y in (-20,20):
            drill(p, who, [x,y,32], 5.5, 12, who+f' cap {x} {y}')
    p.finish(who, BLACK, material='Aluminum')


def build_stage(p, step, link, length):
    prefix = 'S'+str(step)+' '
    flange(p, prefix+'hub')
    if not link:
        return
    if link == 'B':
        elbow(p, prefix+'elbow')
        housing(p, prefix+'case')
        shift(p, prefix+'case', [0,-36.85,65], 90)
    else:
        adapter(p, prefix+'mount', True)
        tube_link(p, prefix+'tube', length, False)
        shift(p, prefix+'tube', [12.5,0,23])
        adapter(p, prefix+'saddle', False)
        shift(p, prefix+'saddle', [0,0,23], 180, 'Y')
        housing(p, prefix+'case')
        shift(p, prefix+'case', [0,0,23])
        for body in ('saddle', 'case'):
            shift(p, prefix+body, [length+25,0,23], TURNS[link])


def stage_details(i, link, length):
    """Motor i belongs to the previous stage, its hub to this one."""
    if link=='-':
        label = 'Tool flange'
        drives = 'turns the tool flange about its bore. Attach the tool on the eight M5 seats.'
    elif link=='B':
        label = 'Outside elbow'
        drives = f'turns elbow A-2220-01 and carries the J{i+1} housing.'
    else:
        label = f'{length} mm tube'
        drives = (f'turns adapter A-2218-01, tube PM-2200-0{length//150} and saddle A-2219-01. '
                  f'The saddle carries the J{i+1} housing.')
    role = 'Base swivel' if i==1 else 'Tool rotation' if link=='-' else 'Elbow rotation' if link=='B' else 'Link rotation'
    return dict(name=f'J{i} · {role}',component=f'J{i} · {label}',drives='HEBI T8-16+ '+drives)


def actuator_model(layout, angles, lengths, base=True, reference=None):
    p = Part()
    parameter(p, 'DriveAngle', 0, '0 to 360 deg. Adds a cycle offset to the current joint pose. Reopen the original for the saved study.')
    parameter(p, 'Passage', 15, 'Through bore of the T8 actuator.', 'mm')
    if base:
        parameter(p, 'Opening', 19.6, 'Nominal wiring aperture of the bracket plates.', 'mm')
        if any(l!='B' for l in layout):
            parameter(p, 'TubeOD', 32, unit='mm')
            parameter(p, 'TubeID', 29, unit='mm')
    for i, (home, sweep, delay) in enumerate(angles, 1):
        parameter(p, f'Center{i}', home, f'J{i} cycle center about local Z. Direct joint moves add to this setting.')
        parameter(p, f'Arc{i}', sweep, f'J{i} peak excursion. For manual movement use Drive on J{i} or drag the flange off center.')
        parameter(p, f'Axis{i}', f'Center{i} + Arc{i} * sin(DriveAngle + {delay} deg)')
    if base:
        foot(p, 'Rail foot')
        shift(p, 'Rail foot', [0,0,-48])
    housing(p, 'Base case')
    shift(p, 'Base case', [0,0,-48])
    keys = []
    frames = []
    at, twist = [0,0,0], 0
    parent='root'
    for i, (link, length, params) in enumerate(zip(layout+'-', [*lengths,0], angles, strict=True), 1):
        details=stage_details(i,link,length)
        name=details['component']
        p.add('component.create', name=name, parent='root', grounded=False)
        if reference:
            p.add('component.metadata.set',component=name,part_number=f'{reference}-J{i}',
                  description=details['drives'],properties={
                      'Drive':details['name'],'Actuator':'HEBI T8-16+',
                      'Motor mount':f'J{i-1} link' if i>1 else 'Rail plate A-2228-01',
                      'Initial angle':f'{phase(params,0):.6g} deg'})
        build_stage(p, i, link if link!='-' else '', length)
        p.add('component.activate', component='root')
        frames.append(dict(origin=at, twist=twist, law=params,**details))
        # Expressions on joint coordinates lock a drag in SolidCraft. Offset
        # the frame instead and leave the revolute coordinate free. Subtract
        # the initial value so the stored study angles remain absolute.
        start=phase(params,0)
        p.add('joint.create', name=details['name'], type='revolute', flip=True,
              angle=f'Axis{i} - ({start:.12g} deg)', values=[start],
              a=dict(occurrence=parent, **fk(frames,0)[-1][0]),
              b=dict(occurrence=name+':1', point=[0,0,0], z=[0,0,1], x=[1,0,0]))
        parent=name+':1'
        keys.append(dict(joint=details['name'], points=[[k, phase(params,360*k/STEPS)] for k in range(STEPS+1)]))
        if link!='-':
            at, twist = station(link, length)
    p.add('motion.study',name=STUDY,steps=STEPS,keys=keys)
    return p,frames


def dump(v):
    return json.dumps(v, ensure_ascii=False)


def write_item(group, slug, info, variants):
    path = HERE / group / slug
    yml = ''.join(f'{key}: {dump(value)}\n' for key,value in info.items())
    (path/'item.yml').write_text(yml+'variants:\n'+''.join('  - '+dump(v)+'\n' for v in variants))
    lines = ['# '+info['name'], info['description'], info['application'], '## Assembly and adjustment', info['principle']]
    if info.get('bom'):
        lines += ['## Mechanical bill of materials', '\n'.join(
            f"- {r['quantity']} × {r['item']} ({r['variant']}) — {r['note']}" for r in info['bom'])]
    (path/'README.md').write_text('\n\n'.join(lines)+'\n')


def index(group, title, note, items):
    folder = HERE/group
    folder.mkdir(parents=True,exist_ok=True)
    (folder/'index.yml').write_text(f'name: {dump(title)}\ndescription: {dump(note)}\nitems:\n'+
                                    ''.join('  - '+name+'/item.yml\n' for name in items))


ACTUATOR = 't8-rotary-module'
RAIL = 't8-rail-plate'
ELBOW = 't8-light-elbow'
OUT = 't8-output-adapter'
BACK = 't8-housing-adapter'
TUBE = 't8-index-tube'
# These are complete mechanical purchase units. Count fasteners included with
# the mount kits once, as part of the kit, rather than duplicating order lines.
PARTS = {
    ACTUATOR: ('T8-16+ hollow rotary actuator', 'T8-16+', 'Housing and independently rotating output with eight M5 seats on a 35 mm pitch circle.',
               'Center1 sets the middle angle. Set Arc1 to zero to hold a pose or play Coordinated cycle in SolidCraft.',
               'Output plane is 48 mm above the housing datum. Align local Z to the shaft and X along the zero mark.',
               {'Cable bore':'15 mm','Body width':'74 mm','Axial span':'48 mm','Flange bolts':'8 × M5'} ),
    RAIL: ('T8 extrusion foot kit', 'A-2228-01', 'A flat rail plate with a central cable opening and four mounting corners.',
           'Opening adjusts the cable path. Match the 76.2 × 50.8 mm outer pattern to the extrusion slots.',
           'Fit to the base actuator with four included M5×10 flat heads. Attach to a compatible rail with the four supplied ¼-20 screws and slot nuts.',
           {'Thickness':'5 mm','Footprint':'92 × 66 mm'}),
    ELBOW: ('T8 outside elbow kit', 'A-2220-01', 'A lightweight 90° adapter between the output of one actuator and the rear of the next.',
            'Opening sets the cable port. Use the outside configuration with the upper face toward local −Y.',
            'Set the second shaft 65 mm above the first output. Use the supplied M5×10 screws and alignment pins.',
            {'Axis height':'65 mm','Face offset':'36.85 mm'}),
    OUT: ('T8 output tube adapter kit', 'A-2218-01', 'Output flange adapter with integral tube socket shown in the clamped position.',
          'TubeOD is the installed tube diameter. The tube axis sits 23 mm over the output face.',
          'Mount on the driving flange with supplied M5×10 screws. Lock the indexed tube using the supplied pin, cap and four M5×16 screws.',
          {'Tube seat':'32 mm','Axis height':'23 mm'}),
    BACK: ('T8 housing tube adapter kit', 'A-2219-01', 'Tube clamp with a rectangular mounting pattern to support the far actuator.',
           'TubeOD is the installed tube diameter. Preserve the 23 mm offset from the housing plane to the center of the tube.',
           'Fit to the next housing with supplied M5×10 screws. Lock the tube with the supplied pin, cap and four M5×16 screws.',
           {'Tube seat':'32 mm','Axis height':'23 mm'}),
    TUBE: ('R/T indexed robot tube', 'PM-2200', 'Aluminum link with four radial rows of indexing holes spaced at 25 mm.',
           'Choose the stock length first. TubeID sets the inside diameter. The indexed extensions are 175 and 325 mm.',
           'Engage the first and last stations with the two clamp pins. Clock the distal adapter in 90° increments.',
           {'Diameter':'32 mm','Inside diameter':'29 mm','Index pitch':'25 mm'}),
}
MODEL_NOTE = 'These are mounting envelopes. Threads, small alignment features, kit screws, internal drives and cabling are omitted.'
MOTION_NOTE = ('In SolidCraft drag the tool flange near its rim to reposition the chain, or drive a single joint under Joints. '
               'J1 moves the whole arm. Each following T8 motor turns its own flange and carries the remaining links. '
               'Manual adjustments and DriveAngle offsets add together. Reopen the original before playing Coordinated cycle.')


def stock():
    for slug, (name, number, description, guide, assembly, specs) in PARTS.items():
        folder = HERE/'parts/module-parts'/slug
        folder.mkdir(parents=True,exist_ok=True)
        variants = []
        for n in ([150,300] if slug==TUBE else [0]):
            path = folder/('variants/300.sc' if n==300 else 'model.sc')
            path.parent.mkdir(parents=True, exist_ok=True)
            p = Part()
            if slug==ACTUATOR:
                p,_=actuator_model('',[[0,75,0]],[],False)
            elif slug in (OUT,BACK):
                parameter(p,'TubeOD',32,'Seated diameter in the closed clamp.','mm')
                adapter(p,'Adapter',slug==OUT)
            elif slug==TUBE:
                parameter(p,'TubeID',29,'Inside diameter of the 32 mm tube.','mm')
                tube_link(p,'Tube',n)
            else:
                parameter(p,'Opening',19.6,'Cable aperture in the bracket.','mm')
                (foot if slug==RAIL else elbow)(p,'Bracket')
            p.add('inspect.measure')
            p.add('inspect.interference')
            with TemporaryDirectory() as td:
                test = td+'/model.sc'
                measure = run(p.steps,'--save',test)[-2]
                assert all(b['closed'] and b['volume_mm3']>0 for b in measure['bodies'])
                write(path,dict(read(test),name=name))
            options = {'Length':f'{n} mm'} if n else {}
            extra = {'Order code': 'PM-2200-01' if n==150 else 'PM-2200-02'} if n else {}
            variants.append(dict(id=str(n) if n else 'default',options=options,specs={**specs,**extra}))
        info = dict(name=name, source='Purchased',standard=number,description=description,
                    application=assembly,principle=guide+' '+MODEL_NOTE,keywords=['HEBI','T8-16+','robot joint','модуль робота'])
        if slug==ACTUATOR:
            info['robotAxes']=[dict(origin=[0,0,0],twist=0,law=[0,75,0])]
        write_item('parts/module-parts',slug,info,variants)
        print(slug,flush=True)
    index('parts/module-parts','Modular arm hardware','Purchased rotary modules, mounting kits and hollow links.',PARTS)


# Geometry distinguishes layouts. A terminal rotary flange is always an
# independent actuator. Letter codes are internal and never substitute for
# dimensions or mounting instructions in the bill of materials.
DESIGNS = [
    ('pan-tilt-head','Pan and tilt head','B',[0],
     [(5,40,0),(5,24,90)], 'The outside elbow combines vertical pan with a short horizontal tilt axis.',
     'Point a compact optical head from a fixed rail.', 'панорама нахил камера'),
    ('radial-index-head','Radial indexing head','P',[150],
     [(30,29,0),(-20,-29,0)], 'A parallel shaft at the end of a radial tube counterrotates by the base sweep.',
     'Carry a fixture around a circular arc while preserving its in-plane heading.', 'індексація поворот'),
    ('offset-roll-head','Offset roll head','X',[300],
     [(20,25,0),(10,60,90)], 'A tube with a quarter twist carries a tangential spindle across a circular inspection lane.',
     'Roll a probe about a horizontal axis as the base sweeps around a station.', 'обертання датчик'),
    ('down-facing-turret','Downward inspection turret','F',[150],
     [(0,36,0),(10,24,180)], 'A half-twisted link reverses the output normal and brings the spindle below the main link.',
     'Overhang a handling line from an elevated rail with free space under the flange.', 'турель контроль'),
    ('compact-orientation-wrist','Three-axis orientation wrist','BB',[0,0],
     [(12,25,0),(30,18,90),(5,30,180)], 'Two outside elbows arrange three independently driven axes in a compact serial wrist.',
     'Adjust a light tool around a local work area with a short offset between pivots.', 'зап’ястя орієнтація'),
    ('elevation-boom','Elevation boom with leveling wrist','BP',[0,300],
     [(20,18,0),(32,20,90),(-32,-20,90)], 'A pan elbow raises the arm while parallel pitch and wrist axes cancel their relative inclination.',
     'Move an observation platform between low and high inspection positions.', 'стріла висота'),
    ('spherical-scan-boom','Pan and elevation roll boom','BX',[0,150],
     [(30,27,0),(42,20,90),(0,40,180)], 'A short shoulder and quarter-turned forearm turn the last spindle out of the pitch plane.',
     'Position an inspection reflector and independently adjust its cross-axis angle.', 'поворот стріла'),
    ('counterface-boom','Inboard service arm','BF',[0,300],
     [(10,24,0),(30,16,90),(18,25,270)], 'The reverse link places a return-facing spindle on the inner side of a lifting boom.',
     'Reach into the inner side of an elevated fixture with a rotary service head.', 'обслуговування всередину'),
    ('planar-transfer-arm','Planar transfer arm','PP',[300,150],
     [(14,22,0),(-54,30,90),(40,22,180)], 'Three parallel axes drive a two-link planar reach and an independent final yaw.',
     'Lay out an XY transfer path and orient a part at its destination.', 'маніпулятор перенесення'),
    ('planar-tilt-arm','Planar arm with tilt wrist','PB',[150,0],
     [(5,25,0),(15,40,90),(0,25,180)], 'A radial link and a short elbow combine two horizontal sweeps with a horizontal wrist spindle.',
     'Pitch a sensor after sweeping it over a small circular work area.', 'нахил маніпулятор'),
    ('side-spindle-arm','Side spindle transfer arm','PX',[150,150],
     [(-10,27,0),(50,21,90),(5,38,180)], 'The first two shafts sweep a horizontal workspace. A quarter twist puts the tool normal across the second link.',
     'Approach a vertical panel and turn the tool about a horizontal axis.', 'бічний шпиндель'),
    ('inverted-planar-arm','Inverted planar placement arm','PF',[150,150],
     [(0,26,0),(-58,27,90),(10,40,180)], 'A parallel elbow feeds a return-facing flange below the forearm. Its positive angle runs opposite the base yaw.',
     'Place an underslung sensor over a low work surface.', 'позиціювання зверху'),
    ('offset-elbow-lift','Offset elbow lift','XP',[150,150],
     [(26,20,0),(42,24,90),(-10,33,180)], 'A tangential elevation hinge sits one link away from the pedestal. The terminal axis stays parallel to that hinge.',
     'Move a platform up and over an obstruction beside the base.', 'підйом ліктьовий'),
    ('offset-scan-wrist','Outboard scan wrist','XB',[150,0],
     [(16,22,0),(80,14,90),(-25,32,180)], 'A cantilever moves a two-axis elbow wrist outside the support column.',
     'Point a probe into a recessed opening without putting the column above the opening.', 'зап’ястя зонд'),
    ('cross-axis-lift','Cross-axis lift','XX',[150,150],
     [(14,18,0),(67,21,90),(0,38,180)], 'Successive quarter twists turn the tool axis out of the plane of the elevated forearm.',
     'Angle a measurement fixture across the lifting plane.', 'підйом поворот'),
    ('dual-pitch-positioner','Dual-pitch positioner','BPP',[0,150,150],
     [(18,16,0),(55,18,90),(-50,26,180),(0,28,270)], 'A base elbow carries a shoulder, folding forearm and pitch wrist on parallel pivots.',
     'Set reach and height independently before adjusting the tool pitch.', 'плече лікоть'),
    ('elevating-roll-wrist','Elevating arm with elbow wrist','BPB',[0,150,0],
     [(10,20,0),(48,15,90),(-12,20,180),(-15,30,270)], 'A pitch boom drives the second elbow. Its outside plate turns the last axis across the preceding wrist.',
     'Inspect the underside of an inclined surface from an elevated side mount.', 'нахил зап’ястя'),
    ('planar-roll-wrist','Planar transfer with side wrist','PPB',[150,150,0],
     [(10,22,0),(48,27,90),(15,20,180),(10,20,270)], 'Three parallel turning axes set planar position and heading. A short elbow carries the fourth, transverse orientation axis.',
     'Present a sensor to multiple sides of a part on a horizontal table.', 'подача датчик'),
    ('offset-pitch-arm','Offset shoulder positioner','XPP',[150,150,150],
     [(-4,20,0),(58,20,90),(-47,19,180),(5,20,270)], 'A quarter-turn root link moves the elevation pair outboard and a final parallel pivot trims tool pitch.',
     'Route an articulated arm around a central obstruction on a test stand.', 'позиціонер плече'),
    ('two-plane-transfer','Two-plane transfer arm','PXP',[150,150,150],
     [(6,22,0),(46,25,90),(38,23,180),(-38,-23,180)], 'A planar two-link stage carries an elevating and counter-pitching pair on a transverse shaft.',
     'Combine a lateral reach with a vertical lift while keeping the last joint level in the lift plane.', 'перенесення підйом'),
]


def order(layout,lengths,index):
    quantities = Counter({ACTUATOR:len(layout)+1, RAIL:1})
    for link,length in zip(layout,lengths,strict=True):
        if link=='B':
            quantities[ELBOW]+=1
        else:
            quantities[OUT]+=1
            quantities[BACK]+=1
            quantities[length]+=1
    rows=[]
    for i,(part,n) in enumerate(quantities.items(),1):
        slug = TUBE if isinstance(part,int) else part
        code = PARTS[slug][1] if slug!=TUBE else f'PM-2200-0{part//150}, {part} mm aluminum tube'
        note = f'HEBI {code}. '+PARTS[slug][4]
        rows.append(dict(item=slug, variant=str(part) if slug==TUBE else 'default',
                         code=f'ARM.{index:02}.00.{i:03}', quantity=n, note=note))
    return rows


def verify(path,frames):
    q = Part()
    q.add('joint.list')
    q.add('inspect.measure')
    # Trace an eccentric point so even a stationary wrist axis contributes.
    def tip(angle):
        x,_,_,point = fk(frames,angle)[-1][1]
        return [v+12*c for v,c in zip(point,x)]
    tool=frames[-1]['component']+':1'
    q.add('motion.trace',occurrence=tool,point=tip(0),study=STUDY,samples=STEPS+1)
    q.add('motion.interference',study=STUDY,budget_s=150)
    angles=(0,93,241,360)
    for a in angles:
        q.add('parameters.change',changes={'DriveAngle':f'{a} deg'})
        q.add('component.list')
        q.add('inspect.interference')
    # Drive every shaft independently. Compare every component frame including
    # the free tool, then change DriveAngle to test the combined pose.
    adjustments=[0]*len(frames)
    for i,f in enumerate(frames):
        adjustments[i]=3 if i%2==0 else -3
        q.add('joint.drive',joint=f['name'],value=phase(f['law'],0)+adjustments[i])
        q.add('component.list')
    q.add('parameters.change',changes={'DriveAngle':'5 deg'})
    q.add('component.list')
    q.add('inspect.interference')
    joints,measure,trace,sweep,*reports=run(q.steps,'--in',path)
    assert all(b['closed'] and b['volume_mm3']>0 for b in measure['bodies'])
    assert not any(joints[k] for k in ('conflicts','floating','errors')), path
    assert trace['stopped_at'] is None and len(trace['points'])==STEPS+1, trace
    assert sweep['clear'] and not sweep['truncated'] and sweep['samples']==STEPS+1, sweep
    for k,point in enumerate(trace['points']):
        assert math.dist(tip(360*k/STEPS), point)<.002, (path, k,tip(360*k/STEPS),point)
    def check_pose(tree,a,deltas=None):
        for (_,expected),node in zip(fk(frames,a,deltas),tree['components'][0]['children'],strict=True):
            err = max(math.dist(x,y[:3]) for x,y in zip(expected,node['transform']))
            assert err<.0001,(path,a,deltas,err)
    reports=iter(reports)
    for a in angles:
        edit,tree,_=next(reports),next(reports),next(reports)
        assert not edit['errors'],edit
        check_pose(tree,a)
    for i in range(len(frames)):
        drive,tree=next(reports),next(reports)
        assert drive['moved'] and not drive['errors'] and not drive['conflicts'],drive
        check_pose(tree,0,adjustments[:i+1]+[0]*(len(frames)-i-1))
    assert not next(reports)['errors']
    check_pose(next(reports),5,adjustments)
    # A direct drive can work even when drag is locked. Exercise the reach
    # solver on a freshly reopened archive at a known reachable point.
    drag=Part()
    drag.add('joint.reach',occurrence=tool,at=tip(0),point=tip(5),continuous=True)
    drag.add('inspect.interference')
    reach,_=run(drag.steps,'--in',path)
    assert reach['moved'] and reach['error_mm']<.005 and not reach['errors'] and not reach['conflicts'],reach


def generate(index, row):
    id_,name,layout,lengths,angles,description,application,tags=row
    reference=f'ARM.{index:02}.00.000'
    p,frames=actuator_model(layout,angles,lengths,reference=reference)
    p.add('document.metadata.set',values=dict(project='SolidParts Robotics',part_number=reference,
          description=application+' '+MOTION_NOTE+' '+MODEL_NOTE))
    where=HERE/'modules'/id_
    where.mkdir(parents=True,exist_ok=True)
    try:
        with TemporaryDirectory() as td:
            raw=td+'/raw.sc'
            file=td+'/editable.sc'
            run(p.steps,'--save',raw)
            write(file,dict(read(raw), name=name))
            verify(file,frames)
            module_links.save_module(where, Path(file).read_bytes())
    except Exception:
        print('FAILED',id_,flush=True)
        raise
    describe(index,row,frames)
    print('Verified',id_,flush=True)


def describe(index,row,frames):
    id_,name,layout,lengths,angles,description,application,tags=row
    instructions = []
    for i,(link,length) in enumerate(zip(layout,lengths),1):
        connection = ('outside elbow facing local −Y' if link=='B' else
                      f'{length} mm tube, {length+25} mm extension, {TURNS[link]}° twist')
        instructions.append(f'J{i} to J{i+1} uses the {connection}.')
    if any(lengths):
        instructions.append('Measure twist around the outgoing +X tube. Insert the pins in the first and last index holes, shown on the tube part.')
    guide = MOTION_NOTE+' '+' '.join(instructions)+' '+(
        'DriveAngle runs from 0° to 360°. From the original pose, each joint follows Center + Arc × sin(DriveAngle + phase). '
        'Check cable clearance and joint torque with the actual tool installed. '+MODEL_NOTE)
    info = dict(name=name, standard=f'ARM.{index:02}.00.000',source='Assembly',family='robot-module',
                description=description,application=application,principle=guide,
                keywords=['T8-16+','HEBI','serial robot','robot arm',f'{len(frames)}R','робот','маніпулятор',tags],
                bom=order(layout,lengths,index), robotAxes=frames)
    variant = dict(id='default',options={},specs={'Rotary axes':str(len(frames)),'Input':f'J1–J{len(frames)} independently or DriveAngle',
        'Frame sequence':' → '.join(CAPTIONS[c] for c in layout),
        **{f'J{i} center, arc, phase':f'{home}°, {sweep}°, {delay}°' for i,(home,sweep,delay) in enumerate(angles,1)},
        'Mounting kits':'Include screws and pins','Scope':'Mechanical layout only. Provide a rail, power, controller, harness and tool separately.'},
        seat={'Rail pattern':'76.2 × 50.8 mm','Output':'8 × M5 on Ø35 mm','Cable bore':'15 mm'})
    write_item('modules',id_,info,[variant])


if __name__=='__main__':
    args=sys.argv[1:]
    if not args or 'stock' in args:
        stock()
    assert len(DESIGNS)==len(set(d[2] for d in DESIGNS))==20
    assert len(set(d[0] for d in DESIGNS))==20
    for idx,row in enumerate(DESIGNS,1):
        if not args or 'assemblies' in args or row[0] in args:
            generate(idx,row)
    if all((HERE/'modules'/d[0]/'item.yml').is_file() for d in DESIGNS):
        index('modules','Modular robot arms','Serial T8 mechanisms with two to four rotary axes and native motion studies.',
              (d[0] for d in DESIGNS))
