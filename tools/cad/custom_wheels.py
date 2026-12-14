"""Generate a keyed spur wheel or a native Edit Gear helical component."""
import math
from pathlib import Path
import tempfile

import helical
from motion import compact_model, gear, run


def mm(number):
    return f'{number:.10g} mm'


def _spur(module, teeth, width, bore, specs, seat):
    # Preserve the catalog hub and keyseat when space permits. For small
    # wheels share the available annulus between the hub and the drilled web.
    root = module * (teeth - 2.5)
    extra = min(8, (root - bore) / 2)
    key_width = min(3, .75 * extra, .6 * bore)
    key_depth = .175 * extra
    changes = {'HubDiameter': 'Bore + ' + mm(extra),
               'KeyDepth': mm(key_depth), 'KeyWidth': mm(key_width),
               'EdgeBreak': mm(min(.35, .08 * extra))}
    # Retain the original six holes for all stock sizes. In tight spaces
    # distribute smaller windows halfway between the root and the hub.
    pitch = module * teeth
    if pitch < 30 or pitch / 4 - bore / 2 < 1:
        changes['ReliefCircle'] = '(PitchDiameter - 2.5 * Module + HubDiameter) / 2'
        changes['ReliefDiameter'] = '0.3 * (PitchDiameter - 2.5 * Module - HubDiameter)'
    steps = gear(teeth, module, bore, width).steps
    for step in steps:
        params = step['params']
        if step['command'] == 'parameters.add' and params['name'] in changes:
            params['expression'] = changes[params['name']]
        elif step['command'] == 'solid.chamfer':
            params['edges'][-1][1] = (bore + extra) / 2
    specs.update({'Hub diameter': mm(bore + extra), 'Overall height': mm(width + 4)})
    seat.update({'Keyseat width': mm(key_width), 'Keyseat depth': mm(key_depth),
                 'Keyseat direction': '+X'})
    return steps


def generate(item, values, output):
    spur = item == 'spur-gear'
    double = item == 'herringbone-gear'
    if not spur and item not in helical.FAMILIES:
        raise ValueError('Unknown gear type.')
    if len(values) != (4 if spur else 6):
        raise ValueError('Missing gear dimensions.')
    module, teeth, width, bore = values[:4]
    limits = [('Module', .5, 5), ('Teeth', 18, 96), ('Face width', 2, 40), ('Bore', 4 if spur else 1, 100)]
    if not spur:
        limits.extend([('Helix angle', 5, 35), ('Hand', 0, 1)])
    for v, (label, low, high) in zip(values, limits, strict=True):
        if type(v) not in (float, int) or not low <= v <= high or v != round(v, 3):
            raise ValueError(f'{label} must be between {low} and {high} with up to three decimal places.')
    if teeth != int(teeth):
        raise ValueError('Use a whole number of teeth.')
    teeth = int(teeth)
    # A keyed hub needs clearance for its web. A plain shaft hole must
    # remain inside the bore envelope enforced by SolidCraft Insert Gear.
    limit = (module * (teeth - 2.5) - max(2 * module, 3.5) if spur else
             module * min(teeth - 4.5, .9 * teeth * math.cos(math.radians(20))))
    if bore > limit + 1e-9:
        raise ValueError(f'Use a bore up to {mm(math.floor(1000 * limit + 1e-9) / 1000)} '
                         'or increase the module or tooth count.')

    options = {'Module': mm(module), 'Teeth': str(teeth), 'Face width': mm(width), 'Bore': mm(bore)}
    specs = {'Pitch diameter': mm(module * teeth), 'Tip diameter': mm(module * (teeth + 2)),
             'Pressure angle': '20°', 'Material': 'Steel'}
    seat = {'Shaft diameter': mm(bore)}
    name = item.replace('-', ' ').capitalize()
    if spur:
        steps = _spur(module, teeth, width, bore, specs, seat)
    else:
        angle, hand = values[4:]
        if hand not in (0, 1):
            raise ValueError('Choose a right or left hand.')
        options['Starting hand' if double else 'Hand'] = 'Left' if hand else 'Right'
        specs['Helix angle'] = f'{angle:g}°'
        seat['Bore type'] = 'Plain'
        if double:
            seat['Midplane from base'] = mm(width / 2)
        steps = helical.build(name, dict(module=module, teeth=teeth, pressure_angle=20,
            face_width=width, bore_diameter=bore, helix_angle=-angle if hand else angle,
            double_helical=double, flank_points=helical.FLANK_POINTS, backlash=module * .02))

    # At high tooth counts the root lies outside the base circle. The
    # generated flank has one fewer vertex per side in that case.
    if 1 - 2.5 / teeth >= math.cos(math.radians(20)):
        for step in steps:
            if step['command'] == 'sketch.constraint.fix' and step['params']['sketch'] == 'Sketch1':
                del step['params']['entities'][-2 * teeth:]
    steps.append({'command': 'inspect.measure', 'params': {}})
    steps.append({'command': 'model.faces', 'params': {'body': 'Pinion' if spur else 'Wheel'}})
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / f'{name} Z{teeth}.sc'
        report, faces = run(steps, '--save', raw)[-2:]
        body, = report['bodies']
        if (not body['closed'] or body['volume_mm3'] <= 0 or body['material'] != 'Steel' or
                abs(body['bbox']['max'][2] - width - (4 if spur else 0)) > .001):
            raise ValueError('Could not confirm the wheel dimensions. Try a different face width.')
        cylinders = [f['cylinder'] for f in faces['faces'] if 'cylinder' in f]
        if not any(abs(2*c['radius'] - bore) < .001 and abs(c['axis'][2]) > .999 and
                   math.hypot(*c['origin'][:2]) < .001 for c in cylinders):
            raise ValueError('Could not verify the shaft seat. Check the bore diameter.')
        output.parent.mkdir(parents=True, exist_ok=True)
        compact_model(raw, output)
    return {'options': options, 'specs': specs, 'seat': seat}
