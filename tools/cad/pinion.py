"""Generate compact involute pinions with a cross-drilled hub."""
from pathlib import Path
from tempfile import TemporaryDirectory

from component import build
from hardware import mm
from motion import Part, STEEL, compact_model, run, spur_blank

TEETH = 18


def pinion(d):
    p = Part(**d, HubDiameter='Module*13', PitchDiameter=f'Module*{TEETH}')
    spur_blank(p, 'Pinion teeth', 'Pinion', TEETH, d['Module'], d['FaceWidth'], backlash=.02)
    p.cylinder('Hub', 'HubDiameter', 'HubLength', 'FaceWidth', 'join')
    p.bore('FaceWidth+HubLength')
    p.add('solid.cylinder', name='Cross pin', diameter='PinDiameter', axis='Y', operation='cut',
          base=[0, '-HubDiameter/2-1 mm', 'FaceWidth+HubLength/2'], height='HubDiameter+2 mm')
    p.finish('Pinion', STEEL)
    p.add('component.activate', component='root')
    return p


def generate(item, values, output):
    fields = ['Module','FaceWidth','Bore','HubLength','PinDiameter']
    limits = [(.5,5), (1,40), (1,100), (2,40), (.5,12)]
    if len(values) != len(fields) or not all(type(v) in (int,float) and lo <= v <= hi
                                             for v,(lo,hi) in zip(values, limits)):
        raise ValueError('Use the indicated dimension ranges for the pinion.')
    module, width, bore, hub, pin = values
    if bore > module*13-2:
        raise ValueError('Leave at least 1 mm of wall around the bore or increase the module.')
    if pin >= min(hub, bore):
        raise ValueError('Use a cross pin smaller than both the bore and the length of the hub.')
    model = pinion(dict(zip(fields,values)))
    model.add('inspect.measure')
    with TemporaryDirectory() as tmp:
        raw = Path(tmp) / 'Cross-drilled pinion.sc'
        report = run(model.steps, '--save', raw)[-1]
        body, = report['bodies']
        if not body['closed'] or abs(body['bbox']['max'][2] - width - hub) > .001:
            raise ValueError('Could not verify the pinion envelope.')
        compact_model(raw, output)
    return dict(options={'Module':mm(module), 'Teeth':str(TEETH), 'Bore':mm(bore), 'Face width':mm(width)},
                specs={'Pitch diameter':mm(TEETH*module), 'Tip diameter':mm((TEETH+2)*module),
                       'Pressure angle':'20°', 'Material':'Steel'},
                seat={'Shaft diameter':mm(bore), 'Cross pin':mm(pin), 'Hub length':mm(hub)})


if __name__ == '__main__':
    build('motion/gears', 'cross-pin-pinion', 'Cross-drilled pinion', pinion,
          [dict(Module=m, FaceWidth=w, Bore=b, HubLength=h, PinDiameter=p) for m,w,b,h,p in
           [(1,6,5,6,1.5),(.5,4,2,4,.8),(.8,5,4,5,1),(1.25,8,6,8,2),(1.5,10,8,10,2.5)]],
          options={'Module':'Module', 'Teeth':str(TEETH), 'Bore':'Bore', 'Face width':'FaceWidth'},
          specs={'Pitch diameter':lambda d:mm(TEETH*d['Module']), 'Tip diameter':lambda d:mm((TEETH+2)*d['Module']),
                 'Pressure angle':'20°', 'Material':'Steel'},
          seat={'Shaft diameter':'Bore', 'Cross pin':'PinDiameter','Hub length':'HubLength'},
          description='Small 18-tooth spur pinion with a transverse pin hole in the projecting hub.',
          application='Match the module and pressure angle to the driven wheel or rack.',
          principle='The tooth count is fixed. Module scales the involute. PinDiameter sets the transverse bore at the midpoint of the hub. Leave enough material around the selected shaft profile.',
          standard='20° involute', source='Custom',
          keywords=['motor gear', 'pinion', 'шестерня зі штифтом', 'триб', 'моторна шестерня'])
