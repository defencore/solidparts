"""Regenerate shop fasteners with shop_fasteners.py [item slug ...]."""
import re
import sys

from component import build
from configure_pairs import read
from enclosure_parts import box, drill, round_bar
from hardware import CATALOG, hexagon, mm, profile
from motion import CHROME, STEEL, Part, run
from special_bearings import polymer
from threaded_parts import BRASS, designation, pitch

GROUPS = {
    'rivets': ('Rivets & eyelets', 'Compare shanks, preformed heads, tubular ends and blind fasteners.', 'rivet'),
    'specialty-washers': ('Specialty washers', 'Seat fasteners on inclined surfaces, spread loads or resist rotation.', 'washer'),
    'specialty-nuts': ('Specialty nuts', 'Captive, weldable, cross-drilled and closed-end nuts for mechanical joints.', 'nut'),
    'board-hardware': ('PCB supports & standoffs', 'Space circuit boards or mount them to a panel, chassis or second board.', 'standoff'),
}
ITEMS = {}


def add(group, slug, name, make, keys, sizes, choice, change, description, application,
        principle, words, *, material='Steel', extra=None, bodies=1):
    rows = [dict(zip(keys.split(), values, strict=True)) for values in sizes]
    def label(key):
        return re.sub('([A-Z])', r' \1', key).strip().capitalize()
    specs = {'Material': material, **(extra or {})}
    options = {label(key): key for key in choice.split()}
    if 'Nominal' in rows[0]:
        options = {'Thread': designation, **options}
        specs.update({'Thread pitch': pitch, 'Thread geometry': 'Cosmetic'})
        principle += ' The metric thread is cosmetic. Select the thread size in Config Table.'
    seat = {label(key): key for key in rows[0] if key != 'Nominal' and key not in choice.split()}
    ITEMS[slug] = (group, make, rows, change,
                   dict(name=name, description=description, application=application, principle=principle,
                        keywords=words.split(', '), options=options, specs=specs, seat=seat, bodies=bodies,
                        family=GROUPS[group][2]))


def generate(slug):
    group, make, rows, change, data = ITEMS[slug]
    build('fastening/'+group, slug, make=make, rows=rows, **data)
    for path in (CATALOG/group/slug).rglob('*.sc'):
        params = {p['name']: p['expr'] for p in read(path)['params']}
        p = Part()
        p.add('inspect.measure')
        p.add('inspect.interference')
        p.add('parameters.change', changes={change: mm(float(params[change].split()[0])*1.05)})
        p.add('inspect.measure')
        p.add('inspect.interference')
        before, _, edit, after, _ = run(p.steps, '--in', path)
        assert not edit['errors'] and after['body_count'] == data['bodies'], path
        assert all(b['closed'] and b['volume_mm3'] > 0 for b in after['bodies']), path
        def volume(report):
            return sum(b['volume_mm3'] for b in report['bodies'])
        assert abs(volume(before)-volume(after)) > .0001, path


def indexes():
    for group, (title, description, _) in GROUPS.items():
        folder = CATALOG/group
        items = ''.join(f'  - {s}/item.yml\n' for s, data in ITEMS.items() if data[0] == group)
        (folder/'index.yml').write_text(f'name: {title}\ndescription: {description}\nitems:\n{items}')


def turned(p, body, points):
    p.steps.extend(profile(body+' section', points))
    p.add('solid.revolve', name='Turn '+body, axis='Z', body_name=body)


def repeat(p, name, count):
    p.add('solid.pattern.circular', name=name+' array', features=[name], axis='Z', count=count)


def rivet(d):
    p = Part(**d)
    if 'HeadHeight' not in d:
        # A flush head uses the full rivet length, measured from the top face.
        turned(p, 'Rivet', [[0,0], ['HeadDiameter/2',0], ['Diameter/2','(HeadDiameter-Diameter)/2'],
                            ['Diameter/2','Length'], [0,'Length']])
    else:
        p.cylinder('Head blank', 'HeadDiameter', 'HeadHeight', body_name='Rivet')
        if 'Crown' in d:
            p.add('parameters.add', name='Radius', expression='HeadDiameter^2/(8*Crown) + Crown/2')
            p.add('solid.sphere', name='Rounded crown', center=[0,0,'HeadHeight-Radius'],
                  radius='Radius', operation='intersect')
        else:
            p.chamfer('Break head rim', [(d['HeadDiameter'], d['HeadHeight'])], 'HeadHeight/6')
        p.cylinder('Shank', 'Diameter', 'Length', '-Length', 'join')
    if 'Recess' in d:
        drill(p, 'Rivet', [0,0,'-Length-1 mm'], 'Bore', 'Recess+1 mm', 'Hollow tail')
    if 'Slot' in d:
        box(p, 'Rivet', ['-Slot/2','-Diameter','-Length-1 mm'], 'Slot', 'Diameter*2',
            'Fork+1 mm', 'Split legs', 'cut')
    if 'Bore' in d and 'Recess' not in d:
        drill(p, 'Rivet', [0,0,'-Length-1 mm'], 'Bore', 'Length+HeadHeight+2 mm', 'Open barrel')
    if 'Stem' in d:
        drill(p, 'Rivet', [0,0,'-Length-1 mm'], 'Stem+0.05 mm', 'Length+HeadHeight+2 mm', 'Stem fit')
        turned(p, 'Mandrel', [[0,'-Projection-HeadHeight'], ['Stem/2','-Projection-HeadHeight'],
                              ['Stem/2','Length'], ['Diameter*0.47','Length'],
                              ['Diameter*0.47','Length+Stem*0.5'], ['Stem/2','Length+Stem'], [0,'Length+Stem']])
        p.finish('Mandrel', '#657080')
    if 'Bore' in d:
        p.finish('Rivet', BRASS, material='Brass')
    else:
        p.finish('Rivet', CHROME, material='Aluminum')
    return p


def rivet_type(slug, name, fields, sizes, description, use, guide, words):
    add('rivets', slug, name, rivet, 'Diameter Length HeadDiameter'+fields, sizes,
        'Diameter Length', 'Length', description, use, guide, 'rivet, заклепка, '+words,
        material='Brass' if 'Bore' in fields else 'Aluminum / steel' if 'Stem' in fields else 'Aluminum',
        bodies=2 if 'Stem' in fields else 1)


rivet_type('round-head-rivet', 'Round head solid rivet', ' HeadHeight Crown',
           [(4,12,7,2.4,2.2), (3,8,5.2,1.8,1.6), (5,16,8.8,3,2.8), (6,20,10.5,3.6,3.3)],
           'Solid shank and spherical head with a short cylindrical land.',
           'Join sheet brackets where there is room above the head.',
           'Length runs from the underside of the head to the unformed tail. Keep Crown below HeadHeight.',
           'dome head, напівкругла головка')
rivet_type('flat-head-rivet', 'Flat head solid rivet', ' HeadHeight',
           [(4,12,8,1.6), (3,8,6,1.2), (5,16,10,2), (6,20,12,2.4)],
           'Low flat head with a chamfered perimeter and solid cylindrical tail.',
           'Use a broad bearing face in a thin cover or linkage.',
           'Set HeadHeight for clearance and Length for the shank before forming.',
           'solid, плоска головка')
rivet_type('countersunk-rivet', 'Countersunk solid rivet', '',
           [(4,12,8), (3,8,6), (5,16,10), (6,20,12)],
           'Flush rivet with a 90° conical seat and solid shank.',
           'Keep a guide plate or sliding face free of projecting heads.',
           'Length includes the head. The cone depth equals half the difference between the diameters.',
           'flush, потайна головка')
rivet_type('semi-tubular-rivet', 'Semi-tubular rivet', ' HeadHeight Bore Recess',
           [(4,10,8,1.5,2.5,3), (3,8,6,1.1,1.8,2), (5,12,10,1.8,3.2,4)],
           'Brass shoulder with a blind axial recess in the forming end.',
           'Retain a hinge leaf or a stack of washers with a rollable tail.',
           'Recess sets the hollow length from the tip. Keep it shorter than Length.',
           'hollow tail, напівпустотіла заклепка')
rivet_type('tubular-eyelet', 'Tubular brass eyelet', ' HeadHeight Bore',
           [(4,5,7,.6,3.4), (2,3,4,.4,1.6), (3,4,6,.5,2.5), (5,6,9,.7,4.2)],
           'Thin open barrel with an integral annular flange.',
           'Reinforce a pass-through opening in a thin panel.',
           'Bore remains open through the head. Length measures the barrel before flaring.',
           'grommet, люверс, пуансонна заклепка')
rivet_type('split-rivet', 'Split leg rivet', ' HeadHeight Slot Fork',
           [(4,12,9,1.5,.6,9), (3,9,7,1.2,.5,6), (5,16,11,2,.8,12)],
           'Wide head with two parallel legs split from a common shank.',
           'Attach a soft strip or protective liner to a backing plate.',
           'Fork sets the free length of the straight legs before spreading. Slot sets their separation.',
           'bifurcated, розрізна заклепка')
rivet_type('blind-rivet', 'Open end blind rivet', ' HeadHeight Stem Projection',
           [(4,10,8,1.3,2.4,27), (3.2,8,6.4,1,1.8,25), (4.8,12,9.5,1.5,2.8,30)],
           'Aluminum sleeve with a separate steel pull mandrel and enlarged tail.',
           'Lay out a single-sided sheet joint and check tool access above the head.',
           'Projection measures the exposed mandrel. Both bodies show the unpulled state.',
           'pop rivet, витяжна заклепка')


def section(p, name, offset, points, distance, join=False):
    p.add('sketch.create', name=name+' section', plane='YZ', offset=offset)
    p.add('sketch.line', closed=True, infer=False, points=points)
    p.add('sketch.finish')
    p.add('solid.extrude', name=name, distance=distance,
          **({'operation': 'join'} if join else {'body_name': name}))


def washer(d):
    p = Part(**d)
    if 'Width' in d:
        top = 'Thickness+Rise' if 'Rise' in d else 'Thickness'
        section(p, 'Washer', '-Width/2', [['-Width/2',0], ['Width/2',0],
                ['Width/2',top], ['-Width/2','Thickness']], 'Width')
    elif 'Mouth' in d:
        turned(p, 'Washer', [['Bore/2',0], ['Outer/2',0], ['Outer/2','-Thickness'],
                ['Mouth/2','-Thickness'], ['Bore/2','(Mouth-Bore)/2/sqrt(3)-Thickness']])
    else:
        p.cylinder('Disc', 'Outer', 'Thickness', body_name='Washer')
        if 'Radius' in d:
            p.add('solid.sphere', name='Spherical contact', operation='intersect', radius='Radius',
                  center=[0,0,'Thickness-sqrt(Radius^2-Bore^2/4)'])
        if 'TabLength' in d:
            box(p, 'Washer', ['-TabWidth/2','Outer/2-Thickness',0],
                'TabWidth', 'TabLength+Thickness', 'Thickness', 'Bending tab')
    if 'Mouth' not in d:
        drill(p, 'Washer', [0,0,-1], 'Bore', 'Thickness+2 mm'+('+Rise' if 'Rise' in d else ''), 'Clearance')
    p.finish('Washer', STEEL)
    return p


def toothed(d, external):
    # Offset the contact edges above and below the annular web. The full
    # thickness at the root overlaps the web and joins the inclined tooth.
    p = Part(**d)
    p.cylinder('Annular web', 'Outer-2*Depth' if external else 'Outer', 'Thickness', body_name='Washer')
    p.bore('Thickness', 'Bore' if external else 'Bore+2*Depth')
    section(p, 'Tooth', 'Outer/2-Depth*1.2' if external else 'Bore/2',
            [['-ToothWidth/2','-Lift'], ['ToothWidth/2','Lift'],
             ['ToothWidth/2','Thickness+Lift'], ['-ToothWidth/2','Thickness-Lift']], 'Depth*1.2', True)
    repeat(p, 'Tooth', 12 if external else 8)
    if external:
        p.cylinder('Trim tooth tips', 'Outer', 'Thickness+2*Lift+2 mm', '-Lift-1 mm', 'intersect')
    p.finish('Washer', '#7d8999')
    return p


def washer_type(slug, name, fields, sizes, desc, use, guide, words, make=washer):
    add('specialty-washers', slug, name, make, 'Bore '+fields, sizes, 'Bore Thickness', 'Thickness',
        desc, use, guide, 'washer, шайба, '+words)


washer_type('square-plate-washer', 'Square plate washer', 'Width Thickness',
            [(9,30,3), (6.6,22,2), (11,40,4), (13.5,50,5)],
            'Square bearing plate with a concentric screw clearance hole.',
            'Bridge a wide adjustment slot or distribute force on a panel.',
            'Width sets both edges of the square. Keep Bore smaller than Width.',
            'load spreading, квадратна шайба')
washer_type('wedge-washer', 'Wedge washer', 'Width Thickness Rise',
            [(9,22,2,1.76), (6.6,18,1.6,1.44), (11,26,2.5,2.08), (13.5,30,3,2.4)],
            'Tapered square washer with a straight through hole and an inclined face.',
            'Level a bolt head on a sloping channel flange.',
            'Thickness is the thin edge. Rise adds height across Width. Rotate the thick edge toward the low side.',
            'bevel washer, taper, клинова шайба')
washer_type('tab-washer', 'Single tab washer', 'Outer Thickness TabWidth TabLength',
            [(8.4,20,1,7,12), (6.4,16,.8,6,10), (10.5,24,1.2,8,15)],
            'Flat locking disc with an extended rectangular tongue.',
            'Locate the tongue against a stationary edge on the mounting surface.',
            'TabLength is measured from the rim. The tongue is shown before bending.',
            'lock tab, стопорна шайба з лапкою')
washer_type('spherical-washer', 'Spherical washer', 'Outer Thickness Radius',
            [(8.4,17,3.2,12), (6.4,12,2.3,9), (10.5,21,4,15), (13,24,4.6,17)],
            'Convex steel washer with a flat bearing face and spherical underside.',
            'Pair with a conical seat of the same outer diameter for angular adjustment.',
            'Turn the convex face toward the cone. Radius sets the contact sphere and Thickness is measured at the bore.',
            'convex, self aligning, сферична шайба')
washer_type('conical-seat-washer', 'Conical seat washer', 'Outer Thickness Mouth',
            [(9.6,17,3.5,14.5), (7.1,12,2.8,11), (12,21,4.2,18.5), (14.2,24,5,20)],
            'Annular seat with a 120° internal cone and a flat back.',
            'Support a spherical washer of the same outer diameter.',
            'The cone spans Bore to Mouth. Keep its depth below Thickness to retain a cylindrical clearance hole.',
            'concave, self aligning, конічна опорна шайба')
for external in (True, False):
    side = 'external' if external else 'internal'
    washer_type(side+'-tooth-washer', side.title()+' tooth lock washer',
                'Outer Thickness Depth ToothWidth Lift',
                [(6.4,11,.7,1.25,1.7,.24), (4.3,8,.5,.95,1.1,.18), (5.3,10,.6,1.2,1.45,.21),
                 (8.4,15,.8,1.85,2.1,.3)],
                ('Twelve outward teeth on a continuous inner ring.' if external else
                 'Eight inward teeth leave a smooth continuous outer rim.'),
                ('Fit beneath a wide head or flange.' if external else
                 'Position the teeth near the shank when outside clearance is limited.'),
                'Lift sets the free contact height on either side of the sheet. The inclined teeth are shown unloaded.',
                'star washer, зубчаста шайба, '+('зовнішні зубці' if external else 'внутрішні зубці'),
                lambda d, outward=external: toothed(d, outward))


def hex_bar(p, name, depth):
    p.steps.extend(hexagon('Wrench flats', 'Width'))
    p.add('solid.extrude', name='Hex bar', body_name=name, distance=depth)


def thread(p, d, z, name='Metric thread', height=None, **extra):
    if height:
        drill(p, 'Nut', [0,0,-1], 'Nominal', height, 'Thread bore')
    p.add('solid.thread', name=name, face=[d['Nominal']/2,0,z], modeled=False, **extra)


def nut(d):
    p = Part(**d)
    if 'Dome' in d:
        hex_bar(p, 'Nut', 'HexHeight')
        p.cylinder('Collar', 'Dome', 'Height-Dome/2-HexHeight', 'HexHeight', 'join')
        p.add('solid.sphere', name='Closed cap', center=[0,0,'Height-Dome/2'], radius='Dome/2',
              operation='join')
    elif 'Castle' in d:
        hex_bar(p, 'Nut', 'Height-Castle')
        p.cylinder('Turret', 'Width*0.92', 'Castle', 'Height-Castle', 'join')
    elif 'Prong' in d:
        p.cylinder('Flange', 'Outer', 'Flange', body_name='Nut')
        p.cylinder('Barrel', 'Barrel', 'Height-Flange', 'Flange', 'join')
        section(p, 'Prong', 'Outer/2-Flange*1.8',
                [['-Prong/4','Flange'], ['Prong/4','Flange'], [0,'Flange+Prong']], 'Flange', True)
        repeat(p, 'Prong', 4)
    elif 'Pitch' in d:
        box(p, 'Nut', ['-Pitch/2','-Width/2',0], 'Pitch', 'Width', 'Flange')
        for x, side in [('-Pitch/2','Left'), ('Pitch/2','Right')]:
            round_bar(p, 'Nut', [x,0,0], 'Width', 'Flange', side+' ear')
            drill(p, 'Nut', [x,0,-1], 'Hole', 'Flange+2 mm', side+' fixing')
        p.cylinder('Boss', 'Width*0.9', 'Height-Flange', 'Flange', 'join')
    else:
        box(p, 'Nut', ['-Width/2','-Width/2',0], 'Width', 'Width', 'Height')
        if 'Pilot' in d:
            p.cylinder('Locating spigot', 'Pilot', 'Projection*1.5', 'Height','join')
            p.add('solid.cone', name='Weld pad', base=['Width*0.36','Width*0.36','Height'],
                  diameter='Width*0.24', top_diameter='Width*0.11', height='Projection', operation='join')
            repeat(p, 'Weld pad', 4)
        else:
            p.add('solid.cone', name='Turned chamfer', diameter='Width+Height*3',
                  top_diameter='Width*0.98', height='Height', operation='intersect')
    height = 'TapDepth+1 mm' if 'Dome' in d else 'Height+2 mm'+('+Projection*1.5' if 'Pilot' in d else '')
    thread(p, d, d['Height']*.25, height=height)
    if 'Castle' in d:
        box(p, 'Nut', [0,'-Slot/2','Height-Castle'], 'Width', 'Slot', 'Castle+1 mm', 'Pin slot', 'cut')
        repeat(p, 'Pin slot', 6)
    p.finish('Nut', STEEL)
    return p


def barrel_nut(d):
    p = Part(**d)
    p.cylinder('Cross dowel', 'Outer', 'Height', body_name='Nut')
    drill(p, 'Nut', ['-Outer',0,'AxisHeight'], 'Nominal', 'Outer*2', 'Cross bore', 'X')
    p.add('solid.thread', name='Cross thread', face=[0,d['Nominal']/2,d['AxisHeight']], modeled=False)
    box(p, 'Nut', ['-Outer','-Slot/2','Height-SlotDepth'], 'Outer*2','Slot','SlotDepth+1 mm',
        'Alignment slot', 'cut')
    p.finish('Nut', CHROME)
    return p


def nut_type(slug, name, fields, sizes, desc, use, guide, words, make=nut):
    add('specialty-nuts', slug, name, make, 'Nominal '+fields, sizes, 'Height', 'Height',
        desc, use, guide, 'nut, гайка, '+words)


nut_type('square-nut', 'Square nut', 'Width Height',
         [(6,10,5), (3,5.5,2.4), (4,7,3.2), (5,8,4), (8,13,6.5)],
         'Four wrench flats with a turned bevel on one end.',
         'Capture a thread in a square pocket in a printed bracket or rail.',
         'Width is the distance between opposite flats. Allow clearance for the pocket walls.',
         'captive nut, квадратна гайка')
nut_type('square-weld-nut', 'Square weld nut', 'Width Height Pilot Projection',
         [(6,10,5,7.5,.75), (5,9,4.2,6.5,.65), (8,14,6.5,10.5,1)],
         'Square body with a central locating pilot and four raised welding pads.',
         'Locate a threaded attachment on a sheet frame.',
         'Pilot is the register diameter. Projection measures each pad before welding. Height excludes the pilot and pads.',
         'projection weld, приварна гайка')
nut_type('cap-nut', 'Domed cap nut', 'Width Height HexHeight Dome TapDepth',
         [(6,10,12,5,9.5,10), (4,7,8,3.2,6.5,6.5), (5,8,10,4,7.5,8), (8,13,15,6.5,12.5,12)],
         'Closed hex nut with a hemispherical crown and a blind thread.',
         'Cover the exposed end of a threaded stud on an enclosure.',
         'Check stud projection against TapDepth. Height includes the crown.',
         'acorn nut, ковпачкова гайка')
nut_type('barrel-nut', 'Cross dowel barrel nut', 'Outer Height AxisHeight Slot SlotDepth',
         [(6,10,14,7,1.5,1.5), (4,8,10,5,1.2,1), (5,10,12,6,1.4,1.2), (8,12,18,9,1.8,2)],
         'Cylindrical nut with a transverse thread and an end slot parallel to the screw.',
         'Join two panels at right angles or add a removable cross bolt to a frame.',
         'AxisHeight runs from the plain end to the transverse screw axis. The slot marks its direction.',
         'barrel connector, поперечна гайка, гайка бочонок', barrel_nut)
nut_type('pronged-tee-nut', 'Four prong tee nut', 'Outer Height Flange Barrel Prong',
         [(6,19,10,1.2,8,6), (4,15,8,1,5.5,4), (5,17,9,1,6.5,5), (8,22,12,1.5,10,7)],
         'Thin flange with four pointed tangs surrounding a threaded sleeve.',
         'Fit a captive thread to a plywood base or machine cover.',
         'Barrel is the sleeve diameter. Prong sets the height of the four tangs above the flange.',
         'T nut, забивна гайка, врізна гайка')
nut_type('anchor-nut-plate', 'Two lug anchor nut', 'Width Height Flange Pitch Hole',
         [(5,10,6,1.5,18,3.2), (3,7,4,1,14,2.5), (4,8,5,1.2,16,2.5), (6,12,7,1.8,22,3.2)],
         'Threaded boss with two rounded mounting ears.',
         'Hold an accessible screw thread behind a removable panel.',
         'Pitch measures the distance between the two fixing holes. Height includes the backing strip.',
         'nut plate, анкерна гайка, гайка-пластина')
nut_type('castellated-nut', 'Castellated nut', 'Width Height Castle Slot',
         [(8,13,9.5,3.5,2.5), (6,10,7.5,2.5,2), (10,17,12,4,3.2), (12,19,15,5,4)],
         'Hexagonal base and round turret with six radial pin slots.',
         'Align a pair of opposite slots with the cross hole of a spindle.',
         'Castle sets the height of the slotted crown. Slot sets pin clearance.',
         'castle nut, slotted nut, корончаста гайка')


def pillar(d):
    p = Part(**d)
    if 'Width' in d:
        hex_bar(p, 'Pillar', 'Length')
        if 'Stud' in d:
            p.cylinder('Lower stud', 'Nominal', 'Stud', '-Stud', 'join')
            p.cylinder('Upper stud', 'Nominal', 'Stud', 'Length', 'join')
            thread(p, d, -d['Stud']/2, 'Bottom thread', length='Stud')
            thread(p, d, d['Length']+d['Stud']/2, 'Top thread', length='Stud')
        else:
            p.bore('Length', 'Bore')
    else:
        p.cylinder('Pillar', 'Outer', 'Length', body_name='Pillar')
        if 'Neck' in d:
            p.cylinder('Tubular tenon', 'Neck', 'Tenon', 'Length', 'join')
            drill(p, 'Pillar', [0,0,'Length-Relief'], 'Mouth', 'Tenon+Relief+1 mm', 'Flaring relief')
        if 'Knurl' in d:
            p.cylinder('Broach band', 'Knurl', 'Band', 'Length', 'join')
            drill(p, 'Pillar', ['Knurl/2',0,'Length-0.1 mm'], 'Groove', 'Band+1 mm', 'Serration')
            repeat(p, 'Serration', 16)
        if 'Relief' not in d and 'Band' not in d:
            p.chamfer('Turn both rims', [(d['Outer'],z) for z in (0,d['Length'])], 'Outer/15')
        p.bore('Length'+('+Band' if 'Band' in d else ''), 'Nominal')
        thread(p, d, d['Length']/2)
    p.finish('Pillar', BRASS, material='Brass')
    return p


def snap(d):
    p = Part(**d, Shoulder='Length+Board', EndZ='Shoulder+Tip')
    turned(p, 'Support', [[0,0], ['Foot/2',0], ['Foot/2','-Length'], ['Post/2','-Length'],
                          ['Post/2','-Shoulder'], ['Barb/2','-Shoulder'],
                          ['Post/4','-EndZ'], [0,'-EndZ']])
    box(p, 'Support', ['-Split/2','-Barb','Length-0.5 mm'], 'Split', '2*Barb',
        'Board+Tip+1 mm', 'Spring gap', 'cut')
    drill(p, 'Support', [0,0,-1], 'Pilot', 'Length-0.5 mm', 'Underside screw pilot')
    polymer(p, ['Support'], 'Molded nylon', '#e7dfc9', 1.15)
    return p


def edge(d):
    p = Part(**d, Wall='Width*0.16', Track='Width*0.35', Height='Length+Groove+Wall')
    box(p, 'Guide', ['-Width/2','-Depth/2',0], 'Width','Depth','Wall')
    box(p, 'Guide', ['-Width/2','-Depth/2','Wall'], 'Track','Depth','Height-Wall', 'Raised rail')
    box(p, 'Guide', ['-Width/2+Wall','-Depth/2-1 mm','Length'], 'Track','Depth+2 mm','Groove',
        'Board slot', 'cut')
    drill(p, 'Guide', ['Width*0.23',0,-1], 'Bore', 'Wall+2 mm', 'Panel fixing')
    polymer(p, ['Guide'], 'Molded nylon', '#475061', 1.15)
    return p


def board_type(slug, name, fields, sizes, desc, use, guide, words, make=pillar):
    choice = 'Length' if 'Nominal' in fields else fields.split()[0]+' Length'
    add('board-hardware', slug, name, make, fields, sizes, choice, 'Length', desc, use, guide,
        'PCB, standoff, друкована плата, стійка, '+words, material='Brass' if make is pillar else 'Nylon')


board_type('swage-standoff', 'Swage standoff', 'Nominal Length Outer Neck Tenon Mouth Relief',
           [(3,10,6,4.8,2.5,3.8,.5), (3,6,6,4.8,2.5,3.8,.5), (4,12,8,6.4,3,5,.7)],
           'Tapped brass post with a thin tubular extension at the panel end.',
           'Locate the extension in the panel opening before flaring the end.',
           'Length excludes the unformed tenon. Keep Mouth between Nominal and Neck.',
           'flared spacer, стійка під розвальцювання')
board_type('broaching-standoff', 'Serrated broaching standoff', 'Nominal Length Outer Knurl Band Groove',
           [(3,8,5,6.4,1.5,.85), (3,12,5,6.4,1.5,.85), (4,10,6.4,8.7,2,1.1)],
           'Threaded post with sixteen axial grooves around a wider press band.',
           'Lay out the serrated end of a captive post in a board or insulating sheet.',
           'Length excludes Band. Knurl is the crest diameter. Verify the press fit on a sample.',
           'broach, serrated, запресовувана стійка')
board_type('male-male-standoff', 'Male to male hex standoff', 'Nominal Length Width Stud',
           [(3,12,5.5,6), (3,6,5.5,5), (3,20,5.5,6), (4,15,7,8), (5,20,8,10)],
           'Brass hexagonal pillar with a male thread on each end.',
           'Join two tapped supports with room to grip the center flats.',
           'Length is the shoulder spacing. Stud controls the projection at both ends.',
           'double male, двостороння стійка, тато-тато')
board_type('hex-spacer', 'Unthreaded hex spacer', 'Bore Length Width',
           [(3.2,10,5.5), (3.2,6,5.5), (3.2,15,5.5), (4.3,12,7), (5.3,20,8)],
           'Hexagonal brass spacer with a straight screw clearance bore.',
           'Place a through bolt between boards and use the hex flats for a keyed recess.',
           'Width is measured across the flats. Length sets the clear gap between boards.',
           'through spacer, шестигранна втулка')
board_type('round-standoff', 'Round threaded standoff', 'Nominal Length Outer',
           [(3,10,6), (3,6,6), (3,15,6), (4,12,8), (5,20,10)],
           'Round brass pillar with a continuous female thread and two beveled edges.',
           'Mount stacked boards in a circular recess with screws from either end.',
           'Length sets the shoulder spacing. Allow room for the combined screw engagement.',
           'female female, кругла різьбова стійка')
board_type('snap-pcb-support', 'Snap-in PCB support', 'Board Length Foot Post Barb Tip Split Pilot',
           [(1.6,10,6,3.1,4,3,1.1,2.5), (1.6,6,6,3.1,4,3,1.1,2.5),
            (1.6,15,6,3.1,4,3,1.1,2.5), (2,12,8,3.9,5,4,1.4,3.3)],
           'Nylon post with a split tapered catch and a blind screw pilot underneath.',
           'Support a board with a screw from the chassis side and a push fit at the top.',
           'Board sets the gap below the catch. Use a mounting hole between Post and Barb. The clip is shown relaxed.',
           'snap lock, nylon, защіпка, фіксатор плати', snap)
board_type('pcb-edge-support', 'PCB edge guide foot', 'Groove Length Width Depth Bore',
           [(1.8,8,16,12,3.4), (1.2,6,14,10,3.4), (1.8,12,16,12,3.4), (2.3,10,20,16,4.5)],
           'Screw-mounted nylon foot with a raised slot for the edge of a board.',
           'Place opposing feet along the sides of a board without drilling the board.',
           'Length sets the height to the lower lip. Choose Groove slightly larger than the board thickness.',
           'card guide, опора плати, напрямна плати', edge)


if __name__ == '__main__':
    for item in sys.argv[1:] or ITEMS:
        generate(item)
    if not sys.argv[1:]:
        indexes()
