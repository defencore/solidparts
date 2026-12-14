"""Native, editable individual gears made from the catalog's design scripts."""
import math
from pathlib import Path
import subprocess
import tempfile

import bevel
import racks
import ring_gears
import sectors
from custom_remaining import dimension, mm
from motion import compact_model, run


def straight_bevel(module, count, width, bore):
    teeth = dimension('Teeth', count, 20, 25, 1)
    dimension('Face width (mm)', width, 2*module, 4.5*module)
    dimension('Shaft bore (mm)', bore, 1, 10*module)
    gear = bevel.gear(module, teeth, width, bore, False)
    end = module * (teeth/2 + 1.5/math.sqrt(2) + 2)
    options = {'Teeth': str(teeth)}
    specs = {'Pitch diameter': mm(module*teeth), 'Pitch angle': '45°'}
    seat = {'Shaft diameter': mm(bore), 'Hub diameter': mm(bore + 4*module),
            'Hub extension': mm(2*module), 'Apex to hub end': mm(end)}
    return gear, options, specs, seat, end, [bore, bore+4*module]


def internal(module, count, width, hole):
    teeth = dimension('Teeth', count, 40, 96, 1)
    dimension('Mounting hole diameter (mm)', hole, .5, 4*module)
    gear = ring_gears.design(module, teeth, width, hole, False)
    options = {'Teeth': str(teeth)}
    specs = {'Pitch diameter': mm(module*teeth), 'Tip diameter': mm(module*(teeth-2)),
             'Root diameter': mm(module*(teeth+2.5)), 'Outside diameter': mm(module*(teeth+14.5))}
    seat = {'Mounting holes': '6 × Ø' + mm(hole), 'Bolt circle': mm(module*(teeth+8.5))}
    return gear, options, specs, seat, width, [module*(teeth+14.5)] + [hole]*6


def rack(module, count, width, hole):
    teeth = dimension('Rack teeth', count, 12, 100, 2)
    dimension('Mounting hole diameter (mm)', hole, .5, 3*module)
    gear = racks.design(module, teeth, 0)
    # Keep the original chamfer's reference picks when changing the height.
    gear.add('parameters.change', changes={'FaceWidth': mm(width), 'MountBore': mm(hole)})
    pitch = math.pi*module
    options = {'Rack teeth': str(teeth)}
    specs = {'Rack length': mm(teeth*pitch), 'Tooth pitch': mm(pitch), 'Rack height': mm(7.25*module)}
    seat = {'Mounting holes': '4 × Ø' + mm(hole), 'Hole spacing': mm((teeth-4)*pitch/3),
            'End offset': mm(2*pitch)}
    return gear, options, specs, seat, width, [hole]*4


def sector(module, count, width, bore, angle):
    teeth = dimension('Full wheel teeth', count, 24, 80, 4)
    arc = dimension('Sector angle (°)', angle, 90, 180, 90)
    root = module*(teeth-2.5)
    if root < 13:
        raise ValueError('The sector needs more room for the hub. Increase the module or tooth count.')
    dimension('Shaft bore (mm)', bore, 1, min(100, root-12))
    gear = sectors.sector(module, teeth, arc)
    hub = bore + 8
    height = width + 4
    # Leave clearance to the radial ends of the sector as well as the roots.
    # The nearest opening lies 20 degrees from the end of the segment.
    circle = (root+hub)/2
    opening = min((root-hub)/4, .3*circle)
    custom = {'Bore': mm(bore), 'FaceWidth': mm(width)}
    if opening < (root-hub)/4:
        custom['WindowDiameter'] = 'BoltCircle * 0.3'
    for step in gear.steps:
        params = step['params']
        if step['command'] == 'parameters.add' and params['name'] in custom:
            params['expression'] = custom[params['name']]
        elif step['command'] == 'sketch.constraint.fix' and params.get('sketch') == 'Sketch1':
            # The stock spur outline has one extra point per flank only when
            # the root lies inside the base circle.
            extra = 1 - 2.5/teeth < math.cos(math.radians(20))
            params['entities'] = [f'p{i+1}' for i in range(2*teeth*(10 + extra))]
        elif step['command'] == 'solid.chamfer' and params['name'] == 'Shaft lead-ins':
            params['edges'] = [[0, bore/2, 0], [0, bore/2, height], [0, hub/2, height]]
    options = {'Full wheel teeth': str(teeth), 'Sector angle': f'{arc}°'}
    specs = {'Sector teeth': str(teeth*arc//360), 'Pitch diameter': mm(module*teeth),
             'Tip radius': mm(module*(teeth+2)/2)}
    seat = {'Shaft diameter': mm(bore), 'Hub diameter': mm(hub), 'Overall height': mm(height)}
    return gear, options, specs, seat, height, [bore, hub] + [opening]*(arc//45)


def generate(item, values, output):
    builders = {'bevel-gear': (straight_bevel, 'Bevel gear'), 'internal-gear': (internal, 'Ring'),
                'gear-rack': (rack, 'Rack'), 'sector-gear': (sector, 'Sector')}
    if item not in builders:
        raise ValueError('Unknown gear type.')
    if (not isinstance(values, (tuple, list)) or len(values) != (5 if item == 'sector-gear' else 4)
            or any(type(v) not in (int, float) or not 0 < v <= 180 for v in values)):
        raise ValueError('Enter a positive number for each dimension.')
    module = dimension('Module (mm)', values[0], .5, 5)
    width = dimension('Face width (mm)', values[2], max(1, module), 60)
    build, name = builders[item]
    gear, options, specs, seat, end, expected = build(*values)
    gear.add('inspect.measure')
    # Chamfered bores on a conical face can be classified as blind. Check
    # the actual wall diameters including the hub or rim instead.
    gear.add('model.faces', body=name)
    with tempfile.TemporaryDirectory() as folder:
        raw = Path(folder) / (item + '.sc')
        try:
            measure, faces = run(gear.steps, '--save', raw)[-2:]
        except (AssertionError, subprocess.CalledProcessError) as error:
            raise ValueError('This gear could not be built. Check its width and hole dimensions.') from error
        bodies = measure['bodies']
        if (len(bodies) != 1 or not bodies[0]['closed'] or bodies[0]['volume_mm3'] <= 0 or
                abs(bodies[0]['bbox']['max'][2] - end) > .001):
            raise ValueError('The gear did not produce a closed solid at these dimensions.')
        walls = sorted(2*f['cylinder']['radius'] for f in faces['faces'] if 'cylinder' in f)
        if len(walls) != len(expected) or any(abs(a-b) > .001 for a, b in zip(walls, sorted(expected))):
            raise ValueError('The selected holes do not fit the available material.')
        output.parent.mkdir(parents=True, exist_ok=True)
        compact_model(raw, output)
    return {'options': {'Module': mm(module), **options, 'Face width': mm(width)},
            'specs': {**specs, 'Pressure angle': '20°', 'Material': 'Steel'}, 'seat': seat}
