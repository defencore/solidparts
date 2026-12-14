"""Build a single matched pair or two-stage reduction from a numeric recipe."""
from fractions import Fraction
import math
from pathlib import Path
import tempfile

import gear_trains as spur
import helical_drives as helical
from gear_trains import INPUT, OUTPUT, PINION, WHEEL, mm
from motion import compact_model, run


def _reduction(teeth, target, compound, min_output):
    """Select the nearest ratio without changing the specified input pinion."""
    requested = Fraction(str(target))
    if not compound:
        z = round(requested * teeth)
        if z > 96:
            raise ValueError('Output exceeds 96 teeth. Reduce the input teeth or target ratio.')
        return {INPUT: teeth, OUTPUT: z}, Fraction(z, teeth)

    # Retain the 2:1 first stage. Prefer the catalog's 20-tooth intermediate
    # pinion among equally close reductions, then the more compact design.
    choices = []
    for pinion in range(18, 41):
        wheel = round(requested * pinion / 2)
        if wheel > 96 or wheel < min_output:
            continue
        actual = Fraction(2 * wheel, pinion)
        choices.append((abs(actual - requested), abs(pinion - 20), pinion, wheel, actual))
    if not choices:
        raise ValueError('No intermediate pinion fits. Increase the module or reduce the output bore.')
    _, _, pinion, wheel, actual = min(choices)
    return {INPUT: teeth, WHEEL: 2 * teeth, PINION: pinion, OUTPUT: wheel}, actual


def _ratio(value):
    # A ratio in lowest terms preserves exact speeds for repeating decimals.
    if 10**8 % value.denominator:
        return f'{value.numerator}:{value.denominator}'
    return f'{float(value):.10g}:1'


def generate(item, values, output):
    """Write a validated native assembly and return its configuration data."""
    if item not in (spur.PAIR, spur.COMPOUND, *helical.FAMILIES):
        raise ValueError('Unknown gear pair.')
    if len(values) != 7 or not all(type(v) in (float, int) and -100 <= v <= 100
                                    and round(v, 3) == v for v in values):
        raise ValueError('Use numeric gear dimensions up to 100 with at most three decimal places.')
    module, target, width, d1, d2, teeth, angle = values
    compound = item == spur.COMPOUND
    twisted = item in helical.FAMILIES
    if not .5 <= module <= 5:
        raise ValueError('Use a module from 0.5 to 5 mm.')
    low, high = (2, 8) if compound else (1, 5)
    if not low <= target <= high:
        raise ValueError(f'Use a target ratio from {low}:1 to {high}:1.')
    if not 2 <= width <= 40:
        raise ValueError('Use a face width from 2 to 40 mm.')
    if not 18 <= teeth <= 40 or int(teeth) != teeth:
        raise ValueError('Choose a whole number of input teeth from 18 to 40.')
    if twisted and not 5 <= angle <= 35:
        raise ValueError('Use a helix angle from 5° to 35°.')
    if not twisted and angle != 0:
        raise ValueError('Straight teeth require a 0° helix angle.')
    teeth = int(teeth)
    # Leave at least one module of radial material below each tooth root.
    # Insert Gear also limits its built-in spur bore to 90% of the base circle.
    bore_factor = 1 if twisted else .9 * math.cos(math.radians(20))
    min_output = math.ceil(max(d2 / module + 4.5, d2 / (module * bore_factor)) - 1e-9)
    gears, actual = _reduction(teeth, target, compound, min_output)
    wheel = gears[OUTPUT]
    for label, bore, count in [('Input', d1, teeth), ('Output', d2, wheel)]:
        limit = min(100, (count - 4.5) * module, count * bore_factor * module)
        if not 1 <= bore <= limit + 1e-9:
            maximum = math.floor(limit * 1000 + 1e-9) / 1000
            raise ValueError(f'{label} bore must be between 1 mm and {mm(maximum)} for this gear.')

    options = {'Module': mm(module), 'Ratio': _ratio(actual), 'Face width': mm(width)}
    specs = {'Input teeth': str(teeth), 'Output teeth': str(wheel),
             'Target ratio': f'{target:.12g}:1',
             'Input pitch diameter': mm(teeth * module), 'Output pitch diameter': mm(wheel * module),
             'Pressure angle': '20°', 'Material': 'Steel',
             'Output rotation': 'Same as input' if compound else 'Opposite input'}
    if not options['Ratio'].endswith(':1'):
        specs['Reduction'] = f'{float(actual):.6g}:1'
    seat = {'Input bore': mm(d1), 'Output bore': mm(d2)}
    params = dict(FaceWidth=width, InputBore=d1, OutputBore=d2)
    if compound:
        params.update(FirstCenter=module*(teeth + gears[WHEEL])/2,
                      SecondCenter=module*(gears[PINION] + wheel)/2, MiddleBore=6*module, StageGap=2)
        seat.update({'Intermediate bore': mm(params['MiddleBore']),
                     'First center distance': mm(params['FirstCenter']),
                     'Second center distance': mm(params['SecondCenter']), 'Axial gap': '2 mm'})
        specs.update({'Intermediate wheel teeth': str(gears[WHEEL]),
                      'Intermediate pinion teeth': str(gears[PINION]),
                      'First stage': '2:1', 'Second stage': _ratio(actual / 2)})
    else:
        params['CenterDistance'] = module * (teeth + wheel) / 2
        seat['Center distance'] = mm(params['CenterDistance'])

    if twisted:
        rows = 2 if item == 'herringbone-gear-pair' else 1
        specs['Helix angle'] = f'{angle:g}°'
        if rows == 2:
            specs['Width per row'] = mm(width / 2)
        part = helical.build(module, wheel, width, (d1, d2), angle, rows, pinion=teeth)
        part.add('inspect.interference')
    else:
        part = spur.build(module, gears, params)
    part.add('inspect.measure')
    part.add('joint.list')
    with tempfile.TemporaryDirectory() as folder:
        raw = Path(folder) / f'{item}-z{teeth}-z{wheel}.sc'
        fit, measure, joints = run(part.steps, '--save', raw)[-3:]
        if (fit['count'] or fit['checked'] != len(gears) or set(gears) != {b['name'] for b in measure['bodies']}
                or any(not b['closed'] or b['volume_mm3'] <= 0 for b in measure['bodies'])
                or any(joints[k] for k in ('conflicts', 'errors', 'floating'))):
            raise ValueError('The gear pair could not be assembled. Check the dimensions.')
        output.parent.mkdir(parents=True, exist_ok=True)
        compact_model(raw, output)
    return {'options': options, 'specs': specs, 'seat': seat}
