"""Shared native thread controls for metric and plastic screws and their kits."""
from screws import mm


def settings(length, partial=None):
    # Keep a useful partial length even when the row starts fully threaded.
    return dict(FullThread='1' if partial is None else '0',
                ThreadLength=mm(length / 2 if partial is None else partial))


def install(doc, shank, *, plastic=False):
    """Drive the feature from the selected row, retaining an independent numeric input."""
    table = doc['configs']
    active = next(row for row in table['rows'] if row['name'] == table['active'])
    values = dict(zip((c['param'] for c in table['columns']), active['cells'], strict=True))
    params = {p['name']: p for p in doc['params']}
    for key in ('FullThread', 'ThreadLength', 'ThreadExtent'):
        params.pop(key, None)
    # The feature must stay on the cylindrical face, even after shortening Length.
    minimum = '2 * Pitch' if plastic else '0 mm'
    extent = f'min({shank}, if(FullThread, {shank}, max({minimum}, ThreadLength)))'
    fields = [
        dict(name='FullThread', unit='', model=False, expr=values['FullThread'],
             comment='1 = thread to the head. 0 = use ThreadLength from the tip.'),
        dict(name='ThreadLength', unit='mm', model=False, expr=values['ThreadLength'],
             comment='Set FullThread to 0 to use this length from the tip in mm.' +
                     (' Minimum two pitches.' if plastic else '')),
        dict(name='ThreadExtent', unit='mm', model=False, expr=extent,
             comment='Calculated thread length limited to the straight shank. Edit FullThread and ThreadLength.'),
    ]
    doc['params'] = list(params.values())
    pos = doc['params'].index(params['Length']) + 1
    doc['params'][pos:pos] = fields
    doc['favorites'] = ['Length', 'FullThread', 'ThreadLength'] + [
        name for name in doc.get('favorites', []) if name not in ('Length', 'FullThread', 'ThreadLength')]
    table['rules'] = [dict(id='thread-mode', name='Enter 1 for full thread or 0 for a fixed length',
                           enabled=True, enforce_on_edit=True, length_unit='mm', condition=dict(type='always'),
                           effect=dict(type='allow_parameter_values', parameter='FullThread', expressions=['0','1']))]
    if plastic:
        coil, = (f for f in doc['features'] if f['type'] == 'coil')
        coil['turns'] = coil['turns'].replace('ThreadLength', 'ThreadExtent')
    else:
        thread, = (f for f in doc['features'] if f['type'] == 'thread')
        thread['length'] = 'ThreadExtent'
    assert all(p['expr'] == values[p['name']] for p in doc['params'] if p['name'] in values)
