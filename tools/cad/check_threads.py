"""Exercise the thread switches in the actual distributed .sc files with SolidCraft."""
from math import isclose

from motion import Part, run
from screws import ROOT


def metric(style, neck):
    # ISO 4014 needs a longer M6 starting size to leave a smooth grip.
    length = 30 if style == 'hex-bolt' else 20
    kit = ROOT / style / f'kits/m6-{length}.sc'
    part = Part()
    for change in [dict(FullThread='0', ThreadLength='12 mm'), dict(FullThread='1'),
                   dict(Length='35 mm'), dict(FullThread='0'), dict(Length='10 mm')]:
        part.add('parameters.change', changes=change)
        part.add('model.threads')
    results = run(part.steps, '--in', kit)
    for change in results[::2]:
        assert not change['errors'], change
    for result, expected in zip(results[1::2], [12, length-neck, 35-neck, 12, 10-neck], strict=True):
        thread, = result['threads']
        assert thread['designation'] == 'M6'
        assert isclose(thread['end'] - thread['start'], expected, abs_tol=.001), (style, thread, expected)
    print(style, 'passed', flush=True)


def plastic(style):
    # The plastic profile is a swept solid. Compare the rebuilt volumes and
    # confirm that the hidden pilot cutter remains an independent closed solid.
    kit = ROOT.parent / 'self-tapping' / style / 'kits/d3-10.sc'
    part = Part()
    part.add('config.activate', row='Ø4 × 16 mm · 85% pilot', refuse_failures=True)
    part.add('config.table')
    part.add('inspect.measure')
    for change in [dict(FullThread='0', ThreadLength='9 mm'), dict(FullThread='1'),
                   dict(FullThread='0', Length='20 mm', Grip='1.8 mm', PilotDiameter='3.3 mm')]:
        part.add('parameters.change', changes=change)
        part.add('inspect.measure')
    results = run(part.steps, '--in', kit)
    assert results[1]['matches']
    for change in results[3::2]:
        assert not change['errors'], change
    volumes = []
    for result in results[2::2]:
        assert len(result['bodies']) == 2 and all(b['closed'] for b in result['bodies'])
        volumes.append(result['bodies'][0]['volume_mm3'])
    initial, partial, restored, extended = volumes
    assert partial < initial and isclose(restored, initial, abs_tol=.0001) and extended > partial
    print(style, 'passed', flush=True)


if __name__ == '__main__':
    for name, offset in [('socket-head-cap', .24), ('button-head', .24), ('hex-head', .24),
                         ('countersunk', 3.72), ('slotted-countersunk', 3.3),
                         ('slotted-pan-head', .3), ('slotted-cheese-head', .3), ('flanged-button-head', .5),
                         ('cross-pan-head', .3), ('cross-countersunk', 3.3),
                         ('cross-raised-countersunk', 3.3), ('hex-bolt', .24)]:
        metric(name, offset)
    for name in ['plastic-pan-head', 'plastic-washer-head']:
        plastic(name)
