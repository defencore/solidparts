"""Editable handling fixtures for mechanism layouts. No load calculations."""
import sys
from math import pi, radians

from component import build
from enclosure_parts import box, drill, round_bar
from hardware import mm, profile
from motion import BRONZE, CHROME, STEEL, Part, ROOT, run


def swivel(d):
    p = Part(**d, Foot='BaseDiameter*0.25', Radius='(Opening+WireDiameter)/2',
             Neck='WireDiameter*1.3', Center='Neck + Radius + WireDiameter*0.3')
    p.add('parameters.add', name='Swivel', unit='deg', expression='15 deg')
    round_bar(p, 'Base', [0, '-Foot', 0], 'BaseDiameter', 'Foot', axis='Y')
    round_bar(p, 'Base', [0, '-Foot-StudLength', 0], 'Nominal', 'StudLength', 'Stud', axis='Y')
    p.add('solid.thread', name='Stud thread', face=[d['Nominal']/2, -d['BaseDiameter']/4-d['StudLength']*.8, 0],
          modeled=False)
    round_bar(p, 'Base', [0, 0, 0], 'Nominal', 'Neck*0.58', 'Journal', axis='Y')
    round_bar(p, 'Base', [0, 'Neck*0.58', 0], 'Nominal*1.4', 'Neck*0.18', 'Retainer', axis='Y')
    round_bar(p, 'Eye', [0, 0, 0], 'BaseDiameter*0.82', 'Neck', axis='Y')
    drill(p, 'Eye', [0, -1, 0], 'Nominal + 0.2 mm', 'Neck*0.6 + 1 mm', 'Journal bore', 'Y')
    drill(p, 'Eye', [0, 'Neck*0.55', 0], 'Nominal*1.4 + 0.3 mm', 'Neck*0.24', 'Retainer pocket', 'Y')
    p.add('solid.torus', name='Loop', operation='join', targets=['Eye'],
          major='Radius', minor='WireDiameter/2', center=[0, 'Center', 0])
    p.add('solid.move', name='Eye orientation', bodies=['Eye'], axis=[0, 1, 0], angle='Swivel')
    p.finish('Base', '#555d68')
    p.finish('Eye', '#dc8243')
    return p


def pickup(d):
    p = Part(**d, Pocket='Diameter*0.83', Depth='Height*0.65')
    p.cylinder('Pot', 'Diameter', 'Height', body_name='Pot')
    p.chamfer('Edge breaks', [(d['Diameter'], 0), (d['Diameter'], d['Height'])], 'Height*0.07')
    p.cylinder('Boss', 'Nominal*2', 'BossHeight', 'Height', 'join')
    p.cylinder('Insert pocket', 'Pocket', 'Depth+1 mm', -1, 'cut')
    p.cylinder('Mounting bore', 'Nominal', 'BossHeight+1 mm', 'Height', 'cut')
    p.add('solid.thread', name='Mounting thread', modeled=False,
          face=[d['Nominal']/2, 0, d['Height']+d['BossHeight']*.8])
    p.finish('Pot', CHROME)
    p.cylinder('Magnetic insert', 'Pocket - 0.4 mm', 'Depth', body_name='Magnet')
    p.add('material.create', name='Magnetic insert', density_g_cm3=7.5, color='#48525e')
    p.finish('Magnet', '#48525e', material='Magnetic insert')
    return p


def balancer(d):
    p = Part(**d, Mount='Diameter/2 + EyeBore', Lug='EyeBore*1.7',
             Outlet='Diameter*0.59', DrumRadius='Diameter*0.34', LineZ='-Thickness*0.205',
             Travel='DrumRadius*4.4', Payout='min(Travel,max(0 mm,Extension))',
             Drop='Outlet+Payout', HookWire='EyeBore*0.34', HookRadius='(EyeBore+HookWire)/2',
             Heel='Drop+EyeBore*1.2', Arbor='Diameter*0.08', Rim='Diameter*0.30',
             Gauge='Diameter*0.005', Band='Thickness*0.29')
    p.add('parameters.add', name='DrumAngle', unit='deg',
          expression='180 deg*Payout/(3.14159265359*DrumRadius)')
    p.add('parameters.add', name='Wrap', unit='deg', expression='310 deg-DrumAngle')
    p.add('parameters.add', name='HookSwivel', unit='deg', expression='0 deg')

    # Fixed backplate, eye, journal and cable guide. The front is open so
    # both spring anchors and the drum can be seen from the same side.
    round_bar(p, 'Frame', [0,0,'-Thickness/2'], 'Diameter', 'Thickness*0.10')
    box(p, 'Frame', ['-Lug/2','Diameter*0.425','-Thickness/2'], 'Lug',
        'Mount-Diameter*0.425', 'Thickness*0.52', 'Hanger web')
    round_bar(p, 'Frame', [0,'Mount','-Thickness/2'], 'Lug','Thickness*0.52','Suspension eye')
    drill(p, 'Frame', [0,'Mount','-Thickness'], 'EyeBore','2*Thickness','Hanger pin bore')
    box(p, 'Frame', ['DrumRadius-EyeBore*0.45','-Outlet','-Thickness/2'],
        'EyeBore*0.9','Outlet-Diameter*0.32','Thickness*0.55','Guide lug')
    drill(p, 'Frame', ['DrumRadius','-Outlet-1 mm','LineZ'], 'LineDiameter*1.3',
          'Diameter*0.32','Line guide','Y')
    round_bar(p, 'Frame', [0,0,'-Thickness*0.4'], 'Diameter*0.09','Thickness*0.9','Fixed journal')
    round_bar(p, 'Frame', [0,0,'Thickness*0.03'], 'Diameter*0.13','Thickness*0.39','Arbor shoulder')
    box(p, 'Frame', ['Diameter*0.05','-Diameter*0.008','Thickness*0.06'],
        'Arbor+Gauge-Diameter*0.05','Diameter*0.025','Thickness*0.34','Fixed spring seat')
    box(p, 'Frame', ['Arbor-Gauge/2-0.08 mm','-Diameter*0.01','Thickness*0.055'],
        'Gauge+0.16 mm','Diameter*0.01+0.05 mm','Thickness*0.36','Inner tang slot','cut')
    p.finish('Frame', '#cc832c', material='Aluminum')

    # Rear and front lips contain the line in a single circular groove.
    round_bar(p, 'Drum', [0,0,'-Thickness*0.38'],'Diameter*0.75','Thickness*0.07')
    round_bar(p, 'Drum', [0,0,'-Thickness*0.31'],'2*DrumRadius-LineDiameter',
              'Thickness*0.21','Cable land')
    round_bar(p, 'Drum', [0,0,'-Thickness*0.10'],'Diameter*0.75','Thickness*0.10','Front lip')
    drill(p, 'Drum', [0,0,'-Thickness'], 'Diameter*0.12','2*Thickness','Bearing seat')
    box(p, 'Drum', ['DrumRadius-LineDiameter',0,'LineZ-LineDiameter*0.7'],
        'LineDiameter*1.65','LineDiameter','LineDiameter*1.4','Cable anchor')
    p.add('solid.move', name='Index cable end', bodies=['Drum'], axis=[0,0,1], angle='310 deg')
    box(p, 'Drum', ['-Rim-Diameter*0.015','-Diameter*0.01',0], 'Diameter*0.022','Diameter*0.035',
        'Thickness*0.4','Outer spring seat')
    box(p, 'Drum', ['-Rim-Gauge/2-0.08 mm','-Diameter*0.012','Thickness*0.05'],
        'Gauge+0.16 mm','Diameter*0.012+0.05 mm','Thickness*0.36','Outer tang slot','cut')
    for sign in ['','-']:
        drill(p, 'Drum', [0,sign+'Diameter*0.20','-Thickness'],'Diameter*0.12',
              '2*Thickness', 'Spoke opening '+('B' if sign else 'A'))
    p.add('solid.move', name='Unwind reel', bodies=['Drum'], axis=[0,0,1], angle='-DrumAngle')
    p.finish('Drum', '#476178', material='Aluminum')
    round_bar(p, 'Bushing', [0,0,'-Thickness*0.38'], 'Diameter*0.12', 'Thickness*0.38')
    drill(p, 'Bushing', [0,0,'-Thickness'], 'Diameter*0.09+0.14 mm','2*Thickness','Journal fit')
    p.finish('Bushing', BRONZE)

    # Reallocate bend from outer to inner turns as the reel rotates. The
    # cubic radius starts and ends tangent to the seats. Weighting angle
    # by 5*mean radius/radial span keeps the integral of r d(theta) fixed.
    p.add('sketch.create', name='Clock spring path', plane='XY')
    radial = '(Arbor+(Rim-Arbor)*(3-2*t)*t*t)'
    theta = '-(1620 deg*t+DrumAngle*t*(1+2.5*(Arbor+Rim)/(Rim-Arbor)*(1-t)))'
    p.add('sketch.equation_curve', x=radial+'*cos('+theta+')', y=radial+'*sin('+theta+')',
          start=0, end=1, tolerance=.012)
    p.add('sketch.solve')
    p.add('sketch.finish')
    p.steps.extend(profile('Spring strip', [['Arbor-Gauge/2',0], ['Arbor+Gauge/2',0],
                                           ['Arbor+Gauge/2','-Band'], ['Arbor-Gauge/2','-Band']]))
    p.add('solid.sweep', name='Wind strip', body_name='Clock spring', sketch='Spring strip',
          path_sketch='Clock spring path', path=['s1'])
    p.add('solid.move', name='Fit spring', bodies=['Clock spring'], translate=[0,0,'Thickness*0.09'])
    p.finish('Clock spring', CHROME)

    # The remaining wrap and paid-out length sum to a constant. Both parts
    # use the same circular section and meet tangentially at the right side.
    p.add('sketch.create', name='Cable section', plane='XZ')
    p.add('sketch.circle.center', center=['DrumRadius','-LineZ'], diameter='LineDiameter')
    p.add('sketch.solve')
    p.add('sketch.finish')
    p.add('solid.revolve', name='Stored line', body_name='Cable', axis='Z', angle='Wrap')
    round_bar(p, 'Cable', ['DrumRadius','-Drop','LineZ'], 'LineDiameter','Drop','Free line','Y')
    p.finish('Cable', '#afaa9c')

    # Hook rotates on the suspension line without changing the reel setting.
    round_bar(p, 'Hook', [0,'-Heel',0], 'HookWire','EyeBore*1.2',axis='Y')
    round_bar(p, 'Hook', [0,'-Drop-EyeBore*0.48',0], 'HookWire*1.55','EyeBore*0.48','Ferrule','Y')
    p.add('sketch.create', name='Hook section', plane='XZ', offset='-Heel')
    p.add('sketch.circle.center', center=[0,0], diameter='HookWire')
    p.add('sketch.solve')
    p.add('sketch.finish')
    p.add('solid.revolve', name='Hook return', axis=dict(origin=['-HookRadius','-Heel',0],dir=[0,0,1]),
          angle=-215, operation='join', targets=['Hook'])
    p.add('solid.move', name='Hook orientation', bodies=['Hook'], axis=[0,1,0], angle='HookSwivel',
          translate=['DrumRadius',0,'LineZ'])
    p.finish('Hook', '#cd6e25')
    p.add('browser.visibility', items=['Clock spring path','Spring strip','Cable section','Hook section'],
          visible=False)
    return p


def sling(d):
    p = Part(**d, Outside='BendDiameter + 2*Thickness')
    box(p, 'Sling', ['-Outside/2', '-Span/2', 0], 'Outside', 'Span', 'Width')
    for sign, label in [('', 'Upper'), ('-', 'Lower')]:
        round_bar(p, 'Sling', [0, sign+'Span/2', 0], 'Outside', 'Width', label+' bend')
        drill(p, 'Sling', [0, sign+'Span/2', -1], 'BendDiameter', 'Width+2 mm', label+' clearance')
    box(p, 'Sling', ['-BendDiameter/2', '-Span/2', -1],
        'BendDiameter', 'Span', 'Width+2 mm', 'Clear span', 'cut')
    p.add('material.assign', bodies=['Sling'], material='Nylon')
    p.add('appearance.assign', bodies=['Sling'], color='#4a8c6a',
          pbr=dict(metallic=0, roughness=.8, dielectric_ior=1.5))
    return p


def thread(d):
    return f"M{d['Nominal']:g}"


def plate_grip(d):
    p = Part(**d, Wall='Width*0.55', Stock='Opening+2*Wall',
             Tip='min(Opening,max(0 mm,Gap))', Depth='Reach+Wall', Lead='Spindle/6')
    box(p, 'Yoke', ['-Stock/2',0,'-Width/2'],'Stock','Depth','Width')
    box(p, 'Yoke', ['-Opening/2',-1,'-Width/2-1 mm'],'Opening','Reach+1 mm','Width+2 mm','Slot','cut')
    round_bar(p, 'Yoke', [0,'Depth+Eye/2','-Width/2'], 'Eye+Wall', 'Width', 'Attachment lug')
    drill(p, 'Yoke', [0,'Depth+Eye/2','-Width/2-1 mm'],'Eye','Width+2 mm','Eye hole')
    drill(p, 'Yoke', ['Opening/2-1 mm','Reach/2',0],'Spindle+0.2 mm','Wall+2 mm','Spindle seat','X')
    round_bar(p, 'Screw', ['Tip-Opening/2',0,0], 'Spindle','Opening+Wall+2 mm', axis='X')
    round_bar(p, 'Screw', ['Tip+Stock/2+2 mm',0,0], 'Spindle*1.8','Spindle*0.6','Knob','X')
    box(p, 'Screw', ['Tip+Stock/2+2 mm+Spindle*0.38','-Spindle','-Spindle*0.08'],
        'Spindle*0.3','2*Spindle','Spindle*0.16','Drive slot','cut')
    p.add('solid.move', name='Screw advance', bodies=['Screw'], axis=[1,0,0],
          angle='360 deg*Tip/Lead', translate=[0,'Reach/2',0])
    p.finish('Yoke', '#d4843d')
    p.finish('Screw', CHROME)
    return p


def check_reel(file):
    from configure_pairs import read
    d = {p['name']: float(p['expr'].split()[0]) for p in read(file)['params']
         if p['name'] in ('Diameter','LineDiameter','Extension')}
    radius, wire = d['Diameter']*.34, d['LineDiameter']
    travel = radius*4.4
    steps = Part()
    positions = [d['Extension'], 0, travel*.37, travel+10]
    for index, pos in enumerate(positions):
        if index:
            steps.add('parameters.change', changes={'Extension': mm(pos), 'HookSwivel': f'{index*85} deg'})
        steps.add('inspect.measure')
        steps.add('inspect.interference')
    reports = run(steps.steps, '--in', file)
    assert not any(report.get('errors') for report in reports), file
    cable_volume = pi*(wire/2)**2*(d['Diameter']*.59 + radius*radians(310))
    spring_volumes = []
    for pos, report in zip(positions, (r for r in reports if 'body_count' in r), strict=True):
        pieces = {body['name']: body for body in report['bodies']}
        assert len(pieces) == 6 and all(b['closed'] for b in pieces.values()), file
        end = -d['Diameter']*.59-min(travel,pos)
        assert abs(pieces['Cable']['bbox']['min'][1]-end) < .001, file
        assert abs(pieces['Hook']['bbox']['max'][1]-end) < .001, file
        assert abs(pieces['Cable']['volume_mm3']/cable_volume-1) < .001, file
        spring_volumes.append(pieces['Clock spring']['volume_mm3'])
    assert max(spring_volumes)/min(spring_volumes) < 1.005, file


def check(slug, bodies, change):
    for file in (ROOT.parent / 'mechanisms' / 'handling' / slug).rglob('*.sc'):
        if slug == 'tool-balancer':
            check_reel(file)
            continue
        p = Part()
        if bodies > 1:
            p.add('inspect.interference')
        if file.name == 'model.sc' or slug in ('swivel-hoist-ring','plate-grip'):
            p.add('parameters.change', changes=change)
            if bodies > 1:
                p.add('inspect.interference')
        p.add('inspect.measure')
        *reports, state = run(p.steps, '--in', file)
        assert all(not result.get('errors') for result in reports)
        assert len(state['bodies']) == bodies and all(b['closed'] for b in state['bodies'])


def generate(slugs):
    def add(slug, title, make, dimensions, sizes, bodies, change, **metadata):
        if slugs and slug not in slugs:
            return
        rows = [dict(zip(dimensions.split(), row, strict=True)) for row in sizes]
        build('mechanisms/handling', slug, title, make, rows, family='handling', bodies=bodies,
              source='Assembly' if bodies > 1 else 'Purchased', **metadata)
        check(slug, bodies, change)

    add('plate-grip', 'Screw plate clamp', plate_grip,
        'Opening Reach Width Eye Spindle Gap',
        [(16,36,20,14,10,8),(10,22,14,9,6,5),(20,45,24,18,12,10),(32,60,32,22,16,16)],
        2, {'Gap':'2 mm'},
        options={'Opening':'Opening','Reach':'Reach','Jaw width':'Width'},
        specs={'Spindle diameter':'Spindle','Material':'Steel'}, seat={'Eye bore':'Eye','Plate thickness':'Gap'},
        description='Plate grip with a mounting eye and a rotating slotted clamping screw.',
        application='Check clearance for gripping sheet edges in a handling fixture. Layout only, without a lifting rating.',
        principle='Gap sets the distance from the screw tip to the fixed jaw, from zero to Opening. One turn advances by Lead. Thread flanks are omitted.',
        notes={'Gap':'Clamping clearance. The slotted screw rotates as it moves.',
               'Lead':'Axial advance of the screw per full turn.'},
        keywords=['plate lifting clamp','lifting clamps','plate grip','захват для листа','затискач'])

    add('swivel-hoist-ring', 'Swivel hoist ring', swivel,
        'Nominal StudLength BaseDiameter Opening WireDiameter',
        [(8, 14, 24, 20, 7), (6, 11, 19, 15, 5), (10, 18, 30, 26, 9), (12, 22, 36, 32, 11)],
        2, {'Swivel': '90 deg'},
        options={'Thread': thread, 'Eye opening': 'Opening', 'Stud length': 'StudLength'},
        specs={'Loop section': 'WireDiameter', 'Material': 'Steel'},
        seat={'Base diameter': 'BaseDiameter', 'Loop outside diameter': lambda d: mm(d['Opening']+2*d['WireDiameter'])},
        description='Rotating closed eye on a circular base with a nominal threaded stud.',
        application='Check clearance between a rotating attachment point and nearby fixtures. Layout only, with no rated capacity.',
        principle='Swivel rotates the eye around the stationary stud. A captive head runs inside a recessed seat in the eye. The stud thread is cosmetic.',
        notes={'Swivel': 'Angle of the eye around the mounting axis in degrees.',
               'Opening': 'Clear inside diameter of the eye.',
               'StudLength': 'Projection below the mounting base.'},
        keywords=['hoist rings', 'lifting eye', 'swivel eye', 'поворотний рим-болт', 'поворотне кільце', 'вушко'])

    add('magnetic-pickup-head', 'Magnetic pickup head', pickup,
        'Nominal Diameter Height BossHeight',
        [(6, 32, 8, 9), (4, 16, 5, 6), (5, 25, 7, 8), (8, 42, 10, 12)],
        2, {'Height': '9 mm'},
        options={'Thread': thread, 'Diameter': 'Diameter', 'Cup height': 'Height'},
        specs={'Boss height': 'BossHeight', 'Magnet diameter': lambda d: mm(d['Diameter']*.83-.4)},
        seat={'Thread depth': 'BossHeight', 'Overall height': lambda d: mm(d['Height']+d['BossHeight'])},
        description='Steel pot with a separate flush magnetic insert and a tapped mounting boss.',
        application='Position a magnetic gripper on a transfer arm. This layout model omits magnetic force and load ratings.',
        principle='The contact face stays at Z = 0 as Height changes. BossHeight controls the nominal threaded socket depth. The thread is cosmetic.',
        notes={'Height': 'Cup height excluding the boss.', 'BossHeight': 'Socket depth above the cup.'},
        keywords=['pot magnet', 'lifting magnets', 'magnetic gripper', 'магнітний захват', 'чашковий магніт'])

    add('tool-balancer', 'Spring tool balancer', balancer,
        'Diameter Thickness Extension LineDiameter EyeBore',
        [(82, 32, 65, 2, 12), (60, 24, 45, 1.5, 9), (100, 38, 100, 2.5, 14), (120, 44, 160, 3, 16)],
        6, None,
        options={'Case diameter': 'Diameter', 'Line extension': 'Extension', 'Eye bore': 'EyeBore'},
        specs={'Line diameter': 'LineDiameter', 'Frame depth': 'Thickness',
               'Drum pitch diameter':lambda d:mm(d['Diameter']*.68)},
        seat={'Maximum extension': lambda d:mm(d['Diameter']*.34*4.4),
              'Hook opening diameter':'EyeBore'},
        description='Open-frame reel with a bronze bushing, strip spring, guided cable and swivel hook.',
        application='Check hook reach and cable travel beneath a suspension point. The open face exposes the spring and drum.',
        principle='Set Extension between zero and Travel. Cable paid out turns the drum and winds the strip between the fixed arbor and moving outer seat. HookSwivel rotates the hook separately. The strip shape approximates winding. Forces and load ratings are not calculated.',
        notes={'Extension':'Cable below the guide, limited to the available Travel.',
               'HookSwivel':'Hook angle about the cable axis, in degrees.',
               'EyeBore':'Inside diameter of the suspension eye and hook bend.'},
        keywords=['spring balancer', 'tool retractor', 'пружинний балансир', 'балансир інструмента', 'підвіс'])

    add('endless-web-sling', 'Endless web sling', sling,
        'BendDiameter Span Width Thickness',
        [(42, 155, 25, 3), (25, 100, 15, 2), (60, 220, 35, 4), (80, 300, 50, 5)],
        1, {'Span': '200 mm'},
        options={'Bend diameter': 'BendDiameter', 'Center span': 'Span', 'Web width': 'Width'},
        specs={'Material': 'Nylon', 'Web thickness': 'Thickness'},
        seat={'Overall length': lambda d: mm(d['Span']+d['BendDiameter']+2*d['Thickness']),
              'Outside width': lambda d: mm(d['BendDiameter']+2*d['Thickness'])},
        description='Flat webbing loop around two parallel supports with equal bend diameters.',
        application='Reserve the space between a fixture and a sling attachment. Layout only, with no rated capacity.',
        principle='Span separates the two bend centers. The web follows straight sides and semicircular ends without modeling stretch or seams.',
        notes={'BendDiameter': 'Inside diameter of each return bend.', 'Width': 'Width of the web along the Z axis.'},
        keywords=['webbing', 'flat sling', 'slings', 'strap', 'строп', 'текстильна стропа', 'кільцевий строп'])


if __name__ == '__main__':
    generate(sys.argv[1:])
