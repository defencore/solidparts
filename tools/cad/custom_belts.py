"""Build a native belt drive for one user configuration."""
import math
from pathlib import Path
import subprocess
import tempfile

from belt_drives import FLAT, VEE, TIMING, design, length, record, spacing, verify_teeth
from motion import compact_model, run


def dimension(value, label, low, high):
    if type(value) not in (int, float) or not low <= value <= high:
        raise ValueError(f'{label} must be between {low} and {high}.')
    if value != round(value, 3):
        raise ValueError(f'Use at most three decimal places for {label.lower()}.')


def dimensions(item, values):
    if item not in (FLAT, VEE, TIMING) or not isinstance(values, (list, tuple)) or len(values) != 4:
        raise ValueError('Choose a belt drive and enter all four dimensions.')
    size, target, width, span = values
    dimension(target, 'Speed ratio', 1, 3)
    dimension(width, 'Belt width (mm)', 8, 40)
    if item == TIMING:
        dimension(size, 'Pitch (mm)', 5, 12)
        dimension(span, 'Belt teeth', 40, 100)
        # The opposite pitch stations both need a tooth centered on a groove.
        if span % 2:
            raise ValueError('Choose an even number of belt teeth to align both pulleys.')
        teeth = int(span)
        ratio = math.floor(target*16 + .5) / 16
        small = size*16 / math.tau
        large = small*ratio
        # Leave one mm between the outside surfaces of the two flanges.
        minimum = length(small, large, small + large + .28*size + .6 + 1)
        required = 2*math.ceil(minimum / (2*size))
        if teeth < required:
            raise ValueError(f'Use at least {required} belt teeth for this pulley pair.')
        center = spacing(small, large, teeth*size)
        return size, ratio, width, center, teeth

    dimension(size, 'Input diameter (mm)', 40, 100)
    dimension(span, 'Center distance (mm)', 60, 600)
    minimum = size*(1 + target)/2 + 5
    if span < minimum - 1e-9:
        required = math.ceil(minimum*1000 - 1e-8)/1000
        raise ValueError(f'Increase center distance to at least {required:g} mm to clear both pulleys.')
    return size, target, width, span, 0


def generate(item, values, output):
    size, ratio, width, center, teeth = dimensions(item, values)
    part = design(item, size, ratio, width, center, teeth)
    part.add('inspect.measure')
    part.add('joint.list')
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp)/(item.replace('-', ' ').capitalize() + '.sc')
        try:
            fit, report, joints = run(part.steps, '--save', raw)[-3:]
            bodies = {b['name']: b for b in report['bodies']}
            if (len(bodies) != 3 + teeth or fit['checked'] != len(bodies) or fit['count'] or
                    any(not b['closed'] or b['volume_mm3'] <= 0 for b in bodies.values()) or
                    not math.isclose(joints['links'][0]['ratio'], 1/ratio)):
                raise ValueError('Unable to verify the pulley solids and drive ratio.')
            if teeth:
                small = size*16 / math.tau
                verify_teeth(bodies, small, small*ratio, center, size, teeth)
        except (AssertionError, subprocess.CalledProcessError) as error:
            raise ValueError('The belt and pulley fit could not be verified. Try different dimensions.') from error
        compact_model(raw, output)

    _, data = record(item, size, ratio, width, center, teeth)
    if teeth:
        data['specs']['Target ratio'] = f'{values[1]:g}:1'
    else:
        data['specs']['Output diameter'] = f'{size*ratio:.9g} mm'
    return {group: {key: str(value) for key, value in fields.items()}
            for group, fields in data.items()}
