"""Parametric double-acting cylinders and push-in tube connections for CNC layouts."""
import sys
from math import pi

from component import build
from configure_pairs import read
from enclosure_parts import box, drill, round_bar
from hardware import hexagon, mm, profile
from motion import BRONZE, CHROME, STEEL, ROOT, Part, run
from special_bearings import polymer


GROUP = 'cnc/pneumatics'


def cylinder(d, tie_rods=False):
    p = Part(**d, Travel='min(Stroke,max(0 mm,Extension))', Cap='Bore*0.55', Dead='Bore*0.08',
             Face='Bore*0.36', Seal='Bore*0.10', BarrelLength='Stroke+Face+2*Dead',
             PistonZ='Dead+Travel', RodZ='PistonZ+Face', RodLength='Stroke+Dead+Cap+Bore*0.65',
             PortX='Bore*0.78', Flow='Bore*0.11', Guide='Rod+Bore*0.16',
             Front='BarrelLength+Cap', TipLength='Tip*1.5', Pin='Bore*0.36')
    # A translucent tube reveals both chambers while the piston moves.
    round_bar(p, 'Barrel', [0,0,0], 'Bore*1.16','BarrelLength')
    drill(p, 'Barrel', [0,0,-1], 'Bore','BarrelLength+2 mm','Honed bore')
    p.add('material.assign', bodies=['Barrel'], material='Aluminum')
    p.add('appearance.assign', bodies=['Barrel'], color='#9ec5d9', opacity=.28)
    if tie_rods:
        p.add('parameters.add', name='Pole', expression='Bore*0.56')
        p.add('parameters.add', name='Tie', expression='Bore*0.14')
    for body, origin, channel, z in [
            ('Rear cap','-Cap','-Cap/2','-Cap/2'),
            ('Front cap','BarrelLength','BarrelLength-1 mm','BarrelLength+Cap/2')]:
        if tie_rods:
            box(p, body, ['-PortX','-PortX',origin], '2*PortX','2*PortX','Cap')
            for i,(x,y) in enumerate([('Pole','Pole'),('Pole','-Pole'),('-Pole','Pole'),('-Pole','-Pole')]):
                drill(p, body, [x,y,origin+'-1 mm'],'Tie+0.25 mm','Cap+2 mm',body+f' tie {i+1}')
        else:
            round_bar(p, body, [0,0,origin], 'Bore*1.32','Cap')
            box(p, body, ['Bore*0.52','-Bore*0.225',origin+'+Cap*0.08'],
                'Bore*0.26','Bore*0.45','Cap*0.84',body+' port flat')
        # The axial entry opens into the dead space, even at full stroke.
        drill(p, body, ['Bore*0.34',0,channel], 'Flow','Cap/2+1 mm',body+' transfer')
        drill(p, body, ['Bore*0.34',0,z], 'Flow','PortX+1 mm',body+' passage','X')
        drill(p, body, ['PortX-Port*0.8',0,z], 'Port','Port*0.8+1 mm',body+' socket','X')
        at = -d['Bore']*.275 if body == 'Rear cap' else d['Stroke']+d['Bore']*.795
        p.add('solid.thread', name=body+' thread', modeled=False,
              face=[d['Bore']*.78-d['Port']*.2,d['Port']/2,at])
    if not tie_rods:
        box(p,'Rear cap',['-Pin','-Pin/2','-Cap-Bore*0.68'], '2*Pin','Pin','Bore*0.68','Clevis web')
        round_bar(p,'Rear cap',[0,'-Pin/2','-Cap-Bore*0.68'], '2*Pin','Pin','Pivot eye','Y')
        drill(p,'Rear cap',[0,'-Pin','-Cap-Bore*0.68'], 'Pin','2*Pin','Pivot clearance','Y')
    round_bar(p,'Front cap',[0,0,'Front'], 'Guide+Bore*0.21','Bore*0.3','Gland boss')
    drill(p,'Front cap',[0,0,'BarrelLength-1 mm'], 'Rod+0.3 mm','Cap+Bore*0.3+2 mm','Rod clearance')
    drill(p,'Front cap',[0,0,'Front-Bore*0.12'], 'Guide','Bore*0.42+1 mm','Bearing seat')
    p.finish(['Front cap','Rear cap'], '#536477' if tie_rods else '#327db6', material='Aluminum')
    round_bar(p,'Rod guide',[0,0,'Front-Bore*0.12'],'Guide','Bore*0.33')
    drill(p,'Rod guide',[0,0,'Front-Bore*0.12-1 mm'],'Rod+0.08 mm','Bore*0.33+2 mm','Running fit')
    p.finish('Rod guide',BRONZE)
    round_bar(p,'Rod seal',[0,0,'Front+Bore*0.21'],'Guide','Bore*0.09')
    drill(p,'Rod seal',[0,0,'Front'],'Rod','Bore*0.4','Wiper lip')

    # Flat lands either side of a toroidal piston seal. All moving bodies
    # share PistonZ, so a single stroke setting moves the entire piston train.
    p.steps.extend(profile('Piston profile', [
        [0,0], ['Bore/2-0.08 mm',0], ['Bore/2-0.08 mm','Seal*0.55-Face/2'],
        ['Bore/2-Seal','Seal*0.55-Face/2'], ['Bore/2-Seal','-Face/2-Seal*0.55'],
        ['Bore/2-0.08 mm','-Face/2-Seal*0.55'], ['Bore/2-0.08 mm','-Face'], [0,'-Face']]))
    p.add('solid.revolve',name='Piston lands',body_name='Piston',axis='Z',operation='new')
    drill(p,'Piston',[0,0,'Face*0.4'], 'Rod*0.7','Face','Rod seat')
    p.add('solid.move',name='Piston position',bodies=['Piston'],translate=[0,0,'PistonZ'])
    p.finish('Piston','#df9327',material='Aluminum')
    p.add('solid.torus', name='Piston ring', body_name='Piston seal',
          major='(Bore-Seal)/2', minor='Seal/2', center=[0,0,'PistonZ+Face/2'])
    polymer(p,['Piston seal','Rod seal'],'Nitrile seals','#242e3e',1.25)
    round_bar(p,'Rod',[0,0,'RodZ'],'Rod','RodLength')
    round_bar(p,'Rod',[0,0,'PistonZ+Face*0.4'],'Rod*0.7','Face*0.6','Piston tenon')
    round_bar(p,'Rod',[0,0,'RodZ+RodLength'],'Tip','TipLength','Threaded tip')
    p.add('solid.thread',name='Rod end thread',modeled=False,
          face=[d['Tip']/2,0,d['Stroke']+1.72*d['Bore']+d['Extension']+d['Tip']])
    for direction,x in [('A','Rod*0.42'), ('B','-Rod*1.42')]:
        box(p,'Rod',[x,'-Rod','RodZ+RodLength-Bore*0.25'],'Rod','2*Rod','Bore*0.25',
            'Wrench flat '+direction, 'cut')
    p.finish('Rod', CHROME, .2)

    if tie_rods:
        round_bar(p,'Tie 1',[0,0,'-Cap-Tie*0.7'],'Tie','BarrelLength+2*Cap+Tie*1.7')
        round_bar(p,'Tie 1',[0,0,'-Cap-Tie*0.7'],'Tie*1.65','Tie*0.7','Tie head')
        p.steps.extend(hexagon('Nut flats','Tie*1.65','Front'))
        p.add('solid.extrude',name='Tie nut blank',body_name='Nut 1',distance='Tie*0.8',operation='new')
        drill(p,'Nut 1',[0,0,'Front-1 mm'],'Tie','Tie+2 mm','Nut thread bore')
        for name in ['Tie','Nut']:
            p.add('solid.move', name=name+' corner', bodies=[name+' 1'], translate=['Pole','Pole',0])
            for i in range(2,5):
                p.add('solid.move',name=name+f' corner {i}',bodies=[name+' 1'], copy=True,
                      axis=[0,0,1], angle=(i-1)*90, body_name=name+f' {i}')
            p.finish([name+f' {i}' for i in range(1,5)],STEEL)
    return p


def params(file):
    doc=read(file)
    names = [c.get('param') for c in doc['configs']['columns']]
    return {p['name']:float(p['expr'].split()[0]) for p in doc['params'] if p['name'] in names}


def inspect_positions(file, control, positions):
    p=Part()
    p.add('model.threads')
    for pos in positions:
        if pos is not None:
            p.add('parameters.change', changes={control: mm(pos)})
        p.add('inspect.measure')
        p.add('inspect.interference')
    threads,*reports = run(p.steps,'--in',file)
    assert not any(r.get('errors') for r in reports), file
    states = [{b['name']:b for b in r['bodies']} for r in reports if 'body_count' in r]
    assert all(b['closed'] and b['volume_mm3']>0 for state in states for b in state.values()), file
    return {t['body']:t for t in threads['threads']},states


def check_cylinder(file):
    d=params(file)
    stroke,bore=d['Stroke'],d['Bore']
    extensions=[None,0,stroke*0.73,stroke]
    threads,states=inspect_positions(file,'Extension',extensions)
    for cap in ['Front cap','Rear cap']:
        assert threads[cap]['internal'] and threads[cap]['major_diameter']==d['Port'], file
    assert not threads['Rod']['internal'] and threads['Rod']['major_diameter']==d['Tip'], file
    for amount,state in zip(extensions,states,strict=True):
        travel=d['Extension'] if amount is None else amount
        piston=state['Piston']['bbox']
        assert abs(piston['min'][2]-(bore*.08+travel))<.001, file
        assert abs(state['Piston seal']['center_of_mass'][2]-(bore*.26+travel))<.001, file
        assert abs(state['Rod']['bbox']['max'][2]-(stroke+1.72*bore+1.5*d['Tip']+travel))<.001, file
        assert abs(state['Barrel']['bbox']['max'][2]-piston['max'][2]-(stroke-travel+bore*.08))<.001, file


def cylinders(sc):
    slug='sc-air-cylinder' if sc else 'mal-air-cylinder'
    sizes=([(40,16,12,8,100,150), (32,12,10,8,50,100), (50,20,16,10,100,200), (63,20,16,10,150,250)]
           if sc else [(25,10,8,5,50,100), (16,6,4,5,25,50), (20,8,6,5,50,100),
                       (32,12,10,8,75,150), (40,16,12,8,100,200)])
    rows=[dict(Bore=b,Stroke=stroke,Rod=r,Tip=tip,Port=port,Extension=.4*stroke)
          for b,r,tip,port,short,long in sizes for stroke in [short,long]]
    series='SC' if sc else 'MAL'
    name='SC-style tie-rod air cylinder' if sc else 'MAL-style round air cylinder'
    mounting={'Tie spacing':lambda d:mm(1.12*d['Bore'])} if sc else {'Clevis pin': lambda d:mm(.36*d['Bore'])}
    build(GROUP,slug,name,lambda d:cylinder(d,sc),rows,
          source='Assembly',family='pneumatic-cylinder',standard=series+' style',bodies=16 if sc else 8,
          options={'Bore':'Bore','Stroke':'Stroke'},
          specs={'Rod diameter':'Rod','Rod thread':lambda d:f"M{d['Tip']}",'Extension':'Extension',
                 'Operation':'Double acting'},
          seat={'Air ports':lambda d:f"M{d['Port']}",'Port depth':lambda d:mm(.8*d['Port']),
                'Rod thread length':lambda d:mm(1.5*d['Tip']),**mounting},
          description=('Square end caps with four tie rods' if sc else 'Round barrel with a rear pivot eye')+
                      ', a sealed sliding piston and a guided rod.',
          application='Check travel, rod-end clearance and tube routing for a pneumatic slide or clamp. Dimensions describe a generic series layout. Confirm mounting details against the selected component.',
          principle='Edit Extension between 0 and Stroke. The rear port feeds the chamber behind the piston to extend the rod. The front port feeds the annular chamber to retract it. The translucent barrel shows the piston in SolidCraft. Threads are cosmetic. The model does not calculate pressure or force.',
          notes={'Extension':'Rod travel from the retracted position, limited to Stroke.',
                 'Port':'Metric thread diameter of both radial air connections.',
                 'Rod':'Diameter of the polished rod. Change Tip to match its threaded end.'},
          keywords=[series, 'air piston','double acting cylinder','pneumatic actuator',
                    'пневмоциліндр','пневматичний циліндр','пневмоциліндри','двосторонньої дії',
                    'на шпильках' if sc else 'круглий пневмоциліндр'])
    for path in (ROOT.parent/GROUP/slug).rglob('*.sc'):
        check_cylinder(path)


def tube(d):
    p=Part(**d)
    round_bar(p,'Tube',[0,0,0],'TubeOD','Length')
    drill(p,'Tube',[0,0,-1],'TubeID','Length+2 mm','Flow passage')
    polymer(p,['Tube'],'Polyurethane tube','#1979c4',1.2)
    return p


def fitting(d,elbow,bowden=False):
    p=Part(**d, BodyOD='TubeOD+5 mm', HexHeight='Wrench*0.44',
           Flow='TubeOD+0.14 mm' if bowden else 'min(TubeID,Port*0.46)', Seat='TubeOD+7 mm',
           Press='min(1.2 mm,max(0 mm,Release))', Length='Port*0.72')
    p.steps.extend(hexagon('Wrench flats','Wrench'))
    p.add('solid.extrude',name='Nut',body_name='Base',operation='new',distance='HexHeight')
    round_bar(p,'Base',[0,0,'-Length'],'Port','Length','Male stem')
    p.add('solid.thread',name='Port thread',modeled=False,face=[d['Port']/2,0,-d['Port']*.52])
    if elbow:
        p.add('parameters.add',name='Swivel',unit='deg',expression='0 deg')
        p.add('parameters.add',name='BendHeight',expression='HexHeight+BodyOD*0.65')
        # Hollow stepped journal captured in the elbow's annular recess.
        round_bar(p,'Base',[0,0,'HexHeight'],'BodyOD*0.57','BodyOD*0.15','Journal')
        round_bar(p,'Base',[0,0,'HexHeight+BodyOD*0.15'],'BodyOD*0.72','BodyOD*0.1','Retaining lip')
        drill(p,'Base',[0,0,'-Length-1 mm'],'Flow','Length+HexHeight+BodyOD','Inlet')
        round_bar(p,'Elbow',[0,0,'HexHeight'],'BodyOD','BodyOD*0.65')
        p.add('solid.sphere',name='Bend',diameter='BodyOD',center=[0,0,'BendHeight'],
              operation='join',targets=['Elbow'])
        round_bar(p,'Elbow',[0,0,'BendHeight'],'BodyOD','BodyOD/2+Seat','Outlet','X')
        drill(p,'Elbow',[0,0,'HexHeight-1 mm'],'BodyOD*0.57+0.12 mm','BodyOD*0.16+1 mm','Swivel bore')
        drill(p,'Elbow',[0,0,'HexHeight+BodyOD*0.14'],'BodyOD*0.72+0.12 mm','BodyOD*0.12','Lip recess')
        drill(p,'Elbow',[0,0,'HexHeight-1 mm'],'Flow','BodyOD*0.65+1 mm','Vertical passage')
        drill(p,'Elbow',[0,0,'BendHeight'],'Flow','BodyOD/2+Seat+1 mm','Radial passage','X')
        base,body,axis='BodyOD/2','Elbow','X'
    else:
        round_bar(p,'Base',[0,0,'HexHeight'],'BodyOD','Seat','Socket')
        drill(p,'Base',[0,0,'-Length-1 mm'],'Flow','Length+HexHeight+Seat+2 mm','Air passage')
        base,body,axis='HexHeight','Base','Z'

    def at(distance):
        z=base+'+'+distance
        return [z,0,'BendHeight'] if elbow else [0,0,z]

    if not bowden:
        drill(p,body,at('1.5 mm'),'TubeOD+0.14 mm','Seat','Tube stop',axis)
    drill(p,body,at('Seat*0.30-0.5 mm'),'TubeOD+1.8 mm','1','Seal groove',axis)
    drill(p,body,at('Seat*0.6-1.3 mm'),'TubeOD+1.8 mm','Seat*0.4+2 mm','Collet seat',axis)
    p.finish('Base','#bf8a44',material='Brass')
    if elbow:
        polymer(p,['Elbow'],'Acetal','#31485e',1.41)

    # Make and slit the collet in its own coordinates before seating it.
    round_bar(p,'Release ring',[0,0,0],'TubeOD+1.6 mm','Seat*0.4+1.4 mm')
    round_bar(p,'Release ring',[0,0,'Seat*0.4+1.4 mm'],'BodyOD-0.3 mm','1.5',
              'Push flange')
    drill(p,'Release ring',[0,0,-1],'TubeOD+0.10 mm','Seat+3 mm','Tube entry')
    for label,corner,length,width in [('A',[-.25,'-BodyOD',-1],.5,'2*BodyOD'),
                                      ('B',['-BodyOD',-.25,-1],'2*BodyOD',.5)]:
        box(p,'Release ring',corner,length,width,'Seat*0.32+1 mm','Flex slot '+label,'cut')
    orientation = dict(axis=[0,1,0],angle=90) if elbow else {}
    p.add('solid.move',name='Collet release',bodies=['Release ring'],translate=at('Seat*0.6-Press'),
          **orientation)
    polymer(p,['Release ring'],'Release collar','#2a92df',1.14)
    p.add('solid.torus',name='Seal',body_name='O-ring',major='TubeOD/2+0.45 mm',minor=.45)
    p.add('solid.move',name='Fit seal',bodies=['O-ring'],translate=at('Seat*0.30'),**orientation)
    polymer(p,['O-ring'],'Nitrile','#202a39',1.25)
    if elbow:
        p.add('solid.move',name='Orient outlet',bodies=['Elbow','Release ring','O-ring'],
              axis=[0,0,1],angle='Swivel')
    return p


def check_fitting(file,elbow):
    d=params(file)
    p=Part()
    p.add('model.threads')
    for release,angle in [(0,0),(1.2,90),(.6,180)]:
        changes={'Release':mm(release)}
        if elbow:
            changes['Swivel']=f'{angle} deg'
        p.add('parameters.change',changes=changes)
        p.add('inspect.measure')
        p.add('inspect.interference')
    threads,*reports=run(p.steps,'--in',file)
    assert not any(r.get('errors') for r in reports),file
    thread,=threads['threads']
    assert thread['major_diameter']==d['Port'] and not thread['internal'],file
    lengths=[]
    for state in (r for r in reports if 'body_count' in r):
        assert all(b['closed'] for b in state['bodies']),file
        xyz=next(b['center_of_mass'] for b in state['bodies'] if b['name']=='Release ring')
        lengths.append((xyz[0]**2+xyz[1]**2)**.5 if elbow else xyz[2])
    for distance,release in zip(lengths,[0,1.2,.6],strict=True):
        assert abs(distance+release-lengths[0])<.001,file


def fittings(elbow):
    slug='elbow-push-fitting' if elbow else 'straight-push-fitting'
    title='Swivel elbow push-in fitting' if elbow else 'Straight push-in fitting'
    rows=[dict(TubeOD=od,TubeID=b,Port=m,Wrench=w,Release=0)
          for od,b,m,w in [(6,4,8,12),(4,2.5,5,10),(6,4,5,12),(8,5,8,14),(8,5,10,14)]]
    notes={'Release':'Depress the collar by 0 to 1.2 mm.',
           'TubeOD':'Outside diameter of the tubing entering the socket.'}
    if elbow:
        notes['Swivel']='Rotate the elbow around the fixed threaded inlet, in degrees.'
    build(GROUP,slug,title,lambda d:fitting(d,elbow),rows,bodies=4 if elbow else 3,
          family='push-fitting',source='Assembly',notes=notes,
          options={'Tube OD':'TubeOD','Thread':lambda d:f"M{d['Port']}"},
          specs={'Across flats':'Wrench','Tube ID':'TubeID','Collar travel':'1.2 mm'},
          seat={'Stem length':lambda d:mm(.72*d['Port']),
                'Insertion depth':lambda d:mm(d['TubeOD']+8.4)},
          description=('Right-angle coupling with a captive rotating outlet' if elbow else
                       'Straight brass connector with an axial air passage')+
                      ', O-ring and slotted release collar.',
          application='Connect a tube to a matching metric port on a pneumatic cylinder. Choose the tube by outside diameter.',
          principle='Release moves the collar inward by up to 1.2 mm. '+
                    ('Swivel turns the elbow around its hollow journal. ' if elbow else '')+
                    'Insertion depth is measured from the unpressed collar. The male thread is cosmetic. The model omits tooth flex and seal compression.',
          keywords=['pneumatic fitting','push to connect','push fit','пневмофітинг','штуцер','фітинг',
                    'кутовий фітинг' if elbow else 'прямий фітинг'])
    for file in (ROOT.parent/GROUP/slug).rglob('*.sc'):
        check_fitting(file,elbow)


def bowden_connectors():
    rows=[dict(TubeOD=4,TubeID=2,Port=m,Wrench=w,Release=0) for m,w in [(6,10),(10,14)]]
    slug='bowden-push-fitting'
    build(GROUP,slug,'PC4-style through fitting',lambda d:fitting(d,False,True),rows,
          bodies=3,family='push-fitting',source='Assembly',standard='PC4 style',
          options={'Tube OD':'TubeOD','Thread':lambda d:f"M{d['Port']}"},
          specs={'Across flats':'Wrench','Tube ID':'TubeID','Collar travel':'1.2 mm'},
          seat={'Stem length':lambda d:mm(.72*d['Port']),'Through bore':lambda d:mm(d['TubeOD']+.14)},
          description='Straight pass-through fitting for a 4 mm Bowden tube.',
          application='Route PTFE tubing through an extruder mount or feeder block. Verify thread form and pitch on the actual mating part.',
          principle='The full tube diameter clears the male stem. Set Release from 0 to 1.2 mm to press the collar. These metric layouts use cosmetic threads and omit tooth flex.',
          notes={'Release':'Collar movement toward the wrench flats, up to 1.2 mm.'},
          keywords=['PC4-M6','PC4-M10','PTFE','Bowden','боуден','фітинг','екструдер','3D printer'])
    for file in (ROOT.parent/GROUP/slug).rglob('*.sc'):
        check_fitting(file,False)


def tubes():
    rows=[dict(TubeOD=od,TubeID=b,Length=l) for od,b in [(6,4),(4,2.5),(8,5)] for l in [100,50,200]]
    slug='pneumatic-tube'
    build(GROUP,slug,'Polyurethane air tube',tube,rows,family='pneumatic-tube',
          options={'Tube OD':'TubeOD','Length':'Length'},specs={'Tube ID':'TubeID','Material':'Polyurethane'},
          seat={'Wall':lambda d:mm((d['TubeOD']-d['TubeID'])/2)},
          description='Hollow tube with a continuous circular bore and square-cut ends.',
          application='Reserve space for a straight section of air line and check insertion into a push-in socket.',
          principle='TubeOD matches the outside diameter specified on the fitting. TubeID controls the air passage. Length includes both inserted ends.',
          keywords=['air line','pneumatic hose','pneumatic tubing','pu tubing','пневмошланг','пневмотрубка','шланг','трубка'])
    for file in (ROOT.parent/GROUP/slug).rglob('*.sc'):
        d=params(file)
        check=Part()
        check.add('inspect.measure')
        volume=run(check.steps,'--in',file)[0]['total']['volume_mm3']
        expected=pi*(d['TubeOD']**2-d['TubeID']**2)*d['Length']/4
        assert abs(volume-expected)<.001,file


def generate(slugs):
    for slug,sc in [('mal-air-cylinder',False),('sc-air-cylinder',True)]:
        if not slugs or slug in slugs:
            cylinders(sc)
    for slug,elbow in [('straight-push-fitting',False),('elbow-push-fitting',True)]:
        if not slugs or slug in slugs:
            fittings(elbow)
    if not slugs or 'pneumatic-tube' in slugs:
        tubes()
    if not slugs or 'bowden-push-fitting' in slugs:
        bowden_connectors()


if __name__ == '__main__':
    generate(sys.argv[1:])
