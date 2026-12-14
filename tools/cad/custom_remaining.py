"""On-demand SolidCraft drives using the same design scripts as the catalog."""
from functools import partial
import math
from pathlib import Path
import subprocess
import tempfile

import bevel
import cone_drives
import hypoid
import racks
import ring_gears
import worm_drives
from motion import compact_model, run


def mm(value):
    return f'{round(value, 6):.10g} mm'


def dimension(label, value, low, high, step=None):
    if not low <= value <= high:
        raise ValueError(f'{label} must be between {low:g} and {high:g}.')
    if step and value % step:
        rule = 'a whole number' if step == 1 else f'a multiple of {step}'
        raise ValueError(f'{label} must be {rule}.')
    if not step and round(value, 3) != value:
        raise ValueError(f'{label} supports up to three decimal places.')
    return int(value) if step else value


def reduction(target, actual):
    return {'Ratio': f'{actual:g}:1'}, {'Target ratio': f'{target:.10g}:1'}


def cone(item, module, target, width, driver, driven):
    if not 1.5 <= target <= 2:
        raise ValueError('Target ratio must be between 1.5 and 2.')
    dimension('Face width (mm)', width, 2*module, 4.5*module)
    dimension('Input bore (mm)', driver, 1, 7*module)
    dimension('Output bore (mm)', driven, 1, 12*module)
    pinion = 16
    wheel = math.floor(pinion * target + .5)
    options, specs = reduction(target, wheel / pinion)
    options['Face width'] = mm(width)
    specs.update({'Input teeth': str(pinion), 'Output teeth': str(wheel),
                  'Shaft angle': '90°', 'Material': 'Steel'})
    seat = {'Input bore': mm(driver), 'Output bore': mm(driven), 'Hub extension': mm(2*module)}
    if item == 'hypoid-gear-pair':
        pair = hypoid.build(module, wheel, width/module)
        offset, first, second = hypoid.design(wheel)
        specs.update({'Shaft offset': mm(offset*module), 'Module basis': 'Mean normal'})
        for name, profile in [('Input', first), ('Output', second)]:
            specs[name + ' pitch diameter'] = mm(2*profile[0]*module)
            specs[name + ' spiral angle'] = f'{math.degrees(math.atan(profile[3])):.2f}°'
    else:
        spiral = cone_drives.FAMILIES[item]
        pair = cone_drives.build(module, pinion, wheel, width, spiral)
        angle = math.degrees(math.atan(pinion / wheel))
        specs.update({'Input pitch diameter': mm(pinion*module), 'Output pitch diameter': mm(wheel*module),
                      'Input pitch angle': f'{angle:.2f}°', 'Output pitch angle': f'{90-angle:.2f}°',
                      'Spiral angle': f'{spiral}°', 'Pressure angle': '20°'})
        seat['Outer cone distance'] = mm(module * math.hypot(pinion, wheel)/2)
    # The turning profiles reference named dimensions. Set the independent
    # bores before creating them so the original expressions remain editable.
    for step in pair.steps:
        if step['command'] == 'parameters.add':
            params = step['params']
            if params['name'] in ('DriverBore', 'DrivenBore'):
                params['expression'] = mm(driver if params['name'] == 'DriverBore' else driven)
    return pair, options, specs, seat


def miter(module, count, width, bore):
    teeth = dimension('Tooth count', count, 20, 25, 1)
    dimension('Face width (mm)', width, 2*module, 4.5*module)
    dimension('Shaft diameter (mm)', bore, 1, 10*module)
    pair = bevel.gear(module, teeth, width, bore, True)
    options = {'Teeth': str(teeth), 'Face width': mm(width)}
    specs = {'Ratio': '1:1', 'Shaft angle': '90°', 'Pitch angle': '45°', 'Pressure angle': '20°',
             'Pitch diameter': mm(teeth * module), 'Material': 'Steel'}
    seat = {'Shaft diameter': mm(bore), 'Hub diameter': mm(bore + 4*module),
            'Hub extension': mm(2*module), 'Apex to hub end': mm(module * (teeth/2 + 1.5/math.sqrt(2) + 2))}
    return pair, options, specs, seat


def worm(module, target, bore):
    if not 10 <= target <= 40:
        raise ValueError('Target ratio must be between 10 and 40.')
    # A wheel gap faces -Y. This indexing requires a multiple of four teeth.
    # Prefer one start when both one and two can realize the same reduction.
    candidates = [(z, s) for s in (1, 2) for z in range(20, 41, 4)]
    teeth, starts = min(candidates, key=lambda pair: abs(pair[0]/pair[1] - target))
    dimension('Wheel bore (mm)', bore, 1, min((teeth-7)*module, 100))
    pair = worm_drives.build(module, teeth, starts, bore)
    options, specs = reduction(target, teeth / starts)
    options['Wheel bore'] = mm(bore)
    q = worm_drives.Q
    specs.update({'Worm starts': str(starts), 'Wheel teeth': str(teeth),
                  'Center distance': mm((teeth+q)*module/2), 'Worm pitch diameter': mm(q*module),
                  'Wheel pitch diameter': mm(teeth*module), 'Face width': mm(worm_drives.WIDTH*module),
                  'Worm lead': mm(math.pi * module * starts), 'Lead angle': f'{math.degrees(math.atan(starts/q)):.3f}°',
                  'Hand': 'Right', 'Shaft angle': '90°', 'Material': 'Steel and bearing bronze'})
    seat = {'Hub extension': mm(2*module), 'Worm journal': mm(5*module), 'Journal length': mm(4*module),
            'Overall shaft length': mm(((worm_drives.PITCHES+1)*math.pi + 8)*module)}
    return pair, options, specs, seat


def internal(module, target, width, bore):
    if not 2 <= target <= 4:
        raise ValueError('Target ratio must be between 2 and 4.')
    dimension('Face width (mm)', width, max(1, module), 60)
    dimension('Pinion bore (mm)', bore, 1, 14*module)
    pinion = ring_gears.PINION
    teeth = math.floor(target * pinion + .5)
    hole = 3.3*module
    pair = ring_gears.design(module, teeth, width, hole, True)
    # Apply after the chamfers have picked their reference edges.
    pair.add('parameters.change', name='Bore', expression=mm(bore))
    options, specs = reduction(target, teeth / pinion)
    options.update({'Ring teeth': str(teeth), 'Face width': mm(width)})
    specs.update({'Pinion teeth': str(pinion), 'Center distance': mm(module*(teeth-pinion)/2),
                  'Pinion pitch diameter': mm(module * pinion), 'Ring pitch diameter': mm(module*teeth),
                  'Rotation': 'Same direction', 'Pressure angle': '20°',
                  'Outside diameter': mm(module*(teeth + 14.5)), 'Material': 'Steel ring and bronze pinion'})
    seat = {'Pinion bore': mm(bore), 'Mounting holes': '6 × Ø' + mm(hole),
            'Bolt circle': mm((teeth + 8.5)*module)}
    return pair, options, specs, seat


def rack(module, pinion, width, rack_teeth):
    teeth = dimension('Pinion teeth', pinion, 20, 32, 4)
    count = dimension('Rack teeth', rack_teeth, 20, 80, 2)
    dimension('Face width (mm)', width, max(1, module), 60)
    pair = racks.design(module, count, teeth)
    pair.add('parameters.change', name='FaceWidth', expression=mm(width))
    pitch = math.pi*module
    options = {'Pinion teeth': str(teeth), 'Face width': mm(width)}
    specs = {'Rack teeth': str(count), 'Pitch diameter': mm(teeth*module), 'Travel per turn': mm(teeth*pitch),
             'Rack length': mm(count*pitch), 'Tooth pitch': mm(pitch), 'Pressure angle': '20°',
             'Rack height': mm(7.25*module), 'Material': 'Steel and bronze'}
    seat = {'Shaft diameter': mm(5*module), 'Axis to pitch line': mm(teeth*module/2),
            'Mounting holes': '4 × Ø' + mm(2.2*module), 'Hole spacing': mm((count-4)*pitch/3),
            'End offset': mm(2*pitch)}
    return pair, options, specs, seat


def generate(item, values, output):
    builders = {'miter-gear-pair': (miter, 4), 'worm-gear-drive': (worm, 3),
                'internal-gear-pair': (internal, 4), 'rack-and-pinion': (rack, 4)}
    if item in cone_drives.FAMILIES or item == 'hypoid-gear-pair':
        builder, n = partial(cone, item), 5
    elif item in builders:
        builder, n = builders[item]
    else:
        raise ValueError('Unknown drive type.')
    if (not isinstance(values, (tuple, list)) or len(values) != n or
            any(type(v) not in (int, float) or not 0 < v <= 100 for v in values)):
        raise ValueError('Enter a positive number for each dimension.')
    module = dimension('Module (mm)', values[0], .5, 5)
    pair, options, specs, seat = builder(*values)
    # Inspect the final dimensions, after any post-construction changes.
    pair.steps = [step for step in pair.steps if step['command'] != 'inspect.interference']
    linked = builder in (rack, internal, worm)
    if linked:
        pair.add('joint.list')
    pair.add('inspect.interference')
    pair.add('inspect.measure')
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / (item + '.sc')
        try:
            results = run(pair.steps, '--save', path)
        except (AssertionError, subprocess.CalledProcessError) as error:
            raise ValueError('This set could not be built. Check shaft clearances and face width.') from error
        if linked:
            joints = results[-3]
            if len(joints['links']) != 1 or any(joints[k] for k in ('errors', 'conflicts', 'floating')):
                raise ValueError('The selected dimensions prevent the drive from solving its motion link.')
        fit, report = results[-2:]
        bodies = report['bodies']
        if (fit['checked'] != 2 or fit['count'] or len(bodies) != 2 or
                not all(b['closed'] and b['volume_mm3'] > 0 for b in bodies)):
            raise ValueError('These dimensions do not produce two closed, non-intersecting solids.')
        output.parent.mkdir(parents=True, exist_ok=True)
        compact_model(path, output)
    return {'options': {'Module': mm(module), **options}, 'specs': specs, 'seat': seat}
