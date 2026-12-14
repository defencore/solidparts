"""Build a three-planet reduction from dimensions and a target speed ratio."""
import math
import tempfile
from pathlib import Path

from motion import compact_model, run, validate_size
from planetary import center, stage


def tooth_counts(module, target, sun_bore, planet_bore, requested_sun):
    """Minimize ratio error, then outside diameter, with a fixed three-pin carrier."""
    # The root diameter is m*(z-2.5). Keep at least one module radially
    # between the shaft hole and the tooth roots of each external gear.
    def fits(teeth, diameter):
        return diameter <= module * (teeth - 4.5) + 1e-9

    if requested_sun and not fits(requested_sun, sun_bore):
        raise ValueError('Sun bore is too large for this module and tooth count. '
                         'Reduce the bore or set sun teeth to 0 for automatic sizing.')
    best = None
    for sun in ([requested_sun] if requested_sun else range(18, 55)):
        if not fits(sun, sun_bore):
            continue
        for planet in range(18, 55):
            ring = sun + 2 * planet
            # The ring and sun must agree at all three equally spaced pins.
            # Neighboring planet tips must clear each other throughout a turn.
            if (ring + sun) % 3 or math.sqrt(3) * (sun + planet) / 2 <= planet + 2:
                continue
            if not fits(planet, planet_bore):
                continue
            error = round(abs(1 + ring / sun - target), 12)
            candidate = error, ring, sun, planet
            if best is None or candidate < best:
                best = candidate
    if best is None:
        raise ValueError('No three-planet set fits these bores. Increase the module, '
                         'reduce the bores or use automatic sun sizing.')
    _, ring, sun, planet = best
    return sun, planet, ring


def generate(item, values, output):
    if item != 'planetary-gear-set' or len(values) != 6:
        raise ValueError('Expected six planetary drive parameters.')
    limits = [('Module', .5, 5), ('Target ratio', 2.667, 8), ('Face width', 1, 80),
              ('Sun bore', 1, 100), ('Planet bore', 1, 100), ('Sun teeth', 0, 54)]
    for v, (label, low, high) in zip(values, limits, strict=True):
        if type(v) not in (float, int) or not low <= v <= high or v != round(v, 3):
            raise ValueError(f'{label} must be between {low} and {high} with up to three decimal places.')
    module, target, width, sun_bore, planet_bore, requested_sun = values
    if requested_sun and (requested_sun < 18 or requested_sun != int(requested_sun)):
        raise ValueError('Use 18–54 whole sun teeth or 0 for automatic sizing.')
    sun, planet, ring = tooth_counts(module, target, sun_bore, planet_bore, int(requested_sun))
    radius = module * (sun + planet) / 2
    diameter = module * (ring + 8.5)
    ratio = 1 + ring / sun
    design = stage(module, sun, ring, radius, width=width, sun_bore=sun_bore, planet_bore=planet_bore)
    design.add('inspect.measure')
    design.add('inspect.holes')
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / f'Planetary m{module:g} S{sun} P{planet} R{ring}.sc'
        solve, fit, measure, holes = run(design.steps, '--save', raw)[-4:]
        if solve['errors'] or solve['conflicts'] or fit['checked'] != 5 or fit['count']:
            raise ValueError('The planetary set did not pass the clearance check. Try a different sun count.')
        validate_size(measure, diameter, width, 5)
        for i, axis in enumerate([[0, 0, 0]] + [center(radius, j) for j in range(3)]):
            bore = planet_bore if i else sun_bore
            if not any(abs(h['diameter'] - bore) < .001 and math.dist(h['center'][:2], axis[:2]) < .001
                       for h in holes['holes']):
                raise ValueError('Could not verify all four shaft holes at these dimensions.')
        compact_model(raw, output)

    return {
        'options': {'Module': f'{module:g} mm', 'Ratio': f'{ratio:.10g}:1',
                    'Sun teeth': str(sun), 'Face width': f'{width:g} mm'},
        'specs': {'Target ratio': f'{target:g}:1', 'Input': 'Sun', 'Output': 'Carrier',
                  'Fixed member': 'Ring', 'Planets': '3', 'Planet teeth': str(planet),
                  'Ring teeth': str(ring), 'Pressure angle': '20°',
                  'Outside diameter': f'{diameter:.10g} mm', 'Material': 'Steel'},
        'seat': {'Sun bore': f'{sun_bore:g} mm', 'Planet bore': f'{planet_bore:g} mm',
                 'Planet pin circle': f'{2 * radius:.10g} mm', 'Pin spacing': '120°'},
    }
