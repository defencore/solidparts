"""Build a requested metric screw and its matching mount tools on demand."""
import json
from pathlib import Path
import subprocess
import tempfile

from screws import (
    BUTTON, CAP, CLI, FLAT, HEADS, HEX, LABELS, LENGTHS, THREADS, check, design,
    dimensions, mm, save_model, seat, verify_seat,
)

# Codes are positions in each tuple. Keep them stable for saved links.
STANDARDS = {
    CAP: (LABELS[CAP][1], 'DIN 912', 'DIN 7984'),
    BUTTON: (LABELS[BUTTON][1],),
    FLAT: (LABELS[FLAT][1], 'DIN 7991'),
    HEX: (LABELS[HEX][1], 'ISO 4014', 'DIN 933', 'DIN 931'),
}

# Head diameter, height, width across the socket, socket depth (mm).
DIN_7984 = {
    3: (5.5, 2, 2, 1.5), 4: (7, 2.8, 2.5, 2.3), 5: (8.5, 3.5, 3, 2.7),
    6: (10, 4, 4, 3), 8: (13, 5, 5, 3.8), 10: (16, 6, 7, 4.5),
}
DIN_7991 = {
    3: (6, 1.7, 2, 1.2), 4: (8, 2.3, 2.5, 1.8), 5: (10, 2.8, 3, 2.3),
    6: (12, 3.3, 4, 2.5), 8: (16, 4.4, 5, 3.5), 10: (20, 5.5, 6, 4.4),
}


def head_for(item, d, standard):
    if standard == 'DIN 7984':
        return DIN_7984[d]
    if standard == 'DIN 7991':
        return DIN_7991[d]
    if standard in ('DIN 931', 'DIN 933') and d == 10:
        return (17, 6.4, 0, 0)
    return HEADS[item][d]


def configuration(item, values):
    if item not in STANDARDS or not isinstance(values, (list, tuple)) or len(values) != 4:
        raise ValueError('Choose a screw family, diameter, length, thread length and standard.')
    if any(type(v) not in (int, float) or not 0 <= v <= 125
           or round(v, 2) != v for v in values):
        raise ValueError('Enter nonnegative dimensions up to 125 mm with at most two decimal places.')
    d, length, thread, code = values
    if d not in THREADS:
        raise ValueError('Choose M3, M4, M5, M6, M8 or M10.')
    if code not in range(len(STANDARDS[item])):
        raise ValueError('Choose a standard compatible with this head.')
    d = int(d)
    if length < LENGTHS[d][0]:
        raise ValueError(f'M{d} length must be between {LENGTHS[d][0]} and 125 mm.')
    standard = STANDARDS[item][int(code)]
    head = head_for(item, d, standard)
    shank = round(length - head[1], 2) if item == FLAT else length
    available = 'Length - HeadHeight' if item == FLAT else 'Length'
    pitch = THREADS[d][0]

    # The native feature takes an expression in mm. Automatic extents follow
    # Length when the file is edited, manual extents are independent.
    if thread:
        if not 2 * pitch <= thread <= shank:
            raise ValueError(f'Thread length must be between {2*pitch:g} and {shank:g} mm, or 0 for automatic.')
        expression = thread
    elif standard in ('ISO 4017', 'DIN 933'):
        thread, expression = shank, available
    else:
        extra = 6 if standard in ('ISO 4014', 'DIN 931', 'DIN 7991', 'DIN 7984') else 12
        reference = 2*d + extra
        if standard in ('ISO 4014', 'DIN 931') and shank <= reference:
            raise ValueError(f'{standard} M{d} needs a length over {reference} mm for a partial thread. '
                             'Choose a longer bolt or specify a shorter custom thread.')
        thread = min(shank, reference)
        expression = f'min({available}, 2 * Nominal + {extra} mm)'
    # SolidCraft limits a modeled helical thread to 190 complete turns.
    if thread > 190 * pitch:
        raise ValueError(f'M{d} supports up to {190*pitch:g} mm of modeled thread. '
                         'Enter a shorter thread length or choose a larger diameter.')
    specs, mounting = dimensions(item, d, head=head)
    specs.update({'Standard': standard, 'Thread setting': 'Custom' if values[2] else 'Automatic'})
    options = {'Thread': f'M{d}', 'Length': mm(length), 'Thread length': mm(thread)}
    return head, expression, dict(options=options, specs=specs, seat=mounting)


def build(commands, path, *args):
    result = subprocess.run([CLI, 'run', '-', '--param-check', 'strict', '--save', path, *args],
                            input=commands, capture_output=True, text=True, timeout=90)
    if result.returncode:
        raise RuntimeError(f'SolidCraft failed to generate {path.name}: {result.stderr[:500]}')
    return json.loads(result.stdout)


def generate(item, values, output):
    """Generate [M diameter, length, thread length (0 auto), standard code]."""
    head, extent, metadata = configuration(item, values)
    d, length = int(values[0]), values[1]
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / f"{metadata['specs']['Standard']} M{d}x{length:g}.sc"
        report = build(design(item, d, length, head=head, thread_length=extent), path)
        check(item, d, length, report, head=head)
        cutter, kit = Path(tmp) / 'Seat.sc', Path(tmp) / 'Kit.sc'
        report = build(seat(item, d, kit=False, head=head, through=length), cutter)
        verify_seat(report, item, d, head=head, through=length)
        report = build(seat(item, d, kit=True, head=head), kit, '--in', path)
        verify_seat(report, item, d, length, head=head)
        save_model(cutter, output.with_name('seat.sc'))
        save_model(kit, output.with_name('kit.sc'))
        save_model(path, output)
    return metadata
