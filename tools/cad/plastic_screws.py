"""Create thread-forming screws and editable blind-hole cutters for printed parts."""
import hashlib
import json
import subprocess
import tempfile
import zipfile
from pathlib import Path

from screws import CLI, Script, mm
from plastic_thread import add_thread
import thread_controls

ROOT = Path(__file__).resolve().parents[2] / 'catalog/fastening/self-tapping'
PAN, WIDE = 'plastic-pan-head', 'plastic-washer-head'
NAMES = {PAN: 'Pan head screw for plastic', WIDE: 'Washer head screw for plastic'}
TOOL = 'CUT TOOL - Pilot hole'
# Layout sizes in mm. Core, pitch, cross recess head diameter, height, available lengths.
SIZES = {
    3:   (1.66, 1.30, 5.3, 2.0, [10, 8, 12, 16, 20]),
    2:   (1.15, .89, 3.5, 1.4, [6, 8, 10, 12]),
    2.5: (1.40, 1.10, 4.4, 1.7, [6, 8, 10, 12, 16]),
    3.5: (1.91, 1.50, 6.1, 2.5, [10, 12, 16, 20]),
    4:   (2.17, 1.75, 7.0, 2.7, [10, 12, 16, 20, 25]),
}
COMMENTS = {
    'Nominal':'Outside diameter across thread crests. Use the table to match the core and pitch.',
    'Length':'Length in mm under the bearing face, including the starting tip.',
    'CoreDiameter':'Diameter at the thread root.',
    'Pitch':'Axial travel per turn of the single-start thread.',
    'ThreadLength':'Measured from the tip. Use Length for a full thread or enter at least two pitches.',
    'HeadDiameter':'Diameter of the domed head above the bearing face.',
    'HeadHeight':'Total head height above the bearing face.',
    'Grip':'Thickness clamped above the printed boss. Keep below Length.',
    'PilotDiameter':'Trial pilot diameter. Check the as-printed fit on a test strip first.',
    'PilotDepth':'Depth below the top of the boss. Keep extra room below the screw tip.',
}


def settings(kind, mode, d, length, percent=80):
    core, pitch, head, height, _ = SIZES[d]
    vals = dict(Nominal=mm(d), Length=mm(length), Pitch=mm(pitch))
    if mode != 'pilot':
        vals.update(CoreDiameter=mm(core), ThreadLength='Length', HeadDiameter=mm(head),
                    HeadHeight=mm(height + (.15*d if kind == WIDE else 0)))
    if mode != 'screw':
        vals.update(Grip='Nominal / 2', PilotDiameter=f'Nominal * {percent/100:g}',
                    PilotDepth='Length - Grip + Pitch')
    return vals


def head(script, kind):
    add = script.add
    # The flat underside stays at Z=0 when swapping head profiles.
    script.parameter('FlangeHeight', 'Nominal * 0.15' if kind == WIDE else '0 mm', 'Integral washer thickness')
    script.parameter('Rise', '(HeadHeight - FlangeHeight) * 0.55', 'Height of the crown above its straight rim')
    script.parameter('CrownCenter', 'HeadHeight - Rise/2 - HeadDiameter^2 / (8*Rise)', 'Spherical crown center')
    add('solid.cylinder', name='Head blank', body_name=NAMES[kind], diameter='HeadDiameter', height='HeadHeight')
    add('solid.sphere', name='Domed top', center=[0,0,'CrownCenter'], radius='HeadHeight - CrownCenter',
        operation='intersect')
    if kind == WIDE:
        script.parameter('FlangeDiameter', 'Nominal * 2.4', 'Outside diameter of the integral washer')
        add('solid.cylinder', name='Integral washer', diameter='FlangeDiameter', height='FlangeHeight', operation='join')
    # A simplified, four-arm recess. No claim of drive gauge conformity.
    script.parameter('DriveDepth', '(HeadHeight - FlangeHeight) * 0.67', 'Approximate cross recess depth')
    add('sketch.create', name='Cross recess', plane='XY', offset='HeadHeight + 0.1 mm')
    points = [(-1,-4),(1,-4),(1,-1),(4,-1),(4,1),(1,1),(1,4),(-1,4),(-1,1),(-4,1),(-4,-1),(-1,-1)]
    add('sketch.line', closed=True, infer=False, points=[
        [f'HeadDiameter * {x} / 14', f'HeadDiameter * {y} / 14'] for x,y in points])
    add('sketch.solve')
    add('sketch.finish')
    add('solid.extrude', name='Cross drive', distance='-DriveDepth - 0.1 mm', operation='cut')
    add('browser.visibility', items=['Cross recess'], visible=False)


def template(kind, mode, path):
    s = Script()
    for k,v in settings(kind, mode, 3, 10).items():
        s.parameter(k, v, COMMENTS[k])
    if mode != 'pilot':
        head(s,kind)
        add_thread(s)
        s.add('material.assign', bodies=[NAMES[kind]], material='Steel')
    if mode != 'screw':
        s.parameter('EntryDepth','(Nominal - PilotDiameter) / 2','45 degree lead to the pilot. Keep pilot below Nominal.')
        s.add('solid.cylinder', name='Blind pilot', body_name=TOOL, operation='new', diameter='PilotDiameter',
              base=[0,0,'-Grip - PilotDepth'], height='PilotDepth - EntryDepth')
        s.add('solid.cone', name='Lead chamfer', operation='join', targets=[TOOL], diameter='PilotDiameter',
              top_diameter='Nominal', base=[0,0,'-Grip - EntryDepth'], height='EntryDepth')
        s.add('appearance.assign', bodies=[TOOL], color='#0AA5C9', opacity=0.45)
        if mode == 'kit':
            s.add('browser.visibility', visible=False, items=[TOOL])
    subprocess.run([CLI, 'run', '-', '--param-check', 'strict', '--save', path, '--quiet'],
                   input=s.to_json(), text=True, check=True)
    report = json.loads(subprocess.check_output([CLI,'eval',path]))
    assert all(not f.get('error') and not f.get('warning') for f in report['timeline'])
    assert all(k['status']=='solved' and not k['dof'] for k in report['sketches'])


def variants():
    for d, (_,_,_,_,lengths) in SIZES.items():
        for length in lengths:
            yield f'd{d:g}-{length}'.replace('.','p'),d,length


def write_model(source, target, kind, mode, d, length):
    with zipfile.ZipFile(source) as base:
        doc=json.loads(base.read('document.json'))
        def preset(d, length, percent=80):
            values = settings(kind, mode, d, length, percent)
            if mode != 'pilot':
                values.update(thread_controls.settings(length))
            return values
        values=preset(d,length)
        for p in doc['params']:
            if p['name'] in values:
                p['expr']=values[p['name']]
        doc['favorites']=[k for k in values if k in ('Length','ThreadLength','Pitch','PilotDiameter','Grip','PilotDepth')]
        rows, identities = [], {}
        for _,diam,span in variants():
            for percent in ([80] if mode=='screw' else [80,85]):
                label=f'Ø{diam:g} × {span:g} mm'
                if mode!='screw':
                    label+=f' · {percent}% pilot'
                row=preset(diam,span,percent)
                if row==values:
                    active=label
                idx=doc['next_id']
                doc['next_id']+=1
                rows.append(dict(id=idx,name=label,cells=list(row.values())))
                identities[str(idx)]=int.from_bytes(hashlib.sha256(f'{kind}/{mode}/{label}'.encode()).digest()[:6],'big')
        doc['name']=(NAMES[kind] if mode!='pilot' else 'Pilot hole cutter') + f' Ø{d:g} × {length:g}'
        doc['configs']=dict(active=active,columns=[dict(param=k) for k in values],rows=rows,row_identities=identities)
        if mode != 'pilot':
            thread_controls.install(doc, 'Length', plastic=True)
        target.parent.mkdir(exist_ok=True,parents=True)
        with zipfile.ZipFile(target,'w') as dest:
            for entry in base.namelist():
                if entry.startswith('cache/'):
                    continue
                content = (json.dumps(doc,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()
                           if entry=='document.json' else base.read(entry))
                dest.writestr(zipfile.ZipInfo(entry),content,compress_type=zipfile.ZIP_DEFLATED)


def verify(path, mode, d, length):
    result=json.loads(subprocess.check_output([CLI,'eval',path]))
    bodies=result['bodies']
    assert len(bodies)==(2 if mode=='kit' else 1), path
    for body in bodies:
        assert body['closed'] and body['volume_mm3']>0
        low,high=(body['bbox'][key] for key in ('min','max'))
        if body['name']==TOOL:
            assert abs(high[2]+d/2)<.001 and abs(low[2]+length+SIZES[d][1])<.001
            assert abs(high[0]*2-d)<.001
        else:
            assert abs(low[2]+length)<.001 and body['material']=='Steel'


def record(kind, key, d, length):
    core,pitch,diam,height,_=SIZES[d]
    specs={'Pitch':mm(pitch), 'Core diameter':mm(core), 'Flank angle':'30°', 'Drive':'Cross recess',
           'Head diameter':mm(diam),'Head height':mm(height+(.15*d if kind==WIDE else 0)), 'Material':'Steel'}
    if kind==WIDE:
        specs['Flange diameter']=mm(2.4*d)
    seat={'Trial pilot':mm(.8*d),'Larger trial':mm(.85*d),'Boss diameter (example)':mm(2.25*d),
          'Clamped thickness':mm(d/2),'Pilot depth':mm(length-d/2+pitch),'Entry chamfer':'45°'}
    return dict(id=key,options={'Diameter':mm(d),'Length':mm(length)},specs=specs,seat=seat,
                seatModel=f'pilots/{key}.sc',kitModel=f'kits/{key}.sc')


def main():
    for kind in NAMES:
        folder=ROOT/kind
        with tempfile.TemporaryDirectory() as tmp:
            configs=[]
            for mode in ('screw','kit','pilot'):
                source=Path(tmp)/f'{kind}-{mode}.sc'
                template(kind,mode,source)
                for i,(key,d,length) in enumerate(variants()):
                    target=folder/({'screw':f'variants/{key}.sc' if i else 'model.sc',
                                   'kit':f'kits/{key}.sc','pilot':f'pilots/{key}.sc'}[mode])
                    write_model(source,target,kind,mode,d,length)
                    verify(target,mode,d,length)
                    if mode=='screw':
                        configs.append(record(kind,key,d,length))
                print(kind,mode,len(configs),flush=True)
            metadata=(folder/'item.yml').read_text().split('variants:')[0]
            (folder/'item.yml').write_text(metadata+'variants:\n'+''.join(
                '  - '+json.dumps(row,ensure_ascii=False)+'\n' for row in configs))


if __name__=='__main__':
    main()
