"""Nominal low-pressure liquid routing hardware. Run with optional item slugs."""
import sys
from math import isclose

from component import build
from configure_pairs import read
from enclosure_parts import box, drill, lengths, round_bar
from hardware import hexagon, mm
from motion import ROOT, STEEL, Part, run
from special_bearings import polymer

BASE = ROOT.parent / 'fluid'
GROUPS = {
    'hose-barbs': ('Hose barbs & plugs', 'Join, split or terminate flexible hose. Select by the relaxed inside diameter.'),
    'socket-fittings': ('Tube sockets', 'Route rigid tubes through joining sleeves and branches. Select by tube outside diameter.'),
    'flanges': ('Fluid ports & flanges', 'Plan tank penetrations, removable covers and face seals. Check the bolt circle or mounting centers.'),
    'tanks': ('Reservoirs & distribution', 'Lay out a coolant reservoir, fill opening, pickup and return circuit.'),
}
BRASS = '#c69a55'
PLASTIC = '#6692ab'
ALUMINUM = '#a5b6c2'


def finish(p, body, material):
    if material == 'Polypropylene':
        polymer(p, [body], material, PLASTIC, .91)
    elif material == 'Brass':
        p.add('material.create', name='Fitting brass', density_g_cm3=8.5, color=BRASS)
        p.finish(body, BRASS, material='Fitting brass')
    else:
        p.finish(body, STEEL if material == 'Steel' else ALUMINUM, material=material)
    return p


def revolve(p, body, name, section, axis='Z', sign='', op='join'):
    # Input points are axial distance and radius. XZ sketches use negative Z as their ordinate.
    pts = []
    for distance, radius in section:
        at = f'{sign}({distance})' if distance else 0
        pts.append([radius, f'-({at})' if at else 0] if axis == 'Z' else [at, radius])
    p.add('sketch.create', name=name+' profile', plane='XZ')
    p.add('sketch.line', points=pts, closed=True, infer=False)
    p.add('sketch.finish')
    target = dict(body_name=body) if op == 'new' else dict(targets=[body])
    p.add('solid.revolve', name=name, operation=op, axis=axis, **target)


def wrench(p, body, width, z, height):
    p.steps.extend(hexagon('Hex profile', width, z))
    p.add('solid.extrude', name='Wrench shoulder', body_name=body, distance=height, operation='new')


def tail(p, body, label, start, hose='Hose', reach='Reach', axis='Z', sign=''):
    # A short straight clamp land and three retention ridges taper toward the tip.
    def z(t):
        return f'({start})+({reach})*{t/100:g}'
    points = [(start, 0), (start, hose+'*.5')]
    for n in [28, 51, 74]:
        points += [(z(n),hose+'*.5'), (z(n),hose+'*.56'), (z(n+20),hose+'*.5')]
    points += [(z(96),hose+'*.5'), (z(100),hose+'*.46'), (z(100),0)]
    revolve(p, body, label, points, axis, sign)


def branches(shape):
    # Axes are centered on the junction. Opposing branches share a common bore.
    yield 'Top','Z',''
    if shape != 'elbow':
        yield 'Bottom','Z','-'
    if shape != 'straight':
        yield 'Right','X',''
    if shape == 'cross':
        yield 'Left','X','-'


def passages(p, body, shape):
    first = '-End-1 mm' if shape != 'elbow' else '-Flow/4'
    drill(p, body, [0,0,first], 'Flow', f'End+1 mm-({first})', 'Main passage')
    if shape != 'straight':
        first = '-End-1 mm' if shape == 'cross' else '-Flow/4'
        drill(p, body, [first,0,0], 'Flow*.95', f'End+1 mm-({first})', 'Cross passage', 'X')


def barb(d, shape):
    b = 'Barb'
    p = Part(**d, End='Hub/2+Reach')
    if shape in ('elbow','tee','cross'):
        box(p,b,['-Hub/2']*3, 'Hub','Hub','Hub')
        for name,axis,sign in branches(shape):
            tail(p,b,name+' barb','Hub/2',axis=axis,sign=sign)
        passages(p,b,shape)
    elif shape == 'plug':
        p.cylinder('Stop head','Hose*1.5','Hub',body_name=b)
        tail(p,b,'Plug shank','Hub')
    elif shape == 'bulkhead':
        wrench(p,b,'Flats',0,'Hub')
        p.cylinder('Wall shank','Thread','Grip','-Grip','join')
        tail(p,b,'Outer barb','Hub')
        tail(p,b,'Inner barb','Grip',sign='-')
        drill(p,b,[0,0,'-Grip-Reach-1 mm'],'Flow','Grip+Hub+2*Reach+2 mm','Passage')
        p.add('solid.thread',name='Wall nut thread',face=[d['Thread']/2,0,-d['Grip']/2],modeled=False)
    else:
        p.cylinder('Hose stop','Hose*1.5','Hub','-Hub/2',body_name=b)
        tail(p,b,'Supply barb','Hub/2')
        reduced = shape == 'reducer'
        tail(p,b,'Return barb','Hub/2','SmallHose' if reduced else 'Hose',
             'SmallReach' if reduced else 'Reach',sign='-')
        passages(p,b,'straight')
        if reduced:
            drill(p,b,[0,0,0],'Hose*.72','End+1 mm','Large port')
    return finish(p,b,'Brass')


def sockets(d, shape):
    b = 'Socket'
    p = Part(**d, Bell='Tube+2*Wall')
    if shape not in ('cap','reducer','insert'):
        lengths(p, Passage='Tube-2*TubeWall')
    if shape in ('elbow','tee','cross'):
        lengths(p, Hub='Bell*.55', End='Hub+Depth+Wall', Flow='Passage')
        box(p,b,['-Hub']*3,'Hub*2','Hub*2','Hub*2')
        for label,axis,sign in branches(shape):
            base = [0,0,0]
            base[0 if axis == 'X' else 2] = '-End' if sign else 'Hub-Wall'
            round_bar(p,b,base,'Bell','Depth+2*Wall',label+' bell',axis)
        passages(p,b,shape)
        for label,axis,sign in branches(shape):
            base = [0,0,0]
            base[0 if axis == 'X' else 2] = '-End-1 mm' if sign else 'End-Depth'
            drill(p,b,base,'Tube','Depth+1 mm',label+' socket',axis)
    elif shape == 'cap':
        p.cylinder('Closed blank','Bell','Depth+Wall',body_name=b)
        drill(p,b,[0,0,'Wall'],'Tube','Depth+1 mm','Stopped socket')
    elif shape == 'coupling':
        p.cylinder('Sleeve','Bell','2*Depth+Wall',body_name=b)
        p.bore('2*Depth+Wall','Passage')
        for title,z in [('First',-1),('Second','Wall+Depth')]:
            drill(p,b,[0,0,z],'Tube','Depth+1 mm',title+' socket')
    elif shape == 'reducer':
        lengths(p, Total='Depth+Neck+SmallDepth')
        revolve(p,b,'Reducer exterior',[(0,0),(0,'Bell/2'),('Depth','Bell/2'),
                ('Depth+Neck','SmallTube/2+Wall'),('Total','SmallTube/2+Wall'),('Total',0)],op='new')
        p.bore('Total','SmallTube-2*TubeWall')
        drill(p,b,[0,0,-1],'Tube','Depth+1 mm','Inlet socket')
        drill(p,b,[0,0,'Total-SmallDepth'],'SmallTube','SmallDepth+1 mm','Outlet socket')
    else:
        p.cylinder('Spigot','Tube','Depth',body_name=b)
        p.cylinder('Stop flange','Bell','Wall','Depth','join')
        p.bore('Depth+Wall','SmallTube-2*TubeWall')
        drill(p,b,[0,0,'Wall'],'SmallTube','Depth+1 mm','Insert shoulder')
    return finish(p,b,'Polypropylene')


def sizes(names, data):
    return [dict(zip(names.split(),row,strict=True)) for row in data]


def records():
    hoses = [(8,16,5.6),(6,13,4.2),(10,20,7),(12,23,8.4)]
    for kind,slug,name,search,application in [
            ('straight','hose-mender','Straight hose mender','hose joiner|з’єднувач шлангів','Splice two hose ends of equal bore.'),
            ('reducer','reducing-hose-mender','Reducing hose mender','hose reducer|перехідник для шланга','Adapt a larger supply line to a smaller tube.'),
            ('elbow','barbed-elbow','Barbed hose elbow','90 degree|кутовий штуцер','Route a hose around a frame corner without a tight bend.'),
            ('tee','barbed-tee','Barbed hose tee','splitter|трійник','Take one branch from a continuous line.'),
            ('cross','barbed-cross','Barbed hose cross','4 way|хрестовина','Feed three branches at a common intersection.'),
            ('bulkhead','bulkhead-barb','Bulkhead hose barb','panel fitting|прохідний штуцер','Carry a flexible line through a panel. Supply the nut and sealing washer separately.'),
            ('plug','hose-plug','Barbed hose plug','end stopper|заглушка','Close a disconnected line while laying out the circuit.')]:
        opts = {'Hose ID':'Hose'}
        specs = {'Tail length':'Reach','Material':'Brass'}
        seat = {'Crest diameter':lambda d:mm(d['Hose']*1.12)}
        if kind == 'reducer':
            rows = sizes('Hose SmallHose Reach SmallReach Hub Flow',[(10,8,20,16,4,5.6),(8,6,16,13,3,4.2),(12,10,23,20,5,7)])
            opts['Small hose ID'] = 'SmallHose'
            specs['Small tail length'] = 'SmallReach'
        elif kind == 'bulkhead':
            rows = sizes('Hose Reach Hub Flow Thread Flats Grip',[(8,16,4,5.6,12,17,15),(6,13,3,4.2,10,14,12),(10,20,5,7,16,22,18)])
            opts['Nut thread'] = lambda d:'M'+str(d['Thread'])
            seat.update({'Panel hole':lambda d:mm(d['Thread']+.5),'Shank length':'Grip','Wrench flats':'Flats'})
        elif kind == 'plug':
            rows = [dict(Hose=h,Reach=l,Hub=h/2) for h,l,_ in hoses]
        else:
            rows = [dict(Hose=h,Reach=l,Hub=h*(.4 if kind=='straight' else 1.36),Flow=f) for h,l,f in hoses]
        if kind!='plug':
            specs['Axial bore'] = 'Flow'
        if kind in ('elbow','tee','cross'):
            specs['Branch bore'] = lambda d:mm(d['Flow']*.95)
        yield 'hose-barbs',slug,name,lambda d,k=kind:barb(d,k),rows,dict(
            options=opts, specs=specs, seat=seat, keywords=search.split('|')+['barb','hose','шланг','штуцер','ялинка'],
            description='Three tapered ridges on each tail and a straight clamping land at the root.',
            application=application, principle='Hose is the relaxed inside diameter. Reach runs from the stop to the tip. '
                'Each ridge is 12% larger than the selected hose bore. Check the fit with the actual tubing.'+
                (' The thread is cosmetic. Grip sets the threaded length.' if kind=='bulkhead' else ''))

    tubes = [(16,15,2.5,2),(12,12,2,1.5),(20,18,3,2),(25,21,3.5,2.5)]
    for kind,slug,name,search,detail,application in [
            ('coupling','socket-coupling','Straight tube coupling','sleeve|муфта','Two opposed sockets and a narrow internal tube stop.','Extend a straight tube run.'),
            ('reducer','reducing-socket','Concentric reducing socket','transition|перехідна муфта','A tapered neck joins two different socket diameters.','Reduce the tube size along a common centerline.'),
            ('elbow','socket-elbow','Right-angle tube socket','elbow|кутник','Two perpendicular bells connected by overlapping drilled passages.','Turn a rigid coolant line at a square corner.'),
            ('tee','socket-tee','Tee tube socket','tee|трійник','Two straight sockets and one perpendicular outlet.','Add a branch while preserving the main line.'),
            ('cross','socket-cross','Cross tube socket','four way|хрестовина','Four tube stops surround a common mixing junction.','Distribute a feed to three tubes in the same plane.'),
            ('cap','socket-end-cap','Tube socket cap','end plug|заглушка','A blind socket with a flat end wall.','Terminate an unused tube extension.'),
            ('insert','reducer-bushing','Socket reducer bushing','spigot|перехідна втулка','An external spigot with a locating lip and a recessed internal stop.','Fit a smaller tube into a larger socket without a long external adapter.')]:
        opts = {'Tube OD':'Tube'}
        seat = {'Insertion depth':'Depth'}
        specs = {'Material':'Polypropylene','Wall':'Wall'}
        if kind in ('reducer','insert'):
            rows = sizes('Tube Depth Wall TubeWall SmallTube',[(16,15,2.5,1.5,12),(20,18,3,2,16),(25,21,3.5,2,20)])
            opts['Small tube OD'] = 'SmallTube'
            if kind == 'reducer':
                for row,(neck,small) in zip(rows,[(7,12),(8,15),(10,18)]):
                    row.update(Neck=neck,SmallDepth=small)
                seat['Small insertion depth']='SmallDepth'
        elif kind == 'cap':
            rows = [dict(Tube=t,Depth=l,Wall=w) for t,l,w,_ in tubes]
        else:
            rows = sizes('Tube Depth Wall TubeWall',tubes)
        yield 'socket-fittings',slug,name,lambda d,k=kind:sockets(d,k),rows,dict(
            options=opts, specs=specs, seat=seat, keywords=search.split('|')+['pipe','socket','труба','фітинг'],
            description=detail, application=application, principle='Tube is the mating outside diameter. Depth sets the insertion length. '
            'Sockets show the nominal fit without installation clearance or bond film.'+
            (' TubeWall sets the thickness of the smaller mating tube.' if kind in ('reducer','insert') else ''))

    yield from flange_records()
    yield from tank_records()


def check_passages(path, group, slug, d):
    # Gauge solids are only added to an in-memory copy. An accidental blind
    # termination or a blocked branch must fail even when the part is watertight.
    p = Part()
    def probe(at, bore, length, axis='Z'):
        round_bar(p, 'Gauge '+str(len(p.steps)+1), at, bore-.04, length, axis=axis)

    if slug in ('hose-plug','blind-flange'):
        return
    if slug=='socket-end-cap':
        probe([0,0,d['Wall']+.01],d['Tube'],d['Depth']+1)
    elif group in ('hose-barbs','socket-fittings'):
        bore = d['Flow'] if 'Flow' in d else d.get('SmallTube',d['Tube'])-2*d['TubeWall']
        probe([0,0,0 if slug.endswith('elbow') else -60],bore,120)
        if slug.endswith(('tee','elbow','cross')):
            probe([bore/2,0,0],bore*.95,60,'X')
        if slug.endswith('cross'):
            probe([-60-bore/2,0,0],bore*.95,60,'X')
    elif group=='flanges':
        if 'Hose' in d:
            bore=d['Hose']*.72
        elif 'Bore' in d:
            bore=d['Bore']
        else:
            bore=d['Tube'] if slug=='slip-on-flange' else d['Tube']-2*d['Wall']
        probe([0,0,-40],bore,80)
    elif slug=='rectangular-reservoir':
        probe([0,0,d['Wall']+.95*d['Port']],d['Port'],d['Length'],'X')
    elif slug=='reservoir-lid':
        probe([d['Length']/4,0,-1],d['Filler'],d['Thickness']+2)
        probe([-d['Length']/4,0,-1],d['ReturnPort'],d['Thickness']+2)
    elif slug=='cylindrical-reservoir':
        probe([0,0,-d['Foot']-1],d['Drain'],d['Height'])
    elif slug=='filling-funnel':
        probe([0,0,-1],d['Spout']-2*d['Wall'],d['Height']+2)
    elif slug=='suction-strainer':
        probe([0,0,d['Wall']+.01],d['Hose']*.72,d['Length']+d['Reach']+2)
        probe([d['Hose']/2,0,d['Length']/2],d['Slot'],d['Diameter'],'X')
    elif slug=='distribution-block':
        z=d['Height']*.4
        probe([-100,0,z],d['Main']*.75,200,'X')
        for x in [-d['Pitch'],0,d['Pitch']]:
            probe([x,0,z+d['Main']*.375],d['Branch']*.72,d['Height'])
    elif slug=='spray-bar':
        bore=d['Tube']-2*d['Wall']
        probe([0,0,-1],bore,d['Length']-d['Wall']+.99)
        active=d['Length']-d['Wall']-d['Depth']
        count=int(active//d['Pitch'])
        for i in range(count):
            z=d['Depth']+active/2+(i-(count-1)/2)*d['Pitch']
            probe([bore/2,0,z],d['Jet'],d['Tube'],'X')
    assert p.steps, path
    p.add('inspect.interference')
    assert run(p.steps,'--in',path)[-1]['checked']==len(p.steps), path


def verify(group, slug, rows):
    folder = BASE/group/slug
    paths = {read(path)['configs']['active']:path for path in folder.rglob('*.sc')}
    expected = read(folder/'model.sc')['configs']['rows']
    assert len(paths) == len(rows)
    for row, dims in zip(expected,rows,strict=True):
        path = paths[row['name']]
        key = next(iter(dims))
        check = Part()
        for step in range(2):
            if step:
                check.add('parameters.change', name=key,expression=mm(dims[key]+.1))
            check.add('inspect.measure')
            check.add('inspect.interference')
        data = run(check.steps,'--in',path)
        volumes = []
        for report in data[::3]:
            assert len(report['bodies']) == 1 and not report.get('unmeasured_bodies'),path
            body = report['bodies'][0]
            assert body['closed'] and body['volume_mm3'] > 0 and body['kernel']['shells']==1,path
            volumes.append(body['volume_mm3'])
        assert not isclose(*volumes),path
        check_passages(path,group,slug,dims)


def generate(selected):
    index = {group:[] for group in GROUPS}
    for group,slug,name,make,rows,details in records():
        index[group].append(slug)
        if selected and slug not in selected and group not in selected:
            continue
        build('fluid/'+group,slug,name,make,rows,**details)
        verify(group,slug,rows)
    if all((BASE/g/k/'model.sc').exists() for g,ss in index.items() for k in ss):
        assert sum(map(len,index.values())) == len({x for slugs in index.values() for x in slugs}) == 28
        for group,slugs in index.items():
            name,desc = GROUPS[group]
            (BASE/group/'index.yml').write_text(f'name: {name}\ndescription: {desc}\nitems:\n'+
                                            ''.join('  - '+slug+'/item.yml\n' for slug in slugs))
        (BASE/'index.yml').write_text('name: Fluid routing\ndescription: Low-pressure coolant circuits, hose and tank fittings for nominal layout. No pressure ratings are implied.\ngroups:\n'+''.join('  - '+g+'/index.yml\n' for g in index))


def flange(d,style):
    b = 'Flange'
    p = Part(**d)
    if style == 'bulkhead':
        wrench(p,b,'Flats',0,'Thickness')
        p.cylinder('Wall barrel','Thread','Grip','-Grip','join')
        p.cylinder('Tube boss','Tube+2*Wall','Depth','Thickness','join')
        drill(p,b,[0,0,'-Grip-1 mm'],'Tube-2*Wall','Thickness+Grip+Depth+2 mm','Drain bore')
        drill(p,b,[0,0,'Thickness'],'Tube','Depth+1 mm','Tube seat')
        p.add('solid.thread',name='Mounting thread',face=[d['Thread']/2,0,-d['Grip']/2],modeled=False)
        return finish(p,b,'Brass')
    if style == 'oval':
        box(p,b,['-Pitch/2','-Width/2',0],'Pitch','Width','Thickness')
        for sign,label in [('-','Left'),('','Right')]:
            round_bar(p,b,[sign+'Pitch/2',0,0],'Width','Thickness',label+' ear')
            drill(p,b,[sign+'Pitch/2',0,-1],'Hole','Thickness+2 mm',label+' mounting hole')
    elif style == 'square':
        box(p,b,['-Side/2','-Side/2',0],'Side','Side','Thickness')
        for i,(x,y) in enumerate([('-','-'),('','-'),('',''),('-','')]):
            drill(p,b,[x+'Pitch/2',y+'Pitch/2',-1],'Hole','Thickness+2 mm',f'Mounting hole {i+1}')
    else:
        p.cylinder('Circular blank','Outside','Thickness',body_name=b)
        drill(p,b,['Pitch/2',0,-1],'Hole','Thickness+2 mm','Bolt hole')
        p.add('solid.pattern.circular',name='Four fixing holes',features=['Bolt hole'],axis='Z',count=4)
    if style=='tail':
        tail(p,b,'Hose stem','Thickness')
        p.bore('Reach+Thickness','Hose*.72')
    elif style=='groove':
        p.bore('Thickness')
        p.cylinder('Outer recess','GrooveOD','GrooveDepth+1 mm','Thickness-GrooveDepth','cut')
        # Restore a hollow land on the bore side of the channel.
        revolve(p,b,'Inner land',[('Thickness-GrooveDepth','Bore/2'),('Thickness-GrooveDepth','GrooveOD/2-GrooveWidth'),
                ('Thickness','GrooveOD/2-GrooveWidth'),('Thickness','Bore/2')])
    elif style!='blind':
        p.cylinder('Port boss','Tube+2*Wall','Rise','Thickness','join')
        if style=='slip':
            p.bore('Thickness+Rise','Tube')
        else:
            p.bore('Thickness+Rise','Tube-2*Wall')
            drill(p,b,[0,0,'Thickness'],'Tube','Rise+1 mm','Tube stop')
    return finish(p,b,'Aluminum')


def flange_records():
    blanks = [(50,36,5.5,6),(42,30,4.5,5),(62,46,6.6,8)]
    tubes = [(16,2,12),(12,1.5,10),(20,2,15)]
    for kind,slug,name,aliases,detail,use,note in [
            ('slip','slip-on-flange','Slip-on tube flange','slip on|приварний','A circular plate and raised hub with a continuous tube-size opening.',
             'Mount a tube passing through a tank wall or removable lid.','Tube sets the slip bore. Add clearance to suit the joint.'),
            ('blind','blind-flange','Blind cover flange','blanking plate|глухий','A solid cover with four through holes and no center opening.',
             'Close the matching circular port for a future connection.','Use Outside and Pitch to match the companion flange.'),
            ('tail','hose-tail-flange','Hose tail flange','barbed outlet|штуцер','A three-ridge tail opens directly through a round mounting plate.',
             'Take a flexible hose from a flat panel without an elbow.','Hose sets the relaxed hose bore and Reach sets the exposed stem.'),
            ('square','square-port-flange','Square socket flange','square port|квадратний','Square four-hole mount with a centered stepped tube seat.',
             'Route a tube through the face of a compact distribution box.','Pitch sets the distance between adjacent hole centers.'),
            ('oval','oval-port-flange','Two-bolt oval flange','two bolt pipe flange|овальний','Two rounded mounting ears flank a raised tube socket.',
             'Attach the port where the available mounting strip is narrow.','Pitch sets the distance between the two bolt centers.'),
            ('groove','ring-groove-flange','Face seal flange','o-ring groove|канавка ущільнювача','A through port surrounded by a flat-bottomed annular seal channel.',
             'Lay out an O-ring seat against a matching flat plate.','GrooveWidth is radial. Check seal compression and gland fill separately.'),
            ('bulkhead','tank-bulkhead','Tank wall socket','tank drain fitting|прохідний штуцер бака','A stepped socket with a hex shoulder and threaded through-wall stem.',
             'Place a tube connection through a reservoir wall. Add a retaining nut and gasket separately.','Grip sets the shank length. The thread is cosmetic.')]:
        options = {}
        seat = {'Bolt circle':'Pitch','Mounting hole':'Hole'}
        specs = {'Thickness':'Thickness','Material':'Aluminum'}
        if kind in ('square','oval'):
            options = {'Tube OD':'Tube'}
            seat = {'Hole spacing':'Pitch','Mounting hole':'Hole','Insertion depth':'Rise'}
            if kind=='square':
                rows=sizes('Tube Wall Rise Side Pitch Hole Thickness',
                           [(16,2,12,40,30,5.5,6),(12,1.5,10,32,24,4.5,5),(20,2,15,48,36,6.6,8)])
                specs['Side']='Side'
            else:
                rows=sizes('Tube Wall Rise Width Pitch Hole Thickness',
                           [(16,2,12,24,36,5.5,6),(12,1.5,10,20,30,4.5,5),(20,2,15,30,46,6.6,8)])
                specs['Width']='Width'
        elif kind=='bulkhead':
            rows=sizes('Tube Wall Depth Thread Flats Grip Thickness',
                       [(12,1.5,12,16,22,16,5),(16,2,15,20,27,20,6),(20,2,18,24,32,25,7)])
            options={'Tube OD':'Tube','Nut thread':lambda d:'M'+str(d['Thread'])}
            specs.update(Material='Brass')
            seat={'Panel hole':lambda d:mm(d['Thread']+.5),'Wrench flats':'Flats','Shank length':'Grip','Insertion depth':'Depth'}
        else:
            rows=sizes('Outside Pitch Hole Thickness',blanks)
            if kind=='slip':
                options['Tube OD']='Tube'
                specs['Boss height']='Rise'
                for row,(tube,wall,rise) in zip(rows,tubes):
                    row.update(Tube=tube,Wall=wall,Rise=rise)
            if kind=='tail':
                options['Hose ID']='Hose'
                specs['Tail length']='Reach'
                for row,(hose,reach) in zip(rows,[(10,20),(8,16),(12,23)]):
                    row.update(Hose=hose,Reach=reach)
            if kind=='groove':
                options['Bore']='Bore'
                seat.update({'Groove OD':'GrooveOD','Groove width':'GrooveWidth','Groove depth':'GrooveDepth'})
                for row,(bore,od,width,depth) in zip(rows,[(12,22,2.6,1.5),(9,18,2.3,1.35),(16,28,3.2,1.9)]):
                    row.update(Bore=bore,GrooveOD=od,GrooveWidth=width,GrooveDepth=depth)
            options['Flange OD']='Outside'
            note+=' Pitch is the four-hole bolt circle diameter.'
        yield 'flanges',slug,name,lambda d,k=kind:flange(d,k),rows,dict(
            options=options,specs=specs,seat=seat,description=detail,application=use,principle=note,
            keywords=aliases.split('|')+['fluid port','фланець','патрубок'])


def reservoir(d):
    p = Part(**d)
    lid = 'Filler' in d
    b = 'Lid' if lid else 'Reservoir'
    z = 0 if lid else 'Height-Thickness'
    box(p,b,['-Length/2','-Width/2',z],'Length','Width','Thickness')
    if lid:
        drill(p,b,['Length/4',0,-1],'Filler','Thickness+2 mm','Fill opening')
        drill(p,b,['-Length/4',0,-1],'ReturnPort','Thickness+2 mm','Return opening')
    else:
        lengths(p, OuterX='Length/2-Rim', OuterY='Width/2-Rim', Level='Wall+Port*.95')
        box(p,b,['-OuterX','-OuterY',0],'OuterX*2','OuterY*2','Height-Thickness','Vessel blank')
        box(p,b,['-OuterX+Wall','-OuterY+Wall','Wall'],'2*(OuterX-Wall)','2*(OuterY-Wall)',
            'Height','Open cavity','cut')
        round_bar(p,b,['OuterX',0,'Level'],'Port+2*Wall','Rim+Port*.5','Outlet boss','X')
        drill(p,b,['OuterX-Wall-1 mm',0,'Level'],'Port','Wall+Rim+Port*.5+2 mm','Outlet','X')
    for i,(x,y) in enumerate([('-','-'),('','-'),('',''),('-','')]):
        drill(p,b,[x+'(Length-Rim)/2',y+'(Width-Rim)/2',-1],'Hole',
              'Thickness+2 mm' if lid else 'Height+2 mm',f'Corner hole {i+1}')
    return finish(p,b,'Polypropylene')


def round_tank(d):
    p=Part(**d)
    b='Tank'
    p.cylinder('Body','Diameter','Height',body_name=b)
    p.cylinder('Top rim','Diameter+2*Wall','2*Wall','Height-2*Wall','join')
    p.cylinder('Foot','Diameter+2*Flare','Foot','-Foot','join')
    drill(p,b,[0,0,'Wall'],'Diameter-2*Wall','Height','Open top')
    drill(p,b,['Diameter/2+Flare/2',0,'-Foot-1 mm'],'Hole','Foot+2 mm','Foot hole')
    p.add('solid.pattern.circular',name='Mounting points',features=['Foot hole'],axis='Z',count=4)
    drill(p,b,[0,0,'-Foot-1 mm'],'Drain','Foot+Wall+2 mm','Bottom drain')
    return finish(p,b,'Polypropylene')


def funnel(d):
    p=Part(**d)
    revolve(p,'Funnel','Spout and cone',[(0,'Spout/2-Wall'),(0,'Spout/2'),('Neck','Spout/2'),
            ('Height-Wall*2','Mouth/2+Wall'),('Height-Wall*2','Mouth/2+Wall*2'),
            ('Height','Mouth/2+Wall*2'),('Height','Mouth/2'),
            ('Neck+Wall/2','Spout/2-Wall')],op='new')
    return finish(p,'Funnel','Polypropylene')


def basket(d):
    b='Strainer'
    p=Part(**d, Stem='Hose*.72', Land='Wall*2')
    p.cylinder('Basket blank','Diameter','Length',body_name=b)
    # Open from the top before joining the roof to avoid an enclosed pocket.
    drill(p,b,[0,0,'Wall'],'Diameter-2*Wall','Length','Core')
    p.cylinder('Roof','Diameter','Wall','Length','join')
    tail(p,b,'Hose connection','Length+Wall')
    drill(p,b,[0,0,'Length-1 mm'],'Stem','Reach+Wall+2 mm','Pickup')
    box(p,b,['Diameter/2-2*Wall','-Slot/2','Land'],'3*Wall','Slot','Length-2*Land','Inlet slit','cut')
    p.add('solid.pattern.circular', name='Inlet array', features=['Inlet slit'], count=12, axis='Z')
    return finish(p,b,'Polypropylene')


def manifold(d):
    b='Manifold'
    p=Part(**d, Length='2*Pitch+4*Main', Level='Height*.4', Side='Width/2')
    box(p,b,['-Length/2','-Side',0],'Length','Width','Height')
    drill(p,b,['-Length/2-1 mm',0,'Level'],'Main*.75','Length+2 mm','Gallery','X')
    for sign,side in [('-','Inlet'),('','Outlet')]:
        x='-Length/2-1 mm' if sign else 'Length/2-Main'
        drill(p,b,[x,0,'Level'],'Main','Main+1 mm',side+' seat','X')
        # Mounting holes are offset from both the gallery and the outermost branches.
        drill(p,b,[sign+'(Pitch+Main*0.6)','Side*.7',-1],'Hole','Height+2 mm',side+' fixing')
    for i,x in enumerate(['-Pitch',0,'Pitch']):
        drill(p,b,[x,0,'Level'],'Branch*.72','Height','Branch '+str(i+1))
        drill(p,b,[x,0,'Height-Depth'],'Branch','Depth+1 mm','Seat '+str(i+1))
    return finish(p,b,'Aluminum')


def spray_bar(d):
    b='Return tube'
    p=Part(**d, Flow='Tube-2*Wall', Active='Length-Depth-Wall')
    p.cylinder('Closed tube','Tube','Length',body_name=b)
    p.cylinder('Inlet collar','Tube+2*Wall','Depth+Wall',0,'join')
    drill(p,b,[0,0,-1],'Flow','Length-Wall+1 mm','Axial passage')
    drill(p,b,[0,0,-1],'Tube','Depth+1 mm','Feed socket')
    p.add('parameters.add',name='Count',unit='',expression='max(2,floor(Active/Pitch))')
    lengths(p, First='Depth+(Active-(Count-1)*Pitch)/2')
    drill(p,b,[0,0,'First'],'Jet','Tube/2+1 mm','Jet hole','X')
    p.add('solid.pattern.rectangular',name='Jet row',features=['Jet hole'],count1='Count',
          dir1=[0,0,1],spacing1='Pitch')
    return finish(p,b,'Polypropylene')


def tank_records():
    outlines=[(140,90,10,4.5,4),(100,75,8,3.5,3),(210,140,12,5.5,5)]
    for lid in (False,True):
        rows=sizes('Length Width Rim Hole Thickness',outlines)
        for row,(height,wall,port,filler) in zip(rows,[(85,3,12,27),(65,2.5,10,21),(125,4,16,33)]):
            if lid:
                row.update(Filler=filler, ReturnPort=port)
            else:
                row.update(Height=height, Wall=wall, Port=port)
        seat={'Length pitch':lambda d:mm(d['Length']-d['Rim']),'Width pitch':lambda d:mm(d['Width']-d['Rim']),
              'Mounting hole':'Hole'}
        if lid:
            seat.update({'Fill opening':'Filler','Return opening':'ReturnPort'})
        else:
            seat['Drain bore']='Port'
        slug='reservoir-lid' if lid else 'rectangular-reservoir'
        yield 'tanks',slug,'Two-port reservoir lid' if lid else 'Rectangular coolant reservoir',reservoir,rows,dict(
            options={'Length':'Length','Width':'Width',**({'Thickness':'Thickness'} if lid else {'Height':'Height'})},
            specs={'Material':'Polypropylene','Rim width':'Rim'},seat=seat,
            application='Fit the matching reservoir lid over the tank and align all four mounting holes.',
            description='Flat cover with separate fill and return openings.' if lid else
                        'Open tank with an overhanging mounting rim and a bored side outlet.',
            principle='Length and Width refer to the outer rim. Corner fasteners sit half a rim width from each edge. '
                      'Keep both hole pitches identical on the tank and lid.',
            keywords=['coolant','tank','резервуар','бачок','охолодження','кришка' if lid else 'бак'])
    yield 'tanks','cylindrical-reservoir','Cylindrical drain tank',round_tank,sizes(
        'Diameter Height Wall Drain Flare Foot Hole',[(60,90,3,12,12,5,5.5),(40,75,2,8,9,4,4.5),(85,120,4,16,14,6,6.6)]),dict(
        options={'Diameter':'Diameter','Height':'Height'}, specs={'Material':'Polypropylene','Wall':'Wall','Foot height':'Foot'},
        seat={'Drain bore':'Drain','Bolt circle':lambda d:mm(d['Diameter']+d['Flare']),'Mounting hole':'Hole'},
        description='An open vessel with an enlarged top lip and a four-hole mounting foot.',
        application='Collect return liquid above a matching drain cutout in the base.',
        principle='Height starts at the top of the foot. Drain cuts through the floor and the foot.',
        keywords=['reservoir','coolant','резервуар','циліндричний бак','зливний бачок'])
    yield 'tanks','filling-funnel','Filling funnel',funnel,sizes(
        'Mouth Height Spout Neck Wall',[(60,80,12,32,1.5),(40,55,8,24,1),(90,105,16,42,2)]),dict(
        options={'Mouth ID':'Mouth','Spout OD':'Spout'},specs={'Material':'Polypropylene','Height':'Height','Spout length':'Neck'},
        seat={'Outlet bore':lambda d:mm(d['Spout']-2*d['Wall'])},
        description='Open conical funnel with a stiffened rim and an integral straight spout.',
        application='Allow space for refilling a reservoir under a removable service cover.',
        principle='Mouth sets the clear inlet diameter. Keep Neck shorter than Height and Spout greater than twice Wall.',
        keywords=['fill cone','лійка','воронка','заливна горловина'])
    yield 'tanks','suction-strainer','Slotted suction strainer',basket,sizes(
        'Diameter Length Slot Wall Hose Reach',[(24,32,2,2,8,16),(18,25,1.5,1.5,6,13),(30,42,2.5,2.5,10,20)]),dict(
        options={'Hose ID':'Hose','Diameter':'Diameter'},specs={'Material':'Polypropylene','Slot width':'Slot','Basket length':'Length'},
        seat={'Tail length':'Reach','Suction bore':lambda d:mm(d['Hose']*.72)},
        description='Closed-bottom basket with twelve longitudinal inlet windows and a hose tail.',
        application='Check pickup clearance in a small liquid reservoir.',
        principle='Length excludes the roof and tail. Slot controls each inlet width. The layout has no filter mesh.',
        keywords=['pickup','strainer basket','фільтр','забірник','штуцер','сітчастий фільтр'])
    yield 'tanks','distribution-block','Three-outlet manifold',manifold,sizes(
        'Pitch Main Branch Width Height Hole Depth',[(22,12,8,28,26,4.5,9),(16,10,6,22,22,3.5,7),(28,16,10,34,32,5.5,11)]),dict(
        options={'Main tube OD':'Main','Branch OD':'Branch'},specs={'Material':'Aluminum','Height':'Height','Width':'Width',
                 'Overall length':lambda d:mm(2*d['Pitch']+4*d['Main'])},
        seat={'Port spacing':'Pitch','Branch depth':'Depth','Mounting hole':'Hole'},
        description='A straight through gallery feeds three stepped sockets. Two offset holes take mounting screws.',
        application='Route a coolant feed along a frame and tee off into three parallel paths.',
        principle='Pitch sets outlet spacing. Main and Branch set tube outside diameters. The end sockets are one main diameter deep.',
        keywords=['distribution block','coolant rail','колектор','розподільник','гребінка'])
    yield 'tanks','spray-bar','Perforated return bar',spray_bar,sizes(
        'Length Tube Wall Depth Pitch Jet',[(140,12,1.5,12,15,2.5),(100,10,1,10,12,2),(200,16,2,15,18,3)]),dict(
        options={'Tube OD':'Tube','Length':'Length'},specs={'Material':'Polypropylene','Wall':'Wall','Jet diameter':'Jet',
            'Outlet count':lambda d:str(int((d['Length']-d['Depth']-d['Wall'])//d['Pitch']))},
        seat={'Feed socket depth':'Depth','Outlet pitch':'Pitch'},
        description='A blind return tube with an enlarged inlet socket and a row of radial holes.',
        application='Arrange a distributed return above a coolant sump or wash tray.',
        principle='Length includes the feed socket. Keep room for at least two pitches between the socket and closed tip. '
                  'The outlet row stays centered as Length changes.',
        keywords=['spray bar','return pipe','зрошувач','розпилювальна трубка','зворотна труба'])


if __name__ == '__main__':
    generate(sys.argv[1:])
