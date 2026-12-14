"""Build a closed single- or double-row roller chain for a requested ratio."""
import math
import subprocess
import tempfile
from pathlib import Path

from chain_drives import FAMILIES, INPUT, build, layout, mm, radius
from motion import compact_model, run


def wraps(teeth, count):
    """Find whole wrap chords that meet both straight runs near a tangent."""
    small, large = radius(INPUT), radius(teeth)
    candidates = []
    for a in range(3, INPUT // 2 + 1):
        alpha = math.pi * (1 - a / INPUT)
        for b in range(teeth // 2, math.ceil(.8 * teeth)):
            if (count - a - b) % 2:
                continue
            straight = (count - a - b) // 2
            beta = math.pi * b / teeth
            dy = large * math.sin(beta) - small * math.sin(alpha)
            if abs(dy) >= straight:
                continue
            tilt = math.asin(dy / straight)
            spacing = straight * math.cos(tilt) + small * math.cos(alpha) - large * math.cos(beta)
            # Allow for both tooth tips (0.22 pitch per side) plus clearance.
            if spacing < small + large + .6:
                continue
            # The last engaged pin may differ from the ideal tangent point
            # by at most half a tooth pitch on either sprocket.
            normal = math.pi / 2 + tilt
            error = max(abs(alpha - normal) * INPUT, abs(beta - normal) * teeth)
            if error <= math.pi:
                candidates.append((error, a, b))
    return min(candidates)[1:] if candidates else None


def configure(item, values):
    if item not in FAMILIES or not isinstance(values, (list, tuple)) or len(values) != 5:
        raise ValueError('Choose a roller chain drive and five dimensions.')
    for value, (name, low, high) in zip(values, [
        ('Pitch', 6, 25.4), ('Target ratio', 1, 3), ('Links', 36, 64),
        ('Input bore', 1, 60), ('Output bore', 1, 60),
    ]):
        if type(value) not in (int, float) or not low <= value <= high or round(value, 3) != value:
            raise ValueError(f'{name} must be between {low} and {high} with up to three decimal places.')
    pitch, ratio, count, ib, ob = values
    if count % 2:
        raise ValueError('Use an even link count so the inner and outer links alternate.')
    count = int(count)
    duplex = FAMILIES[item]
    # Start at the target ratio. Short loops can rule out the largest wheels.
    for teeth in sorted(range(INPUT, 3 * INPUT + 1), key=lambda z: abs(z - ratio * INPUT)):
        contacts = wraps(teeth, count)
        if contacts:
            break
    else:
        raise ValueError('Increase the link count to clear both sprockets.')
    for label, size, z in [('Input', ib, INPUT), ('Output', ob, teeth)]:
        limit = 2 * (radius(z) - 1) * pitch
        if size > limit:
            raise ValueError(f'{label} bore must be at most {mm(math.floor(limit * 1000) / 1000)} '
                             'for this pitch and sprocket size.')
    distance = layout(teeth, count, contacts)[0] * pitch
    divisor = math.gcd(teeth, INPUT)
    # Prefer a familiar decimal when exact. Repeating reductions use the
    # tooth fraction so the speed calculation loses no precision.
    actual = f'{teeth / INPUT:g}:1' if teeth % 3 == 0 else f'{teeth // divisor}:{INPUT // divisor}'
    record = {
        'options': {'Pitch': mm(pitch), 'Ratio': actual, 'Links': str(count)},
        'specs': {
            'Target ratio': f'{ratio:g}:1', 'Input teeth': str(INPUT), 'Output teeth': str(teeth),
            'Center distance': mm(distance), 'Input pitch diameter': mm(2 * radius(INPUT) * pitch),
            'Output pitch diameter': mm(2 * radius(teeth) * pitch), 'Chain length': mm(count * pitch),
            'Roller diameter': mm(.6 * pitch), 'Inside width': mm(.5 * pitch),
            'Input wrap links': str(contacts[0]), 'Output wrap links': str(contacts[1]),
            'Output rotation': 'Same as input', 'Material': 'Steel',
        },
        'seat': {
            'Input bore': mm(ib), 'Output bore': mm(ob), 'Sprocket width': mm(.42 * pitch),
            'Hub width': mm((1.765 if duplex else .94) * pitch),
        },
    }
    if not actual.endswith(':1'):
        record['specs']['Reduction'] = f'{teeth / INPUT:.6g}:1'
    if duplex:
        record['seat']['Row pitch'] = mm(.825 * pitch)
    part = build(pitch, teeth, count, duplex, wraps=contacts, bores=(ib, ob))
    return part, record


def generate(item, values, output):
    part, record = configure(item, values)
    part.add('inspect.measure')
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / 'Chain drive.sc'
        try:
            fit, measure = run(part.steps, '--save', raw)[-2:]
        except (AssertionError, subprocess.CalledProcessError) as error:
            raise ValueError('Unable to verify chain clearance. Try a different link count.') from error
        count = int(record['options']['Links'])
        expected = count + 2 + (count // 2 if FAMILIES[item] else 0)
        if (fit['checked'] != expected or fit['count'] or len(measure['bodies']) != expected or
                any(not b['closed'] or b['volume_mm3'] <= 0 for b in measure['bodies'])):
            raise ValueError('Unable to verify chain clearance. Try a different link count.')
        compact_model(raw, output)
    return record
