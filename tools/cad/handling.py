"""Editable handling fixtures for mechanism layouts. No load calculations."""
import sys

from component import build
from enclosure_parts import box, drill, round_bar
from hardware import mm
from motion import CHROME, STEEL, Part, ROOT, run


def swivel(d):
    p = Part(**d, Foot='BaseDiameter*0.25', Radius='(Opening+WireDiameter)/2',
             Neck='WireDiameter*1.3', Center='Neck + Radius + WireDiameter*0.3')
    p.add('parameters.add', name='Swivel', unit='deg', expression='15 deg')
    round_bar(p, 'Base', [0, '-Foot', 0], 'BaseDiameter', 'Foot', axis='Y')
    round_bar(p, 'Base', [0, '-Foot-StudLength', 0], 'Nominal', 'StudLength', 'Stud', axis='Y')
    p.add('solid.thread', name='Stud thread', face=[d['Nominal']/2, -d['BaseDiameter']/4-d['StudLength']*.8, 0],
          modeled=False)
    round_bar(p, 'Base', [0, 0, 0], 'Nominal', 'Neck*0.65', 'Journal', axis='Y')
    round_bar(p, 'Eye', [0, 0, 0], 'BaseDiameter*0.82', 'Neck', axis='Y')
    drill(p, 'Eye', [0, -1, 0], 'Nominal + 0.2 mm', 'Neck*0.7 + 1 mm', 'Journal bore', 'Y')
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
    p = Part(**d, Mount='Diameter/2 + EyeBore', Lug='EyeBore*1.8', Hub='Diameter*0.3',
             Outlet='Diameter*0.6', Lower='-Outlet - Extension - EyeBore')
    p.cylinder('Case', 'Diameter', 'Thickness', '-Thickness/2', body_name='Housing')
    p.chamfer('Case chamfers', [(d['Diameter'], sign*d['Thickness']/2) for sign in (-1, 1)],
              'Thickness*0.1')
    for name, start in [('Front', 'Thickness/2'), ('Back', '-Thickness*0.58')]:
        p.cylinder(name+' cover', 'Diameter*0.71', 'Thickness*0.08', start, 'join')
    p.cylinder('Drum cap', 'Hub', 'Thickness*0.06', 'Thickness*0.58', 'join')
    box(p, 'Housing', ['-Lug/2', 'Diameter*0.4', '-EyeBore/2'], 'Lug', 'Mount-Diameter*0.4',
        'EyeBore', 'Upper web')
    round_bar(p, 'Housing', [0, 'Mount', '-EyeBore/2'], 'Lug', 'EyeBore', 'Top lug')
    drill(p, 'Housing', [0, 'Mount', '-EyeBore'], 'EyeBore', 'EyeBore*2', 'Suspension hole')
    round_bar(p, 'Housing', [0, '-Outlet', 0], 'EyeBore', 'Diameter*0.2', 'Line outlet', axis='Y')
    p.finish('Housing', '#d69923', material='Aluminum')
    round_bar(p, 'Line', [0, '-Outlet - Extension', 0], 'LineDiameter', 'Extension', axis='Y')
    p.finish('Line', '#515b69')
    round_bar(p, 'Terminal', [0, 'Lower', '-EyeBore/4'], 'Lug', 'EyeBore/2')
    round_bar(p, 'Terminal', [0, 'Lower+EyeBore*0.55', 0], 'EyeBore*0.6',
              'EyeBore*0.45', 'Terminal neck', axis='Y')
    drill(p, 'Terminal', [0, 'Lower', '-EyeBore'], 'EyeBore', 'EyeBore*2', 'Tool hole')
    p.finish('Terminal', STEEL)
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
             Tip='min(Opening,max(0 mm,Gap))', Depth='Reach+Wall')
    box(p, 'Yoke', ['-Stock/2',0,'-Width/2'],'Stock','Depth','Width')
    box(p, 'Yoke', ['-Opening/2',-1,'-Width/2-1 mm'],'Opening','Reach+1 mm','Width+2 mm','Slot','cut')
    round_bar(p, 'Yoke', [0,'Depth+Eye/2','-Width/2'], 'Eye+Wall', 'Width', 'Attachment lug')
    drill(p, 'Yoke', [0,'Depth+Eye/2','-Width/2-1 mm'],'Eye','Width+2 mm','Eye hole')
    drill(p, 'Yoke', ['Opening/2-1 mm','Reach/2',0],'Spindle+0.2 mm','Wall+2 mm','Spindle seat','X')
    round_bar(p, 'Screw', ['Tip-Opening/2','Reach/2',0], 'Spindle','Opening+Wall+2 mm', axis='X')
    round_bar(p, 'Screw', ['Tip+Stock/2+2 mm','Reach/2',0], 'Spindle*1.8','Spindle*0.6','Knob','X')
    p.finish('Yoke', '#d4843d')
    p.finish('Screw', CHROME)
    return p


def check(slug, bodies, change):
    for file in (ROOT.parent / 'mechanisms' / 'handling' / slug).rglob('*.sc'):
        p = Part()
        if bodies > 1:
            p.add('inspect.interference')
        if file.name == 'model.sc':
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
        description='Slotted plate grip with a mounting eye and adjustable screw envelope.',
        application='Check clearance for gripping sheet edges in a handling fixture. Layout only, without a lifting rating.',
        principle='Gap sets the distance from the screw tip to the fixed jaw. Reach measures the full slot depth. Threads are omitted.',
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
        principle='Swivel rotates the eye around the stud axis. The model omits internal retention hardware and represents the thread by its designation.',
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
        3, {'Extension': '185 mm'},
        options={'Case diameter': 'Diameter', 'Line extension': 'Extension', 'Eye bore': 'EyeBore'},
        specs={'Line diameter': 'LineDiameter', 'Case thickness': 'Thickness'},
        seat={'Eye spacing': lambda d: mm(d['Diameter']*1.1+d['Extension']+2*d['EyeBore']),
              'Depth over covers': lambda d: mm(d['Thickness']*1.22)},
        description='Suspended reel housing with a straight line and a separate attachment eye.',
        application='Place a suspended tool relative to a workstation and compare reach at different extensions.',
        principle='Extension moves the lower eye and changes the exposed line length. The internal spring, reel and forces are outside the layout model.',
        notes={'Extension': 'Exposed line length between the outlet and the lower terminal.',
               'EyeBore': 'Hole diameter at both ends of the assembly.'},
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
