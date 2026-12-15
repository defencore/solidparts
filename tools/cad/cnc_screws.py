"""T8 screws and matching flanged nuts, individually and as a screw joint."""
import math
import sys

from component import build
from configure_pairs import read, write
from hardware import mm, profile
from motion import CHROME, ROOT, Part, run

GROUP = 'motion/lead-screws'
SCREW, NUT, DRIVE = 't8-lead-screw', 't8-flange-nut', 't8-screw-drive'
UNITS = {'Starts': '', 'DriveAngle': 'deg'}


def thread(p, internal=False):
    # The tooth section depends on pitch. A single winding advances by Lead,
    # and the remaining starts are evenly spaced around the same axis.
    label = 'Nut' if internal else 'Screw'
    sketch, seed = label + ' section', label + ' helix'
    root = 'Major/2 - 0.54*Pitch'
    crest = 'Major/2 + 0.02*Pitch' if internal else 'Major/2'
    half = '0.265*Pitch' if internal else '0.25*Pitch'
    # Sketch Y points along -Z. The nut cutter starts one pitch earlier so
    # it fully clears both ends and stays phased with the external thread.
    start = '0.6*Pitch' if internal else '-0.4*Pitch'
    points = []
    for radius, sign in [(root, '+'), (crest, '+'), (crest, '-'), (root, '-')]:
        width = f'{half} + (Major/2 - Pitch/4 - ({radius}))*tan(15 deg)'
        points.append([radius, f'{start} {sign} ({width})'])
    p.steps.extend(profile(sketch, points))
    p.add('solid.coil', name=seed, sketch=sketch, pitch='Lead', axis='Z', clockwise=False,
          height='NutLength + 1.2*Pitch' if internal else 'Length - 0.8*Pitch',
          operation='cut' if internal else 'join')
    p.add('solid.pattern.circular', name=label + ' starts', features=[seed], axis='Z', count='Starts')
    p.add('browser.visibility', items=[sketch], visible=False)


def screw(p):
    p.cylinder('Root cylinder', 'Major - Pitch', 'Length', body_name='Lead screw')
    thread(p)
    p.finish('Lead screw', CHROME)


def nut(p):
    p.cylinder('Mounting flange', 'Flange', 'Thickness', body_name='Travel nut')
    p.cylinder('Locating boss', 'Hub', 'NutLength - Thickness', 'Thickness', 'join')
    p.add('solid.cylinder', name='Bolt opening', diameter='Hole', height='Thickness + 2 mm',
          base=['BoltCircle/2', 0, -1], operation='cut')
    p.add('solid.pattern.circular', name='Four holes', features=['Bolt opening'], count=4, axis='Z')
    p.bore('NutLength', 'Major - 0.96*Pitch')
    thread(p, internal=True)
    p.finish('Travel nut', '#cb903c', material='Brass')


def link(p):
    # The neutral placement must be an integer multiple of pitch. Turning
    # the screw clockwise viewed from +Z moves the non-rotating nut along +Z.
    p.add('parameters.add', name='Home', expression='round((Length - NutLength)/(2*Pitch))*Pitch')
    p.add('parameters.add', name='Stroke', expression='Length - NutLength - 2*Pitch')
    p.add('parameters.add', name='Travel', expression='min(Stroke + Pitch - Home, '
          'max(Pitch - Home, Position + Lead * DriveAngle / 360 deg))')
    for component, make in [('Screw', screw), ('Nut', nut)]:
        p.add('component.create', name=component, grounded=False)
        make(p)
        p.add('component.activate', component='root')
    for name, part, kind, z in [('Rotation', 'Screw', 'revolute', -1), ('Translation', 'Nut', 'slider', 1)]:
        frame = dict(point=[0, 0, 0], x=[1, 0, 0], z=[0, 0, z])
        p.add('joint.create', name=name, type=kind, flip=True, a=dict(occurrence='root', **frame),
              b=dict(occurrence=part + ':1', **frame), offset='Home' if z > 0 else 0,
              values=[0] if z > 0 else ['Travel / Lead * 360 deg'])
    p.add('joint.limits', joint='Rotation', min='(Pitch - Home)/Lead * 360 deg',
          max='(Stroke + Pitch - Home)/Lead * 360 deg')
    p.add('joint.screw', a='Rotation', b='Translation', pitch='Lead')
    p.add('motion.study', name='One turn and return', steps=96,
          keys=[dict(joint='Rotation', points=[[0, 0], [48, 360], [96, 0]])])


def model(d):
    p = Part()
    for key, value in d.items():
        p.add('parameters.add', name=key, unit=UNITS.get(key, 'mm'), expression=str(value))
    p.add('parameters.add', name='Lead', expression='Pitch * Starts')
    if 'NutLength' not in d:
        screw(p)
    elif 'Length' not in d:
        nut(p)
    else:
        link(p)
    return p


def dimensions(slug, starts, length):
    d = dict(Major=8, Pitch=2, Starts=starts)
    if slug != NUT:
        d.update(Length=length)
    if slug != SCREW:
        d.update(NutLength=15, Hub=10.2, Flange=22, Thickness=3.5, BoltCircle=16, Hole=3.5)
    if slug == DRIVE:
        d.update(Position=0, DriveAngle=0)
    return d


def specifications(d):
    data = {'Major diameter': mm(d['Major']), 'Axial pitch': mm(d['Pitch']),
            'Starts': str(d['Starts']), 'Lead per turn': mm(d['Pitch'] * d['Starts']),
            'Included angle': '30°'}
    if 'NutLength' in d and 'Length' in d:
        data['Travel range'] = mm(d['Length']-d['NutLength']-2*d['Pitch'])
    data['Material'] = 'Steel' if 'Length' in d else 'Brass'
    if 'Length' in d and 'NutLength' in d:
        data['Material'] = 'Steel / brass'
    return data


def seed_pose(path):
    # build() sets the active row and dimensions on a shared feature tree.
    # SolidCraft stores the initial joint values separately, in radians, and
    # only updates them from their expressions on the first parameter edit.
    doc = read(path)
    values = {p['name']: float(p['expr'].split()[0]) for p in doc['params']
              if p['name'] in ('Starts', 'Pitch', 'Length', 'NutLength')}
    pitch = values['Pitch']
    lead = pitch * values['Starts']
    space = values['Length'] - values['NutLength']
    home = math.floor(space / (2*pitch) + .5) * pitch
    joints = doc['assembly']
    joints['links'][0]['ratio'] = lead / math.tau
    rotation, translation = joints['joints']
    rotation['limits'] = [[(pitch-home) * math.tau/lead, (space-pitch-home) * math.tau/lead]]
    translation['offset'] = home
    nut_instance = next(o for o in doc['occurrences'] if o['name'] == 'Nut:1')
    nut_instance['transform'][3][2] = home
    write(path, doc)


def verify_motion(path):
    params = {p['name']: p['expr'] for p in read(path)['params']}
    lead = float(params['Starts']) * float(params['Pitch'].split()[0])
    length = float(params['Length'].split()[0])
    p = Part()
    p.add('joint.list')
    p.add('inspect.measure')
    p.add('parameters.change', changes={'DriveAngle': '45 deg'})
    p.add('inspect.measure')
    p.add('inspect.interference')
    p.add('parameters.change', changes={'DriveAngle': '0 deg', 'Position': '1.25 mm'})
    p.add('inspect.measure')
    p.add('joint.drive', joint='Rotation', value=360)
    p.add('inspect.measure')
    links, neutral, angle, rotated, _, offset, shifted, drive, turn = run(p.steps, '--in', path)
    assert not links['errors'] and not links['conflicts'] and not angle['errors'] and not offset['errors']
    assert math.isclose(links['links'][0]['ratio'], lead/360) and drive['moved']

    def location(measurement):
        bodies = {b['name']: b['bbox'] for b in measurement['bodies']}
        assert math.isclose(bodies['Lead screw']['max'][2], length, abs_tol=.001)
        return bodies['Travel nut']['min'][2]

    home = location(neutral)
    assert abs(home - (length - float(params['NutLength'].split()[0]))/2) <= 1
    for report, expected in [(rotated, lead/8), (shifted, 1.25), (turn, lead)]:
        assert math.isclose(location(report)-home, expected, abs_tol=.001), (path, expected)
    print(f'{path.name}: {lead:g} mm per turn verified', flush=True)


def generate(slug):
    common = ['T8', 'T8 leadscrew', '3D printer', 'Z axis', 'CNC', 'ЧПК', 'Т8', '3д принтер',
              'трапецеїдальна різьба', 'багатозахідна різьба', 'хід за оберт']
    principle = ('Pitch is the spacing between adjacent crests. Lead equals Pitch times Starts. '
                 'Use the same T8 designation on both parts. T8×8 advances 8 mm per turn with four starts.')
    notes = {'Major': 'Screw outside diameter.', 'Pitch': 'Axial spacing between adjacent crests.',
             'Starts': 'Number of independent helices. Choose 1, 2 or 4 for T8×2, T8×4 or T8×8.'}
    options = {'Thread': lambda d: f"T8×{d['Pitch'] * d['Starts']}"}
    seat = {}
    extra = {}
    if slug != NUT:
        common.extend(['power screw', 'lead screw', 'ходовий гвинт', 'трапецеїдальний гвинт'])
        options['Length'] = 'Length'
        seat['Root diameter'] = lambda d: mm(d['Major'] - d['Pitch'])
    if slug != SCREW:
        common.extend(['lead screw nut', 'travel nut', 'гайка ходового гвинта', 'трапецеїдальна гайка'])
        seat.update({'Nut length': 'NutLength', 'Pilot diameter': 'Hub', 'Flange diameter': 'Flange',
                     'Flange thickness': 'Thickness', 'Bolt circle': 'BoltCircle', 'Hole diameter': 'Hole'})
    if slug == DRIVE:
        name = 'T8 lead screw and nut assembly'
        description = 'A rotating screw and a sliding brass nut joined by a native screw motion link.'
        application = 'Check travel and mounting clearance on a printer Z axis or a small CNC carriage.'
        principle += (' Set Position in mm from the middle of the screw and DriveAngle in degrees for '
                      'additional rotation. Travel follows both inputs and stops one pitch from either '
                      'end. Play One turn and return to see the nut move.')
        notes.update(Position='Offset from the central starting point. Leave at zero to drive by angle.',
                     DriveAngle='Positive angles turn the screw clockwise from +Z and advance the nut along +Z.')
        extra = dict(source='Assembly', bodies=2, bom=[
            dict(item=SCREW, code='T8.01.00.001', quantity=1),
            dict(item=NUT, code='T8.01.00.002', quantity=1)])
    elif slug == NUT:
        name = 'T8 flanged brass nut'
        description = 'Travel nut with a circular pilot, four fixing holes and a matching internal helix.'
        application = 'Locate a printer carriage on the pilot and attach it through the flange.'
        principle += ' Match Hub to the carriage recess and check BoltCircle before drilling.'
    else:
        name = 'T8 lead screw'
        description = 'Steel screw with a 2 mm axial pitch and one, two or four right-handed starts.'
        application = 'Choose the lead for the required travel per motor turn, then set the shaft length.'
        principle += ' Length includes both ends. The thread clearances are for layout.'
    presets = [(4, 100), (2, 100), (1, 100)]
    if slug != NUT:
        presets.insert(1, (4, 300))
    rows = [dimensions(slug, starts, length) for starts, length in presets]
    build(GROUP, slug, name, model, rows, options=options, seat=seat, specs=specifications,
          description=description, application=application, principle=principle, standard='T8',
          units=UNITS, notes=notes, keywords=common, **extra)
    if slug == DRIVE:
        folder = ROOT / 'lead-screws' / slug
        for path in (folder / 'variants').glob('*.sc'):
            seed_pose(path)
        for path in folder.rglob('*.sc'):
            verify_motion(path)


if __name__ == '__main__':
    for name in sys.argv[1:] or [NUT, SCREW, DRIVE]:
        generate(name)
