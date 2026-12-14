"""Build a requested metric screw and its matching mount tools on demand."""
import json
from pathlib import Path
import subprocess
import tempfile

import cross_screws as cross
import hex_bolts as bolts
import iso_screws as iso
from thread_controls import settings
from screws import (
    BUTTON, CAP, CLI, CROWNS, DEFAULT, FLAT, HEADS, HEX, LABELS, LENGTHS, ROOT, THREADS,
    Script, check, dimensions as screw_dimensions, mm, save_model, seat, seat_dimensions, verify_seat,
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
    series = cross if item in cross.LABELS else iso if item in iso.LABELS else None
    standards = (series.LABELS[item][0],) if series else ('ISO 4014',) if item == bolts.BOLT else STANDARDS.get(item)
    if not standards or not isinstance(values, (list, tuple)) or len(values) != 4:
        raise ValueError('Choose a screw family, diameter, length, thread length and standard.')
    if any(type(v) not in (int, float) or not 0 <= v <= 125
           or round(v, 2) != v for v in values):
        raise ValueError('Enter nonnegative dimensions up to 125 mm with at most two decimal places.')
    d, length, thread, code = values
    lengths = series.LENGTHS if series else bolts.LENGTHS if item == bolts.BOLT else LENGTHS
    if d not in lengths:
        raise ValueError('Choose a supported thread size (' + ', '.join(f'M{i}' for i in lengths) + ').')
    if code not in range(len(standards)):
        raise ValueError('Choose a standard compatible with this head.')
    d = int(d)
    if length < lengths[d][0]:
        raise ValueError(f'M{d} length must be between {lengths[d][0]} and 125 mm.')
    standard = standards[int(code)]
    if item == bolts.BOLT:
        width, height, pitch, _ = bolts.SIZES[d]
        head = width, height, 0, 0
        shank = length
        specs, mounting = bolts.dimensions(d)
    elif series:
        head = series.HEADS[item][d]
        pitch = THREADS[d][0]
        if item in (iso.FLAT, cross.FLAT, cross.RAISED):
            offset = head[1]
        else:
            offset = iso.COLLARS[d][2] if item == iso.COLLAR else .05*d
        shank = round(length - offset, 2)
        specs, mounting = series.dimensions(item, d)
    else:
        head = head_for(item, d, standard)
        pitch = THREADS[d][0]
        shank = round(length - head[1], 2) if item == FLAT else length
        specs, mounting = screw_dimensions(item, d, head=head)

    # Pick the starting extent. The native controls keep it editable after opening.
    if thread:
        if not 2 * pitch <= thread <= shank:
            raise ValueError(f'Thread length must be between {2*pitch:g} and {shank:g} mm, or 0 for automatic.')
    elif series or standard in ('ISO 4017', 'DIN 933'):
        thread = shank
    else:
        extra = 6 if standard in ('ISO 4014', 'DIN 931', 'DIN 7991', 'DIN 7984') else 12
        reference = 2*d + extra
        if standard in ('ISO 4014', 'DIN 931') and shank <= reference:
            raise ValueError(f'{standard} M{d} needs a length over {reference} mm for a partial thread. '
                             'Choose a longer bolt or specify a shorter custom thread.')
        thread = min(shank, reference)
    # SolidCraft limits a modeled helical thread to 190 complete turns.
    if thread > 190 * pitch:
        raise ValueError(f'M{d} supports up to {190*pitch:g} mm of modeled thread. '
                         'Enter a shorter thread length or choose a larger diameter.')
    specs.update({'Standard': standard, 'Thread setting': 'Custom' if values[2] else 'Automatic'})
    options = {'Thread': f'M{d}', 'Length': mm(length), 'Thread length': mm(thread)}
    return head, thread, dict(options=options, specs=specs, seat=mounting)


def dimensions(style, d, length, code, kit, thread=0):
    head, extent, _ = configuration(style, [d, length, thread, code])
    width, height, key, depth = head
    shank = length - height if style == FLAT else length - .04*d
    values = dict(Nominal=mm(d), Length=mm(length),
                  **settings(length, extent if extent < shank else None),
                  HeadHeight=mm(height))
    if style == HEX:
        values.update(AcrossFlats=mm(width))
    else:
        values.update(HeadDiameter=mm(width), KeySize=mm(key), KeyDepth=mm(depth))
    if style == BUTTON:
        values.update(Crown=mm(CROWNS[d]))
    if kit:
        clearance, diameter, depth = seat_dimensions(style, d, head)
        values.update(Clearance=mm(clearance))
        if style == CAP:
            values.update(BoreDiameter=mm(diameter), BoreDepth=mm(depth))
        elif style == FLAT:
            values.update(SinkDiameter=mm(diameter))
    return values


def build(commands, path, *args):
    result = subprocess.run([CLI, 'run', '-', '--param-check', 'strict', '--save', path, *args],
                            input=commands, capture_output=True, text=True, timeout=90)
    if result.returncode:
        raise RuntimeError(f'SolidCraft failed to generate {path.name}: {result.stderr[:500]}')
    return json.loads(result.stdout)


def generate(item, values, output):
    """Generate [M diameter, length, thread length (0 auto), standard code]."""
    head, _, metadata = configuration(item, values)
    d, length = int(values[0]), values[1]
    series = cross if item in cross.LABELS else iso if item in iso.LABELS else None
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / f"{metadata['specs']['Standard']} M{d}x{length:g}.sc"
        cutter, kit = Path(tmp) / 'Seat.sc', Path(tmp) / 'Kit.sc'
        source = ROOT / item
        default = bolts.DEFAULT if item == bolts.BOLT else DEFAULT
        default_kit = source / 'kits' / f'm{default[0]}-{default[1]}.sc'
        row = f'Custom M{d} × {length:g}'
        for mode, target, template in [('model', path, source / 'model.sc'), ('kit', kit, default_kit)]:
            if item == bolts.BOLT:
                params = bolts.values(d, length, mode, values[2])
            elif series:
                params = series.screw_values(item, d, length)
                params.update(settings(length, values[2] or None))
                if mode == 'kit':
                    params.update(series.seat_values(item, d))
            else:
                params = dimensions(item, d, length, int(values[3]), mode == 'kit', values[2])
            script = Script()
            script.add('config.row', name=row, values=params, reply='short')
            script.add('config.activate', row=row, refuse_failures=True)
            report = build(script.to_json(), target, '--in', template)
            if item == bolts.BOLT:
                bolts.verify(report, d, length, mode)
            elif series:
                series.verify(report, item, d, length, mode=mode)
            elif mode == 'model':
                check(item, d, length, report, head=head)
            else:
                verify_seat(report, item, d, length, head=head)
        if series or item == bolts.BOLT:
            tool = Script()
            tool.add('parameters.change', changes={'ThroughDepth': mm(length)})
            report = build(tool.to_json(), cutter, '--in', source / 'seats' / f'm{d}.sc')
            if series:
                series.verify(report, item, d, length, mode='seat', through=length)
            else:
                bolts.verify(report, d, None, mode='seat', through=length)
        else:
            report = build(seat(item, d, kit=False, head=head, through=length), cutter)
            verify_seat(report, item, d, head=head, through=length)
        save_model(cutter, output.with_name('seat.sc'))
        save_model(kit, output.with_name('kit.sc'))
        save_model(path, output)
    return metadata
