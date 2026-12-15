"""Frame hardware and ventilation parts. Run with optional subgroup or item names."""
from math import hypot, isclose
import sys

from component import build
from configure_pairs import read
from drive_parts import obround
from enclosure_parts import box, drill, lengths, round_bar
from hardware import mm
from motion import ROOT, Part, run
from special_bearings import polymer


ALUMINUM = '#aebac7'
ROOT_DIR = ROOT.parent / 'enclosures'


def verify(path, edit):
    """Rebuild a downloaded size after a Named edit and check the resulting solid."""
    dims = {p['name']: p['expr'] for p in read(path)['params']}
    test = Part()
    test.add('inspect.measure')
    test.add('inspect.interference')
    test.add('parameters.change', name=edit, expression=mm(float(dims[edit].split()[0]) + .25))
    test.add('inspect.measure')
    test.add('inspect.interference')
    original, _, change, changed, _ = run(test.steps, '--in', path)
    assert not change['errors'], (path, change)
    volumes = []
    for report in (original, changed):
        body, = report['bodies']
        assert body['closed'] and body['kernel']['shells'] == 1 and body['volume_mm3'] > 0, path
        assert not report.get('unmeasured_bodies'), path
        volumes.append(body['volume_mm3'])
    assert not isclose(*volumes, abs_tol=.001), (path, edit)


class Group:
    def __init__(self, slug, title, about):
        self.slug = slug
        self.header = f'name: {title}\ndescription: {about}\nitems:\n'
        self.items = []

    def add(self, slug, name, make, rows, options, seat, description, application,
            principle, keywords, *, edit='Thickness', material='Aluminum', **extra):
        self.items.append(slug)
        if sys.argv[1: ] and not {self.slug, slug}.intersection(sys.argv[1: ]):
            return
        build('enclosures/' + self.slug, slug, name, make, rows, options=options, seat=seat,
              specs={'Material': material}, description=description, application=application,
              principle=principle, keywords=keywords, source='Custom', **extra)
        for path in (ROOT_DIR / self.slug / slug).rglob('*.sc'):
            verify(path, edit)

    def save(self):
        if not sys.argv[1: ] or set(sys.argv[1: ]).intersection([self.slug] + self.items):
            index = ROOT_DIR / self.slug / 'index.yml'
            index.write_text(self.header + ''.join(f'  - {slug}/item.yml\n' for slug in self.items))


def plate(p, body, x, y, thickness='Thickness'):
    box(p, body, [f'-({x})/2', f'-({y})/2', 0], x, y, thickness)


def round_corners(p, d, x, y, radius):
    p.add('solid.fillet', name='Rounded corners', radius=radius,
          edges=[[a*x/2, b*y/2, d['Thickness']/2] for a in (-1, 1) for b in (-1, 1)])


def fixings(p, body, x='Pitch', y='Pitch'):
    for n, (a, b) in enumerate([('-', '-'), ('-', ''), ('', ''), ('', '-')], 1):
        drill(p, body, [a+x+'/2', b+y+'/2', -1], 'Hole', 'Thickness+2 mm', f'Fixing {n}')


def aluminum(p, body):
    p.finish(body, ALUMINUM, material='Aluminum')
    return p


def joining_plates():
    group = Group('joining-plates', 'Joining plates',
                  'Flat splice plates, corner ties and gantry connectors on a profile grid.')
    row = [(i, 0) for i in range(4)]
    square = [(-.5, -.5), (3.5, -.5), (3.5,.5), (-.5,.5)]
    # Hole positions are on the slot grid. Trim each corner by a fixed fraction
    # of the pitch so the chamfers follow both diagonal and orthogonal sides.
    def generate(slug, name, outline, holes, about, use, tags, *, slotted=False, port=False):
        def make(d):
            body = 'Joining plate'
            p = Part(**d)
            points = []
            for i, (x, y) in enumerate(outline):
                for a, b in [outline[i-1], outline[(i+1) % len(outline)]]:
                    f = .09 / hypot(a-x, b-y)
                    points.append([f'Pitch * {x+(a-x)*f:.8g}', f'Pitch * {y+(b-y)*f:.8g}'])
            p.add('sketch.create', name='Trimmed outline', plane='XY')
            p.add('sketch.line', points=points, closed=True, infer=False)
            p.add('sketch.finish')
            p.add('solid.extrude', name='Plate stock', distance='Thickness', body_name=body)
            for i, (x, y) in enumerate(holes, 1):
                if slotted:
                    obround(p, f'Slot {i}', f'{x}*Pitch-Travel/2', f'{x}*Pitch+Travel/2',
                            'Hole', -1, 'Thickness+2 mm', operation='cut')
                else:
                    drill(p, body, [f'{x}*Pitch', f'{y}*Pitch', -1], 'Hole', 'Thickness+2 mm', f'Fixing {i}')
            if port:
                p.bore('Thickness', 'Access')
            return aluminum(p, body)

        rows = [dict(Pitch=s, Thickness=t, Hole=h) for s, t, h in [(20, 3, 5.5), (30, 4, 6.6), (40, 5, 9)]]
        seats = {'Fastener clearance': 'Hole', 'Mounting points': str(len(holes))}
        if slotted:
            seats['Adjustment travel'] = 'Travel'
            for d in rows:
                d['Travel'] = d['Pitch']*.4
        if port:
            seats['Center opening'] = 'Access'
            for d in rows:
                d['Access'] = d['Pitch']
        group.add(slug, name, make, rows, {'Profile pitch': 'Pitch', 'Thickness': 'Thickness'}, seats,
                  about, use, 'Match Pitch to the extrusion grid and Hole to the fasteners. '
                  + ('Travel is the distance between the two arc centers of each slot.' if slotted else
                     'Access changes the center cutout independently of the mounting grid.' if port else
                     'The hole centers and trimmed outline follow the same grid.'),
                  ['V-slot', 'T-slot', '2020', '3030', '4040', 'joining plate', 'з’єднувальна пластина',
                   'профіль', *tags])

    generate('straight-splice-plate', 'Straight splice plate', square, row,
             'Four inline holes straddle the joint between two rails.',
             'Bridge a butt joint with two fasteners on each side.', ['mending strip', 'пряма накладка'])
    generate('double-splice-plate', 'Double-row splice plate',
             [(-.5, -.5), (3.5, -.5), (3.5, 1.5), (-.5, 1.5)], row + [(i, 1) for i in range(4)],
             'Two parallel rows of four holes span a wide extrusion.',
             'Tie the wide faces of two double-slot beams together.', ['2040', 'подвійна накладка'])
    generate('elbow-joining-plate', 'L joining plate',
             [(-.5, -.5), (2.5, -.5), (2.5,.5), (.5,.5), (.5, 2.5), (-.5, 2.5)], row[: 3]+[(0, 1), (0, 2)],
             'Two narrow arms share one hole at the outer corner.',
             'Join perpendicular rails while keeping the inside corner open.', ['L plate', 'Г-подібна пластина'])
    generate('tee-joining-plate', 'T joining plate',
             [(-1.5, -.5), (-.5, -.5), (-.5, -2.5), (.5, -2.5), (.5, -.5), (1.5, -.5), (1.5,.5), (-1.5,.5)],
             [(-1, 0), (0, 0), (1, 0), (0, -1), (0, -2)], 'Three crossbar holes and two stem holes form a T.',
             'Mount a vertical post below a continuous rail.', ['tee plate', 'Т-подібна пластина'])
    generate('cross-joining-plate', 'Cross joining plate',
             [(-1.5, -.5), (-.5, -.5), (-.5, -1.5), (.5, -1.5), (.5, -.5), (1.5, -.5),
              (1.5,.5), (.5,.5), (.5, 1.5), (-.5, 1.5), (-.5,.5), (-1.5,.5)],
             [(-1, 0), (0, 0), (1, 0), (0, -1), (0, 1)], 'Four arms meet at a shared center fixing.',
             'Align opposing crossmembers on either side of an upright.', ['cross plate', 'хрестова пластина'])
    generate('triangular-joining-plate', 'Triangular gusset plate', [(-.5, -.5), (2.85, -.5), (-.5, 2.85)],
             row[: 3]+[(0, 1), (0, 2)], 'A solid diagonal web ties two perpendicular rows of holes together.',
             'Brace the outside face of a square frame corner.', ['flat gusset', 'плоска косинка'])
    generate('slotted-splice-plate', 'Slotted splice plate', square, row,
             'Four rounded slots allow adjustment along the rail.',
             'Set a small axial gap between rail ends before tightening.', ['adjustable splice', 'овальні пази'],
             slotted=True)
    generate('gantry-end-plate', 'Gantry end plate',
             [(-1.5, -1.5), (1.5, -1.5), (1.5, 1.5), (-1.5, 1.5)],
             [(i, j) for i in [-1, 0, 1] for j in [-1, 0, 1] if i or j],
             'Eight fasteners surround a central access hole on a square grid.',
             'Connect the ends of parallel frame members and leave a passage for a lead screw.',
             ['2060', 'gantry', 'торцева пластина порталу'], port=True)
    group.save()


def slotted_angle(d):
    p = Part(**d)
    body = 'Adjustable angle'
    box(p, body, [0, '-Width/2', 0], 'Leg', 'Width', 'Thickness')
    box(p, body, [0, '-Width/2', 'Thickness'], 'Thickness', 'Width', 'Leg-Thickness', 'Upright')
    obround(p, 'Foot adjustment', 'Leg*.58-Travel/2', 'Leg*.58+Travel/2', 'Hole',
            -1, 'Thickness+2 mm', operation='cut')
    drill(p, body, [-1, 0, 'Leg*.58'], 'Hole', 'Thickness+2 mm', 'Panel mounting hole', 'X')
    return aluminum(p, body)


def offset_bracket(d):
    p = Part(**d)
    body = 'Offset bracket'
    box(p, body, ['-Flange', '-Width/2', 0], 'Flange', 'Width', 'Thickness')
    box(p, body, [0, '-Width/2', 0], 'Thickness', 'Width', 'Rise+Thickness', 'Web')
    box(p, body, ['Thickness', '-Width/2', 'Rise'], 'Flange', 'Width', 'Thickness', 'Upper flange')
    for name, x in [('Lower', '-Flange/2'), ('Upper', 'Thickness+Flange/2')]:
        drill(p, body, [x, 0, -1], 'Hole', 'Rise+Thickness+2 mm', name+' fixing')
    return aluminum(p, body)


def saddle(d):
    body = 'Saddle'
    p = Part(**d, Half='Opening/2+Thickness')
    plate(p, body, '2*(Half+Flange)', 'Width', 'Rise+Thickness')
    box(p, body, ['-Opening/2', '-Width/2-1 mm', -1], 'Opening', 'Width+2 mm', 'Rise+1 mm', 'Clearance', 'cut')
    for name, x, center in [('Left', '-Half-Flange-1 mm', '-Half-Flange/2'), ('Right', 'Half', 'Half+Flange/2')]:
        box(p, body, [x, '-Width/2-1 mm', 'Thickness'], 'Flange+1 mm', 'Width+2 mm', 'Rise+1 mm',
            name+' flange relief', 'cut')
        drill(p, body, [center, 0, -1], 'Hole', 'Thickness+2 mm', name+' fixing')
    return aluminum(p, body)


def cube(d):
    body = 'Corner cube'
    p = Part(**d, Half='Size/2')
    box(p, body, ['-Half']*3, 'Size', 'Size', 'Size')
    for i, axis in enumerate('XYZ'):
        pos = [0, 0, 0]
        pos[i] = '-Half-1 mm'
        drill(p, body, pos, 'Hole', 'Size+2 mm', axis+' bolt clearance', axis)
        seat = [0, 0, 0]
        seat[i] = '-Half+Seat'
        drill(p, body, seat, 'Counterbore', 'Size-Seat+1 mm', axis+' head recess', axis)
    return aluminum(p, body)


def post(d, square):
    body = 'Post base'
    p = Part(**d, Socket='Tube+Clearance', Outside='Socket+2*Wall')
    plate(p, body, 'Base', 'Base')
    round_corners(p, d, d['Base'], d['Base'], 'Base/14')
    if square:
        box(p, body, ['-Outside/2', '-Outside/2', 'Thickness'], 'Outside', 'Outside', 'Depth', 'Socket')
        box(p, body, ['-Socket/2', '-Socket/2', 'Thickness'], 'Socket', 'Socket', 'Depth+1 mm', 'Post seat', 'cut')
    else:
        p.cylinder('Socket', 'Outside', 'Depth', 'Thickness', 'join')
        p.cylinder('Post seat', 'Socket', 'Depth+1 mm', 'Thickness', 'cut')
    fixings(p, body)
    drill(p, body, ['-Outside/2-1 mm', 0, 'Thickness+Depth/2'], 'Pin',
          'Outside+2 mm', 'Through bolt', 'X')
    return aluminum(p, body)


def brackets():
    group = Group('frame-brackets', 'Frame brackets',
                  'Support rails and panels with slotted angles, stepped brackets, corner cubes and post bases.')
    sizes = [(20, 3, 5.5), (30, 4, 6.6), (40, 5, 9)]
    seat = {'Hole diameter': 'Hole', 'Stock thickness': 'Thickness'}
    group.add('slotted-angle-bracket', 'Slotted mounting angle', slotted_angle,
              [dict(Leg=1.5*s, Width=s, Thickness=t, Hole=h, Travel=s*.5) for s, t, h in sizes],
              {'Leg': 'Leg', 'Width': 'Width'}, {**seat, 'Adjustment travel': 'Travel'},
              'An upright hole and a rounded slot share the centerline of the angle.',
              'Adjust panel setback relative to a frame member.',
              'Travel measures the distance between slot end centers. Leg sets both outside lengths.',
              ['slotted L bracket', 'adjustable angle', 'кутник з пазом', 'регульований кронштейн'])
    group.add('offset-z-bracket', 'Z offset bracket', offset_bracket,
              [dict(Rise=s/2, Flange=s, Width=s, Thickness=t, Hole=h) for s, t, h in sizes],
              {'Offset': 'Rise', 'Flange': 'Flange'}, {**seat, 'Width': 'Width'},
              'Two outward mounting tabs sit at different heights.',
              'Attach a recessed cover or raise a panel above a crossbar.',
              'Rise measures the offset between corresponding faces. Flange excludes the vertical web.',
              ['Z bracket', 'standoff', 'Z-подібний кронштейн', 'зміщена опора'])
    group.add('hat-saddle-bracket', 'Square rail saddle', saddle,
              [dict(Opening=s+.5, Rise=s+.25, Flange=s, Width=s, Thickness=t, Hole=h) for s, t, h in sizes],
              {'Opening': 'Opening', 'Clear height': 'Rise'}, {**seat, 'Width': 'Width', 'Tab length': 'Flange'},
              'An open-bottom bridge with one mounting tab on each side.',
              'Retain a square rail against a flat machine panel.',
              'Opening and Rise define the clear envelope under the bridge. Check both against the rail.',
              ['hat bracket', 'square clamp', 'скоба для профілю', 'П-подібна скоба'])
    group.add('three-way-corner-cube', 'Three-way corner cube', cube,
              [dict(Size=s, Hole=h, Counterbore=b, Seat=t) for s, h, b, t in
               [(20, 5.5, 10, 2.5), (30, 9, 15, 3.5), (40, 9, 15, 5)]],
              {'Side': 'Size'}, {'Clearance': 'Hole', 'Head recess': 'Counterbore', 'Seat thickness': 'Seat'},
              'Three perpendicular stepped bores meet inside a cube.',
              'Connect three tapped extrusion ends at the corner of a frame.',
              'Seat leaves a shoulder against each profile. Use low heads shorter than half the side '
              'minus Seat and half the head diameter so adjacent heads clear one another.',
              ['cube connector', '2020', '3030', '4040', 'кутовий куб', 'тристоронній з’єднувач'], edit='Size')
    for shape in ['square', 'round']:
        square = shape == 'square'
        group.add(shape+'-post-base', shape.title()+' post base', lambda d: post(d, square),
                  [dict(Tube=s, Clearance=.4, Depth=s, Wall=t, Thickness=t+2, Base=s*2+20, Pitch=s*2,
                        Hole=h, Pin=h) for s, t, h in sizes],
                  {'Tube size': 'Tube', 'Socket depth': 'Depth'},
                  {**seat, 'Base width': 'Base', 'Bolt pitch': 'Pitch', 'Through bolt': 'Pin',
                   'Socket clearance': 'Clearance', 'Socket wall': 'Wall'},
                  'A four-hole base with a blind '+shape+' socket and a transverse bolt hole.',
                  'Locate and retain a tubular upright on a machine base.',
                  'Tube is the outside '+('width' if square else 'diameter')+
                  '. Clearance adds to the full socket size. Drill the post halfway down the socket.',
                  ['post socket', 'base flange', 'опора стійки', 'фланець '+('квадратної' if square else 'круглої')+' труби'])
    group.save()


def tube_cap(d, shape, external):
    rod = shape == 'round'
    rectangular = shape == 'rectangular'
    body = 'Sleeve cap' if external else 'Tube plug'
    p = Part(**d, Side='Height' if rectangular else 'Width')

    def section(name, z, length, delta, operation):
        if rod:
            round_bar(p, body, [0, 0, z], 'Width+'+delta, length, name, op=operation)
        else:
            box(p, body, [f'-(Width+{delta})/2', f'-(Side+{delta})/2', z],
                'Width+'+delta, 'Side+'+delta, length, name, operation)

    if external:
        section(None, 0, 'Thickness+Depth', '2*Skirt', 'new')
        section('Tube pocket', 'Thickness', 'Depth+1 mm', '0 mm', 'cut')
    else:
        section(None, 0, 'Thickness', '0 mm', 'new')
        lengths(p, Relief='2*(Wall+Rib)')
        section('Plug skirt', 'Thickness', 'Depth', '(-Relief)', 'join')
        for i in range(3):
            section(f'Retaining fin {i+1}', f'Thickness + {i+1}*Depth/4', 'Depth/12', '(-2*Wall)', 'join')
        section('Hollow core', 'Thickness', 'Depth+1 mm', '(-Relief-2*Skirt)', 'cut')
    polymer(p, [body], 'Polyethylene', '#414c5b',.94)
    return p


def profile_cap(d):
    body = 'Profile cap'
    p = Part(**d)
    plate(p, body, 'Width', 'Span' if 'Span' in d else 'Width')
    round_corners(p, d, d['Width'], d.get('Span', d['Width']), 'Thickness/2')
    for i, y in enumerate(['(Width-Span)/2', '(Span-Width)/2'] if 'Span' in d else [0], 1):
        round_bar(p, body, [0, y, 'Thickness'], 'Pin', 'Depth', f'Locating pin {i}')
        box(p, body, ['-Pin/10', f'({y})-Pin', 'Thickness+Depth/4'], 'Pin/5', '2*Pin',
            'Depth+1 mm', f'Pin flex slot {i}', 'cut')
    polymer(p, [body], 'Polyethylene', '#414c5b',.94)
    return p


def caps():
    group = Group('end-caps', 'Tube & profile end caps',
                  'Close open ends with ribbed plugs, protective sleeves and split-pin extrusion caps.')
    for shape, sizes in [
            ('round', [(20, 2), (12, 1), (16, 1), (25, 2), (30, 2)]),
            ('square', [(20, 2), (15, 1.5), (25, 2), (30, 2), (40, 2)]),
            ('rectangular', [(40, 2, 20), (20, 1, 10), (30, 1.5, 15), (50, 2, 25), (60, 2, 40)])]:
        label = 'Tube diameter' if shape == 'round' else 'Tube width'
        rows = [dict(Width=w, Wall=t, Depth=min(w*.6, 16), Thickness=2, Rib=.7, Skirt=1.3,
                     **({'Height': h[0]} if h else {})) for w, t, *h in sizes]
        options = {label: 'Width'}
        if shape == 'rectangular':
            options['Tube height']='Height'
        options['Tube wall']='Wall'
        group.add(shape+'-tube-plug', shape.title()+' tube plug', lambda d: tube_cap(d, shape, False),
                  rows, options, {'Insertion depth': 'Depth', 'Head thickness': 'Thickness',
                                'Skirt thickness': 'Skirt', 'Rib projection': 'Rib'},
                  'A hollow '+shape+' insert with three retaining fins and a flush perimeter.',
                  'Close the open end of a frame tube without increasing the outside section.',
                  'Wall sets the tube wall. The fins match the nominal inside section in the installed state. '
                  'Allow for the actual corner radii and fit before fabrication.',
                  ['ribbed plug', shape+' tube', 'заглушка труби', 'ребриста заглушка',
                   {'round': 'кругла', 'square': 'квадратна', 'rectangular': 'прямокутна'}[shape]], material='Polyethylene')
        if shape != 'rectangular':
            group.add(shape+'-sleeve-cap', shape.title()+' sleeve cap', lambda d: tube_cap(d, shape, True),
                      [dict(Width=w, Depth=w*.7, Thickness=2, Skirt=1.5) for w, _ in sizes],
                      {label: 'Width'}, {'Overlap': 'Depth', 'End thickness': 'Thickness', 'Side wall': 'Skirt'},
                      'A closed '+shape+' sleeve fits over the outside of the tube.',
                      'Cover a cut end when a fastener or insert occupies the tube interior.',
                      'Width sets the clear socket size. Add twice the Skirt thickness for the outside size.',
                      ['push-on cap', 'external '+shape+' cap', 'зовнішня заглушка', 'ковпачок на трубу'],
                      material='Polyethylene')
    for twin in [False, True]:
        rows = ([dict(Width=20, Span=s, Thickness=3, Pin=4.2, Depth=7) for s in (40, 60, 80)]
                if twin else [dict(Width=s, Thickness=3, Pin=t, Depth=8) for s, t in [(20, 4.2), (30, 6.8), (40, 6.8)]])
        group.add('twin-profile-end-cap' if twin else 'profile-end-cap',
                  ('Twin-pin' if twin else 'Single-pin')+' extrusion cap', profile_cap, rows,
                  {'Profile': lambda d: f"{d['Width']}×{d.get('Span', d['Width'])}"},
                  {'Pin diameter': 'Pin', 'Pin length': 'Depth', 'Head thickness': 'Thickness',
                   **({'Pin spacing': lambda d: mm(d['Span']-d['Width'])} if twin else {})},
                  'A rounded end cover with '+('two split pins.' if twin else 'a central split pin.'),
                  'Close the end of a slotted aluminum extrusion.',
                  ('The pins align with the two outermost core bores. ' if twin else '')+
                  'Pin follows the nominal untapped bore. Depth excludes the cover thickness.',
                  ['profile cap', 'extrusion plug', 'заглушка профілю', 'торцева кришка',
                   *(['2040', '2060', '2080'] if twin else ['2020', '3030', '4040'])], material='Polyethylene')
    group.save()


def fan(d, kind):
    body = 'Fan gasket' if kind == 'gasket' else 'Fan frame'
    p = Part(**d)
    plate(p, body, 'Size', 'Size')
    round_corners(p, d, d['Size'], d['Size'], '(Size-Pitch)/2')
    fixings(p, body)
    if kind == 'duct':
        p.cylinder('Duct spigot', 'Duct', 'Length', 'Thickness', 'join')
        p.bore('Length+Thickness', 'Opening')
    else:
        p.bore('Thickness', 'Opening')
    if kind == 'slat':
        for i in range(-4, 5):
            box(p, body, ['-Opening/2', f'Opening*{i}/10-Bar/2', 0], 'Opening', 'Bar', 'Thickness',
                f'Cross bar {i+5}')
    if kind == 'ring':
        box(p, body, ['-Size/2', '-Bar/2', 0], 'Size', 'Bar', 'Thickness', 'Cross member')
        box(p, body, ['-Bar/2', '-Size/2', 0], 'Bar', 'Size', 'Thickness', 'Vertical member')
        for i in (1, 2, 3):
            inner = f'Opening*{i}/8-Bar/2'
            outer = f'Opening*{i}/8+Bar/2'
            p.add('sketch.create', name=f'Ring section {i}', plane='XZ')
            p.add('sketch.line', closed=True, infer=False,
                  points=[[inner, 0], [outer, 0], [outer, '-Thickness'], [inner, '-Thickness']])
            p.add('sketch.finish')
            p.add('solid.revolve', name=f'Concentric rib {i}', axis='Z', operation='join')
    if kind == 'spacer':
        for i, (x, y) in enumerate([('-', '-'), ('-', ''), ('', ''), ('', '-')], 1):
            drill(p, body, [x+'Pitch/2', y+'Pitch/2', 'Thickness-Depth'], 'Recess', 'Depth+1 mm', f'Head seat {i}')
    if kind == 'gasket':
        polymer(p, [body], 'Silicone rubber', '#425260', 1.14)
        return p
    return aluminum(p, body)


def vent(d):
    body = 'Vent plate'
    p = Part(**d)
    if 'Diameter' in d:
        p.cylinder('Round blank', 'Diameter', 'Thickness', body_name=body)
        drill(p, body, ['BoltCircle/2', 0, -1], 'Hole', 'Thickness+2 mm', 'Fixing')
        p.add('solid.pattern.circular', name='Three mounting holes', features=['Fixing'], axis='Z', count=3)
        p.bore('Thickness', 'Perforation')
        for i in range(1, 4):
            name = f'Vent hole {i}'
            drill(p, body, [f'{i}*Diameter/10', 0, -1], 'Perforation', 'Thickness+2 mm', name)
            p.add('solid.pattern.circular', name=f'Vent row {i}', features=[name], axis='Z', count=6*i)
    else:
        plate(p, body, 'Width', 'Height')
        round_corners(p, d, d['Width'], d['Height'], 'Height/10')
        lengths(p, PitchX='Width-2*Inset', PitchY='Height-2*Inset')
        fixings(p, body, 'PitchX', 'PitchY')
        for i in range(-4, 5):
            box(p, body, [f'{i}*Width/12-Slot/2', '-Height/3', -1], 'Slot', 'Height*2/3',
                'Thickness+2 mm', f'Vent slot {i+5}', 'cut')
    return aluminum(p, body)


def ventilation():
    group = Group('ventilation', 'Grilles & ventilation',
                  'Match fan fitting patterns or choose a passive vent for an enclosure panel.')
    for kind, slug, name, description, use, note, tags in [
        ('ring', 'fan-ring-grille', 'Concentric fan grille',
         'Three flat rings span the opening on four radial supports.',
         'Place a circular grille over a fan cutout on a machine cover.',
         'Bar sets the width of both rings and supports.', ['кільцева решітка', 'ring guard']),
        ('slat', 'fan-slat-grille', 'Parallel bar fan grille',
         'Nine parallel bars cross a round opening in a square mounting plate.',
         'Cover a square axial fan with a low-profile grille.',
         'Keep Bar smaller than one tenth of Opening.', ['решітка вентилятора', 'bar grille']),
        ('spacer', 'fan-spacer', 'Recessed fan spacer',
         'A rigid spacer with four recessed screw seats and a circular throat.',
         'Stand a fan off a wall or create clearance behind a grille.',
         'Depth controls the head pocket. Keep it below Thickness.', ['проставка вентилятора', 'fan shroud']),
        ('gasket', 'fan-gasket', 'Square fan gasket',
         'A thin silicone gasket fits between a fan frame and an enclosure wall.',
         'Plan a compliant joint around a round panel opening.',
         'Thickness describes the uncompressed sheet.', ['прокладка вентилятора', 'fan seal']),
        ('duct', 'fan-duct-flange', 'Fan to round duct flange',
         'A cylindrical spigot rises from a square fan mounting flange.',
         'Connect an enclosure vent to a round hose.',
         'Duct is the spigot outside diameter. Length excludes the flange.', ['фланець повітроводу', 'hose adapter'])
    ]:
        rows = []
        seat = {'Hole pitch': 'Pitch', 'Hole diameter': 'Hole', 'Clear opening': 'Opening'}
        for size, pitch, hole, opening, bar in [(80, 71.5, 4.5, 74, 2.5), (40, 32, 3.4, 36, 1.4), (120, 105, 4.5, 112, 3.5)]:
            d = dict(Size=size, Pitch=pitch, Hole=hole, Opening=opening, Thickness=2)
            if kind in ('ring', 'slat'):
                d['Bar']=bar
                seat['Bar width']='Bar'
            if kind == 'spacer':
                d.update(Thickness=10, Recess=6.5 if size == 40 else 7.5, Depth=3.5)
                seat.update({'Head recess': 'Recess', 'Recess depth': 'Depth'})
            if kind == 'duct':
                duct = {40: 38, 80: 75, 120: 110}[size]
                d.update(Thickness=3, Opening=duct-4, Duct=duct, Length=size/3 if size == 120 else size/2)
                seat.update({'Spigot diameter': 'Duct', 'Spigot length': 'Length'})
            rows.append(d)
        group.add(slug, name, lambda d: fan(d, kind), rows, {'Fan size': 'Size', 'Thickness': 'Thickness'}, seat,
                  description, use, 'Match Pitch to the center spacing of the four fan holes. '+note,
                  ['axial fan', 'вентилятор', 'охолодження', 'вентиляція', *tags],
                  material='Silicone rubber' if kind == 'gasket' else 'Aluminum')
    group.add('rectangular-vent', 'Slotted panel vent', vent,
              [dict(Width=w, Height=w/2, Thickness=2, Slot=w/20, Hole=3.4, Inset=w/16) for w in [100, 80, 150]],
              {'Width': 'Width', 'Height': 'Height'},
              {'Slot width': 'Slot', 'Hole diameter': 'Hole', 'Fixing inset': 'Inset', 'Thickness': 'Thickness'},
              'A rectangular plate with nine vertical slots and four mounting holes.',
              'Vent a narrow enclosure wall above a controller or power supply.',
              'Inset sets the fixing centers from both adjacent edges. Slot changes the width of each opening.',
              ['panel grille', 'slotted cover', 'вентиляційна решітка', 'щілинна вентиляція'])
    group.add('round-vent', 'Perforated round vent', vent,
              [dict(Diameter=w, Thickness=2, Hole=3.4, BoltCircle=w*.82, Perforation=w*.065) for w in [80, 60, 100]],
              {'Diameter': 'Diameter', 'Thickness': 'Thickness'},
              {'Fixing circle': 'BoltCircle', 'Hole diameter': 'Hole', 'Vent holes': 'Perforation'},
              'A circular cover with three mounting holes and 37 smaller ventilation holes.',
              'Cover a round ventilation port in a removable enclosure wall.',
              'BoltCircle sets the fixing diameter. Keep Perforation below one tenth of Diameter.',
              ['round grille', 'perforated plate', 'вентиляційна решітка', 'перфорована кришка'])
    group.save()


if __name__ == '__main__':
    joining_plates()
    brackets()
    caps()
    ventilation()
