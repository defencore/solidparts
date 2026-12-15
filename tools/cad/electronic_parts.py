"""Editable electronics for enclosure layout. Run with optional subgroup or item IDs.

RAYON_NUM_THREADS=1 python3 tools/cad/electronic_parts.py [--verify] [item ...]
All sizes are nominal layout examples, not component procurement specifications.
"""
import os
import sys
from math import isclose, pi

from component import build
from configure_pairs import read
from enclosure_parts import box, drill, round_bar
from hardware import mm
from motion import CHROME, Part, ROOT, run
from special_bearings import polymer

os.environ.setdefault('RAYON_NUM_THREADS', '1')
BASE = ROOT.parent / 'electronics'
BLACK, GREEN, GOLD = '#393f49', '#27795d', '#dfa844'
GROUPS = {
    'boards': ('Circuit boards', 'Drilled PCB outlines for checking standoff patterns, clearances and openings.'),
    'packages': ('Electronic packages', 'Through-hole and surface-mount component bodies with leads or contact pads.'),
    'connectors': ('Board connectors', 'Check pin spacing, socket cavities and clearance between circuit boards.'),
    'cooling': ('Passive cooling', 'Heat sinks and interface pads for assemblies with limited clearance.'),
}
ITEMS = {key: [] for key in GROUPS}
SELECT = set(sys.argv[1:]) - {'--verify'}


def board_area(d):
    """Independent area check, including every patterned and slotted opening."""
    hole = pi*d['Hole']**2/4
    if 'Diameter' in d:
        return (pi*(d['Diameter']**2-d.get('Opening',0)**2)/4
                - hole*(4 if 'Opening' in d else 3))
    area = d['Length']*d['Width']
    if 'Leg' in d:
        return area-(d['Length']-d['Leg'])*(d['Width']-d['Leg'])-3*hole
    if 'Columns' in d:
        return area-d['Columns']*d['Rows']*hole
    return area-4*(hole+d['Hole']*d.get('Travel',0))


def dimensions(path):
    doc = read(path)
    inputs = {col['param'] for col in doc['configs']['columns']}
    return {p['name']:float(p['expr'].split()[0]) for p in doc['params'] if p['name'] in inputs}


def validate(path, key, count, group):
    d = dimensions(path)
    value = d[key]
    test = Part()
    for change in (False, True):
        if change:
            test.add('parameters.change', changes={key:mm(value*1.08)})
        test.add('inspect.measure')
        test.add('inspect.interference')
    before, clear, _, after, updated = run(test.steps, '--in', path)
    # motion.run rejects all intersections and incomplete interference checks.
    for state, report in [(before,clear),(after,updated)]:
        assert state['body_count'] == report['checked'] == count, path
        assert not state.get('unmeasured_bodies'), path
        assert all(b['closed'] and b['volume_mm3'] > 0 for b in state['bodies']), path
    volumes = lambda state: sum(b['volume_mm3'] for b in state['bodies'])
    assert abs(volumes(before)-volumes(after)) > 1e-7, (path,key)
    if group == 'boards':
        expected = board_area(d)*d['Thickness']
        assert isclose(volumes(before),expected,rel_tol=1e-5), (path,expected,volumes(before))
        assert isclose(volumes(after),expected*1.08,rel_tol=1e-5), path


def verify_connectors():
    # Compare the actual pin and socket presets. Gauges exist only in memory.
    folder = BASE/'connectors'
    pins = {d['Pitch']:d for d in map(dimensions,(folder/'pin-header').rglob('*.sc'))}
    for slug,positions,bodies in [('socket-header',4,5),('stacking-header',6,7),('jumper-shunt',2,2)]:
        for path in (folder/slug).rglob('*.sc'):
            d = dimensions(path)
            male = pins[d['Pitch']]
            side,reach = male['Pin'],male['Reach']
            assert reach <= d['Depth'] and side < d['Opening'], path
            z = 0 if slug == 'jumper-shunt' else d['Height']-reach
            p = Part()
            for i in range(positions):
                x = (i-(positions-1)/2)*d['Pitch']
                box(p,'Gauge '+str(i+1),[x-side/2,-side/2,z],side,side,reach)
            p.add('inspect.interference')
            assert run(p.steps,'--in',path)[-1]['checked'] == positions+bodies, path


def family(group, slug, name, make, dims, samples, options, specs, seat, count, edit,
           description, application, principle, keywords, **kwargs):
    ITEMS[group].append(slug)
    if SELECT and not SELECT.intersection((group,slug)):
        return
    print(slug, flush=True)
    rows = [dict(zip(dims.split(), row, strict=True)) for row in samples]
    if '--verify' not in sys.argv:
        build('electronics/'+group,slug,name,make,rows,options=options,specs=specs,seat=seat,
              bodies=count,description=description,application=application,principle=principle,
              keywords=keywords,**kwargs)
    files = sorted((BASE/group/slug).rglob('*.sc'))
    assert len(files) == len(rows), slug
    for path in files:
        validate(path,edit,count,group)


def grid(p, name, features, columns, dx, rows=None, dy=None):
    args = dict(dir2=[0,1,0], count2=rows, spacing2=dy) if rows else {}
    p.add('solid.pattern.rectangular', name=name, features=features, dir1=[1,0,0],
          count1=columns, spacing1=dx, **args)


def pcb(d):
    p = Part(**d)
    for step in p.steps:
        if step['params']['name'] in ('Columns','Rows'):
            step['params']['unit'] = ''
    if 'Diameter' in d:
        p.cylinder('Disk','Diameter','Thickness',body_name='Board')
        if 'Opening' in d:
            p.bore('Thickness','Opening')
        drill(p,'Board',['BoltCircle/2',0,-1],'Hole','Thickness+2 mm','Mounting hole')
        p.add('solid.pattern.circular',name='Fixing circle',features=['Mounting hole'],
              axis='Z',count=4 if 'Opening' in d else 3)
    else:
        box(p,'Board',['-Length/2','-Width/2',0],'Length','Width','Thickness')
        if 'Columns' in d:
            drill(p,'Board',['-(Columns-1)*Pitch/2','-(Rows-1)*Pitch/2',-1],
                  'Hole','Thickness+2 mm','Lead hole')
            grid(p,'Prototype grid',['Lead hole'],'Columns','Pitch','Rows','Pitch')
        elif 'Leg' in d:
            box(p,'Board',['-Length/2+Leg','-Width/2+Leg',-1],'Length','Width','Thickness+2 mm',
                'Corner clearance','cut')
            for i,(x,y) in enumerate([('-Length/2+Leg/2','-Width/2+Leg/2'),
                                      ('Length/2-Leg/2','-Width/2+Leg/2'),
                                      ('-Length/2+Leg/2','Width/2-Leg/2')]):
                drill(p,'Board',[x,y,-1],'Hole','Thickness+2 mm','Leg fixing '+str(i+1))
        elif 'Travel' in d:
            box(p,'Board',['-(PitchX+Travel)/2','-(PitchY+Hole)/2',-1],'Travel','Hole',
                'Thickness+2 mm','Slot web','cut')
            for side,x in [('Left','-(PitchX+Travel)/2'),('Right','(-PitchX+Travel)/2')]:
                drill(p,'Board',[x,'-PitchY/2',-1],'Hole','Thickness+2 mm',side+' end')
            grid(p,'Four slots',['Slot web','Left end','Right end'],2,'PitchX',2,'PitchY')
        else:
            p.add('parameters.add',name='InsetX',expression='(Width-PitchY)/2',favorite=True,
                  comment='Distance from the left edge to the first mounting column.')
            drill(p,'Board',['-Length/2+InsetX','-PitchY/2',-1],'Hole','Thickness+2 mm','Standoff')
            grid(p,'Four fixings',['Standoff'],2,'PitchX',2,'PitchY')
    polymer(p,['Board'],'Glass epoxy',GREEN,1.85)
    return p


def boards():
    def board(slug,name,fields,rows,options,seat,description,use,guide,words,**kw):
        family('boards',slug,name,pcb,fields,rows,options,{'Thickness':'Thickness','Material':'FR-4'},
               seat,1,'Thickness',description,use,guide,['PCB','плата','друкована плата']+words,
               source='Custom',**kw)
    xy = {'Length':'Length','Width':'Width'}
    holes = {'Hole diameter':'Hole','Spacing X':'PitchX','Spacing Y':'PitchY'}
    board('rectangular-pcb','Four-post rectangular PCB','Length Width PitchX PitchY Hole Thickness',
          [(85,56,58,49,2.7,1.6),(65,30,58,23,2.7,1.6),(40,30,33,23,3.2,1.6),
           (100,80,90,70,3.2,1.6),(160,100,150,90,3.2,1.6)],xy,
          {**holes,'Left margin':lambda d:mm((d['Width']-d['PitchY'])/2)},
          'Rectangular board blank with four through holes and a configurable left margin.',
          'Place a board on standoffs in a controller box.',
          'PitchX and PitchY are center distances. InsetX locates the first column from the left edge. '
          'Its default matches the top margin, leaving extra room on the right of the 85 × 56 mm board.',
          ['controller board','прямокутна плата'])
    for ring in (False,True):
        board('annular-pcb' if ring else 'circular-pcb','Annular PCB' if ring else 'Circular PCB',
              'Diameter BoltCircle Hole Thickness'+(' Opening' if ring else ''),
              [(60,48,3.2,1.6,32),(40,32,2.7,1.2,20),(90,76,3.2,1.6,55)] if ring else
              [(40,32,2.7,1.6),(25,19,2.2,1.2),(60,50,3.2,1.6),(80,68,3.2,1.6)],
              {'Diameter':'Diameter'}, {'Hole diameter':'Hole','Bolt circle':'BoltCircle',
                  **({'Clear aperture':'Opening'} if ring else {})},
              'Ring board with an open center and four mounting holes.' if ring else
              'Round board with three through holes spaced at 120 degrees.',
              'Leave a free passage for a spindle or lens.' if ring else 'Fit a board inside a cylindrical case.',
              'BoltCircle is the diameter through the hole centers. Keep clear of both edges.' if ring else
              'The first hole lies on the positive X axis. BoltCircle sets the diameter of the mounting pattern.',
              ['ring board','кільцева плата'] if ring else ['round board','кругла плата'])
    board('corner-pcb','L-shaped corner PCB','Length Width Leg Hole Thickness',
          [(60,40,15,3.2,1.6),(40,35,12,2.7,1.2),(90,60,20,3.2,1.6)],xy,
          {'Arm width':'Leg','Hole diameter':'Hole'},
          'An L-shaped board with a fixing hole at the elbow and at each free end.',
          'Route electronics around an enclosure recess or a display.',
          'Leg changes both arm widths and moves the mounting centers along the arm centerlines.',
          ['L board','кутова плата'])
    board('perfboard','Perforated prototype board','Length Width Pitch Columns Rows Hole Thickness',
          [(30,20,2.54,10,6,1,1.6),(20,15,2.54,6,4,1,1.6),(40,25,2.54,14,8,1,1.6)],xy,
          {'Lead grid':'Pitch','Hole diameter':'Hole','Holes':lambda d:f"{d['Columns']} × {d['Rows']}"},
          'Prototype board with a centered rectangular grid of drilled lead holes.',
          'Check header alignment and room for prototype circuits.',
          'Use whole numbers for Columns and Rows. Keep the span plus one hole diameter within each edge. Copper is omitted.',
          ['perf board','prototyping','макетна плата'],units={'Columns':'','Rows':''})
    board('slotted-pcb','PCB with adjustment slots','Length Width PitchX PitchY Hole Travel Thickness',
          [(60,40,45,30,3.2,6,1.6),(40,20,29,13,2.7,4,1.2),(100,50,80,40,3.2,10,1.6)],xy,
          {**holes,'Slot travel':'Travel'},
          'Four parallel capsule slots allow horizontal alignment on fixed posts.',
          'Align board-edge connectors to openings in a faceplate.',
          'Travel is the distance between the two semicircular ends. The total slot length is Travel plus Hole.',
          ['adjustable board','плата з пазами'])


def main(groups):
    for group, generate in groups.items():
        generate()
        if '--verify' in sys.argv or (SELECT and not SELECT.intersection([group,*ITEMS[group]])):
            continue
        folder = BASE/group
        folder.mkdir(exist_ok=True)
        title,summary = GROUPS[group]
        (folder/'index.yml').write_text(f'name: {title}\ndescription: {summary}\nitems:\n'+
                                        ''.join(f'  - {slug}/item.yml\n' for slug in ITEMS[group]))


def sink(d):
    p = Part(**d)
    if 'Diameter' in d:
        p.cylinder('Spreader','Diameter','Base',body_name='Sink')
        round_bar(p,'Sink',[0,0,'Base'],'Core','Height-Base','Center hub')
        box(p,'Sink',['Core/3','-Fin/2','Base'],'Diameter/2-Core/3-Fin/4','Fin','Height-Base','Radial plate')
        p.add('solid.pattern.circular',name='Twelve plates',features=['Radial plate'],axis='Z',count=12)
        p.bore('Height','Hole')
    elif 'Flange' in d:
        # Vertical tab and two parallel flanges, facing the rear of the board.
        box(p,'Sink',['-Width/2',0,0],'Width','Wall','Height')
        for x,name in [('-Width/2','Left'),('Width/2-Wall','Right')]:
            box(p,'Sink',[x,'Wall',0],'Wall','Flange-Wall','Height',name+' return')
        drill(p,'Sink',[0,-1,'HoleHeight'],'Hole','Wall+2 mm','Device mounting','Y')
    elif 'Base' in d:
        box(p,'Sink',['-Length/2','-Width/2',0],'Length','Width','Base')
        if 'Pin' in d:
            round_bar(p,'Sink',['-Length*0.4','-Width*0.4','Base'],'Pin','Height-Base','Pin fin')
            grid(p,'Twenty-five pins',['Pin fin'],5,'Length/5',5,'Width/5')
        else:
            box(p,'Sink',['-Length/2','-Width/2','Base'],'Fin','Width','Height-Base','Plate')
            grid(p,'Seven plates',['Plate'],7,'(Length-Fin)/6')
    else:
        box(p,'Pad',['-Length/2','-Width/2',0],'Length','Width','Thickness')
        polymer(p,['Pad'],'Silicone rubber','#6ab5e0',2.1)
        return p
    p.finish('Sink','#899bb2',material='Aluminum')
    return p


def cooling():
    def part(slug,name,fields,rows,options,spec,seat,desc,use,guide,words,key='Height'):
        family('cooling',slug,name,sink,fields,rows,options,spec,seat,1,key,desc,use,guide,
               ['охолодження','thermal management']+words)
    rect = {'Length':'Length','Width':'Width','Height':'Height'}
    base = {'Base thickness':'Base','Material':'Aluminum'}
    part('plate-fin-heatsink','Parallel plate heat sink','Length Width Height Base Fin',
         [(25,25,10,2,1.5),(14,14,6,1.5,.9),(40,40,20,3,2),(60,40,25,4,3)],rect,base,
         {'Fin thickness':'Fin','Fin pitch':lambda d:mm((d['Length']-d['Fin'])/6)},
         'Flat mounting base with seven straight fins and six open airflow channels.',
         'Allow space over a power module and along the direction of airflow.',
         'Length spans the fin array. Width runs along the channels. Height includes the base.',
         ['extruded heatsink','heat sink','ребристий радіатор'])
    part('pin-fin-heatsink','Pin-fin heat sink','Length Width Height Base Pin',
         [(20,20,10,2,2.4),(12,12,6,1.5,1.5),(30,30,15,3,3),(40,40,20,4,4)],rect,base,
         {'Pin diameter':'Pin','Pin spacing':lambda d:mm(d['Length']/5)},
         'Five rows of five cylindrical fins on a continuous base.',
         'Check clearance where air can enter from several sides.',
         'Pin sets the post diameter. Keep it below one fifth of both base dimensions.',
         ['pin cooler','heatsink','голчастий радіатор'])
    part('radial-heatsink','Radial fin heat sink','Diameter Height Core Base Hole Fin',
         [(40,18,14,3,4.3,1.6),(25,10,10,2,3.2,1),(60,25,20,4,5.3,2)],
         {'Diameter':'Diameter','Height':'Height'}, {**base,'Hub diameter':'Core'},
         {'Mounting hole':'Hole','Fin thickness':'Fin'},
         'Circular spreader with twelve radial plates and a drilled central hub.',
         'Fit a round heat sink to a central post inside a cylindrical enclosure.',
         'Diameter controls the base. Core sets the hub diameter. Keep Hole smaller than Core.',
         ['radial heatsink','радіальний радіатор'])
    part('u-channel-heatsink','U-channel transistor heat sink','Width Height Flange Wall Hole HoleHeight',
         [(19,25,13,1.5,3.5,13),(16,20,10,1.2,3.5,12),(25,38,20,2,3.5,20)],
         {'Width':'Width','Height':'Height'},{'Depth':'Flange','Wall thickness':'Wall','Material':'Aluminum'},
         {'Tab hole':'Hole','Hole height':'HoleHeight'},
         'Vertical mounting plate with a transistor fixing hole and two rear fins.',
         'Plan the mounting height of a bolt-on power device and its clearance from nearby components.',
         'HoleHeight is measured from the lower edge. Flange includes the wall. Bends have square corners.',
         ['TO-220 heatsink','радіатор транзистора'])
    part('thermal-pad','Thermal interface pad','Length Width Thickness',
         [(20,20,1),(10,10,.5),(15,15,1),(20,20,1.5),(30,30,2),(100,100,1)],
         {'Length':'Length','Width':'Width','Thickness':'Thickness'},
         {'Material':'Silicone rubber'},{'Contact area':lambda d:f"{d['Length']*d['Width']} mm²"},
         'Rectangular gap filler with flat contact faces.',
         'Reserve interface space between a component and a heat spreader.',
         'Thickness sets the modeled gap. Use the installed thickness to represent compression in a stack.',
         ['gap filler','термопрокладка'],'Thickness')


def molded(p,body='Case'):
    polymer(p,[body],'Molding compound',BLACK,1.85)


def axial(d):
    p = Part(**d)
    round_bar(p,'Element',['-Length/2',0,0],'Diameter','Length',axis='X')
    polymer(p,['Element'],'Coated ceramic','#7cabc5',2.8)
    for side,cap,lead in [('Left','-Length/2-Cap','-Length/2-Cap-LeadLength'),
                          ('Right','Length/2','Length/2+Cap')]:
        round_bar(p,side,[cap,0,0],'Diameter*1.08','Cap',axis='X')
        round_bar(p,side,[lead,0,0],'Wire','LeadLength',side+' wire','X')
    p.finish(['Left','Right'],CHROME,material='Copper')
    return p


def two_leads(d):
    p = Part(**d)
    if 'Diameter' in d:
        round_bar(p,'Can',[0,0,0],'Diameter','Height-0.3 mm')
        p.add('solid.torus',name='Crimp',operation='cut',major='Diameter/2',minor='Diameter*0.045',
              center=[0,0,'Diameter*0.17'],targets=['Can'])
        p.finish('Can','#285c93',material='Aluminum')
        round_bar(p,'Lid',[0,0,'Height-0.3 mm'],'Diameter*0.85',.3)
        for i,(x,y,l,w) in enumerate([('-.27*Diameter',-.06,'.54*Diameter',.12),
                                      (-.06,'-.27*Diameter',.12,'.54*Diameter')]):
            box(p,'Lid',[x,y,'Height-0.1 mm'],l,w,.2,'Vent '+str(i+1),'cut')
        p.finish('Lid',CHROME,material='Aluminum')
    elif 'Rim' in d:
        for suffix,w,z,h,op in [('Flange','Width',0,'Rim',None),
                                ('Cover','Width-0.6 mm','Rim','Height-Rim','Cover')]:
            box(p,'Can',['-(Length-Width)/2','-('+w+')/2',z],'Length-Width',w,h,op)
            for name,x in [('Left','-(Length-Width)/2'),('Right','(Length-Width)/2')]:
                round_bar(p,'Can',[x,0,z],w,h,name+' '+suffix)
        p.finish('Can',CHROME)
    else:
        box(p,'Case',['-Length/2','-Width/2',0],'Length','Width','Height')
        polymer(p,['Case'],'Encapsulation','#346caa',1.4)
    for name,x in [('Left','-Pitch/2'),('Right','Pitch/2')]:
        round_bar(p,name,[x,0,'-LeadLength'],'Wire','LeadLength')
    p.finish(['Left','Right'],CHROME,material='Copper')
    return p


def ic(d):
    # Lead shoulder leaves the case at mid-height. SOIC feet extend outward.
    p = Part(**d, Shoulder='Lift+Height/2-Stock/2')
    box(p,'Case',['-Length/2','-Width/2','Lift'],'Length','Width','Height')
    drill(p,'Case',['-Length*0.37','-Width*0.32','Lift+Height-0.14 mm'],'Width*.12',1,'Pin one dot')
    molded(p)
    leads=[]
    for row in range(2):
        y = 'Rows/2-Stock/2' if row else '-Rows/2-Stock/2'
        top = 'Width/2' if row else y
        for i in range(4):
            name = 'Lead '+str(8-i if row else i+1)
            leads.append(name)
            x = f'Pitch*{i-1.5}-PinWidth/2'
            box(p,name,[x,top,'Shoulder'],'PinWidth','(Rows-Width+Stock)/2','Stock')
            z = '-Tail' if 'Tail' in d else '0 mm'
            box(p,name,[x,y,z],'PinWidth','Stock','Shoulder-('+z+')',name+' drop')
            if 'Foot' in d:
                start = 'Rows/2+Stock/2' if row else '-Rows/2-Stock/2-Foot'
                box(p,name,[x,start,0],'PinWidth','Foot','Stock',name+' toe')
    p.finish(leads,CHROME,material='Copper')
    return p


def transistor(d):
    p = Part(**d)
    box(p,'Case',['-Width/2','Tab',0],'Width','Depth-Tab','BodyHeight')
    molded(p)
    box(p,'Metal tab',['-Width/2',0,0],'Width','Tab','Height')
    drill(p,'Metal tab',[0,-1,'HoleHeight'],'Hole','Tab+2 mm','Tab fixing','Y')
    p.finish('Metal tab',CHROME,material='Copper')
    for i in range(3):
        x=f'{i-1}*Pitch'
        name='Lead '+str(i+1)
        box(p,name,[x+'-PinWidth/2','Depth*.65-0.2 mm','-Tail'],'PinWidth',.4,'Tail')
        box(p,name,[x+'-0.65 mm','Depth*.65-0.2 mm',-2],1.3,.4,2,name+' shoulder')
    p.finish(['Lead 1','Lead 2','Lead 3'],CHROME,material='Copper')
    return p


def chip(d):
    p = Part(**d)
    if 'Coil' in d:
        box(p,'Core',['-Length/2','-Width/2','Stock'],'Length','Width','Height-Stock')
        molded(p,'Core')
        drill(p,'Core',[0,0,'Height*0.7'],'Coil','Height','Drum pocket')
        round_bar(p,'Winding',[0,0,'Height*0.7'],'Coil','Height*.3')
        p.finish('Winding','#707b89',material='Steel')
    else:
        box(p,'Core',['-Length/2+End','-Width/2+Stock','Stock'],'Length-2*End','Width-2*Stock','Height-2*Stock')
        polymer(p,['Core'],'Ceramic','#59636e',3.5)
    for name,x in [('Left','-Length/2'),('Right','Length/2-End')]:
        box(p,name,[x,'-Width/2',0],'End','Width','Stock' if 'Coil' in d else 'Height')
    p.finish(['Left','Right'],CHROME,material='Copper')
    return p


def quad(d):
    p = Part(**d)
    box(p,'Case',['-Side/2','-Side/2','Stock'],'Side','Side','Height-Stock')
    drill(p,'Case',['-Side*.35','-Side*.35','Height-.08 mm'],'Side*.1',1,'Pin one dot')
    molded(p)
    box(p,'Exposed pad',['-Pad/2','-Pad/2',0],'Pad','Pad','Stock')
    pads=['Exposed pad']
    for edge in range(4):
        fixed = '-Side/2' if edge<2 else 'Side/2-End'
        for i in range(4):
            name = 'Pad '+str(edge*4+i+1)
            pads.append(name)
            xy = [fixed,f'Pitch*{i-1.5}-PinWidth/2']
            sizes = ['End','PinWidth']
            if edge%2:
                xy.reverse()
                sizes.reverse()
            box(p,name,[*xy,0],*sizes,'Stock')
    p.finish(pads,CHROME,material='Copper')
    return p


def packages():
    def package(*args):
        family('packages',*args)
    straight = {'Lead spacing':'Pitch','Wire diameter':'Wire','Lead length':'LeadLength'}
    lw = {'Length':'Length','Width':'Width','Height':'Height'}
    package('axial-resistor','Axial lead resistor',axial,'Length Diameter Cap Wire LeadLength',
            [(5.2,2.3,.55,.55,25),(2.6,1.7,.35,.45,20),(7.5,3.1,.75,.65,25),(10,4.1,.8,.8,28)],
            {'Body length':lambda d:mm(d['Length']+2*d['Cap']),'Diameter':'Diameter'},
            {'End cap':'Cap'},{'Wire diameter':'Wire','Free lead':'LeadLength'},3,'LeadLength',
            'Cylindrical resistor body between two capped axial leads.',
            'Check lead forming space and the axial envelope of an unbent resistor.',
            'Length measures the ceramic center. Add a Cap and LeadLength at each end for the overall span.',
            ['through hole','THT','axial resistor','резистор','осьовий'])
    package('radial-capacitor','Radial electrolytic capacitor',two_leads,'Diameter Height Pitch Wire LeadLength',
            [(8,12,3.5,.6,7),(5,11,2,.5,7),(6.3,11,2.5,.5,7),(10,16,5,.6,8),(12.5,20,5,.8,8),(16,25,7.5,.8,10)],
            {'Diameter':'Diameter','Height':'Height'},{'Can':'Aluminum'},straight,4,'LeadLength',
            'Cylindrical can with a crimped base, scored lid and two radial wires.',
            'Check clearance to covers and nearby parts around a tall capacitor.',
            'Height includes the vented lid. LeadLength starts at the base. Both leads are trimmed equally.',
            ['electrolytic','capacitor','електролітичний конденсатор','конденсатор'])
    package('film-capacitor','Box film capacitor',two_leads,'Length Width Height Pitch Wire LeadLength',
            [(13,5,10,10,.6,6),(7.2,3.5,6.5,5,.5,5),(10,4,8,7.5,.6,6),(18,7,12,15,.8,7),(26,10,18,22.5,.8,8)],
            {'Lead pitch':'Pitch'},lw,straight,3,'Height',
            'Rectangular encapsulated capacitor with two radial wire leads.',
            'Plan row spacing and vertical clearance in a densely populated board.',
            'Pitch is measured between wire centers. Keep both wires inside the case outline.',
            ['box capacitor','film','плівковий конденсатор'])
    package('quartz-crystal','HC-49 quartz crystal',two_leads,'Length Width Height Pitch Wire LeadLength Rim',
            [(11.5,4.7,3.5,4.88,.43,6,.45),(11.5,4.7,2.5,4.88,.43,6,.45),(11.5,4.7,4.5,4.88,.43,6,.45),
             (11.5,4.7,13.5,4.88,.43,10,.45)],{'Height':'Height'},{'Length':'Length','Width':'Width'},
            straight,3,'LeadLength','Oval metal can with a rolled base outline and two wire leads.',
            'Choose a low or tall case to check oscillator placement.',
            'Length and Width include the flange. Rim sets its height. Pitch controls the two lead centers.',
            ['HC49','HC49S','crystal','кварц','кварцовий резонатор'])
    package('dip-8-package','DIP-8 through-hole package',ic,
            'Length Width Height Pitch Rows PinWidth Stock Lift Tail',
            [(9.8,6.35,3.3,2.54,7.62,.46,.25,.5,3.3),(9.4,6.2,3,2.54,7.62,.46,.25,.4,3),
             (10.16,6.6,3.8,2.54,7.62,.5,.25,.6,3.8)],lw,{'Tail':'Tail','Pin width':'PinWidth'},
            {'Lead pitch':'Pitch','Row spacing':'Rows','Standoff':'Lift'},9,'Tail',
            'Dual in-line body with eight formed flat leads and a recessed pin-one index.',
            'Check a through-hole device against a socket and nearby parts.',
            'Lift sets clearance under the case. Tail extends below the PCB plane. Row spacing is measured at the straight tails.',
            ['DIP8','PDIP','ІС','мікросхема','корпус DIP'])
    package('soic-8-package','SOIC-8 gull-wing package',ic,
            'Length Width Height Pitch Rows PinWidth Stock Lift Foot',
            [(4.9,3.9,1.5,1.27,5,.42,.2,.15,.4),(5.3,5.3,1.85,1.27,6.8,.42,.2,.15,.4),
             (5.85,7.5,2.35,1.27,8.8,.45,.24,.15,.63)],lw,{'Pin width':'PinWidth','Foot length':'Foot'},
            {'Lead pitch':'Pitch','Overall span':lambda d:mm(d['Rows']+d['Stock']+2*d['Foot']),'Standoff':'Lift'},
            9,'Height','Small outline package with eight gull-wing leads and a pin-one index.',
            'Check clearance around the outward-facing solder feet of a surface-mount IC.',
            'Rows sets the spacing between drops. Foot extends from the outer edge of each drop. Bend radii are simplified.',
            ['SO8','SOIC8','SMD','мікросхема SOIC'])
    package('to-220-package','TO-220 three-lead package',transistor,
            'Width Depth Height BodyHeight Tab Hole HoleHeight Pitch PinWidth Tail',
            [(10,4.5,15.6,9.5,1.3,3.7,12.8,2.54,.8,t) for t in (13.5,6,10,15)],
            {'Lead length':'Tail'},{'Case width':'Width','Depth':'Depth','Height':'Height'},
            {'Hole diameter':'Hole','Hole height':'HoleHeight','Lead pitch':'Pitch','Tab thickness':'Tab'},
            5,'Tail','Upright power semiconductor package with an exposed drilled tab and three stepped leads.',
            'Position a regulator or transistor against a heat sink.',
            'The rear tab face is at Y zero. HoleHeight starts at the bottom of the molded case. Tail is the full exposed lead.',
            ['TO220','power transistor','MOSFET','транзистор','стабілізатор'])
    package('smd-chip','Two-terminal chip package',chip,'Length Width Height End Stock',
            [(2,1.25,.55,.4,.05),(1,.5,.35,.2,.03),(1.6,.8,.45,.3,.04),(3.2,1.6,.65,.5,.06),
             (3.2,2.5,.7,.5,.06),(6.3,3.2,.8,.7,.08)],
            {'Package':lambda d:{1:'0402',1.6:'0603',2:'0805',3.2:'1206' if d['Width']==1.6 else '1210',6.3:'2512'}[d['Length']]},
            lw,{'Termination length':'End'},3,'Height',
            'Ceramic chip body with two flush metal end terminations.',
            'Check space for chip resistors or small capacitors inside a board assembly.',
            'Length includes both end terminals. Adjust Height for the chosen component. Codes use the imperial naming convention.',
            ['SMD','чіп резистор','чип'])
    package('power-inductor','Shielded power inductor',chip,'Length Width Height End Stock Coil',
            [(6,6,3,.95,.2,4.8),(4,4,2,.8,.15,3),(8,8,4,1.4,.25,6.3),(10,10,5,1.8,.3,8)],
            lw,{'Drum diameter':'Coil'},{'Termination length':'End'},4,'Height',
            'Square shield with a circular center face and two underside contact strips.',
            'Reserve board area and cover height for a surface-mount inductor.',
            'Coil sets the visible center face diameter. The internal winding is omitted. Height includes both pads.',
            ['SMD inductor','choke','дросель','котушка індуктивності'])
    package('qfn-16-package','QFN-16 exposed pad package',quad,'Side Height Pitch PinWidth End Pad Stock',
            [(3,.9,.5,.25,.4,1.7,.06),(4,1,.65,.32,.5,2.4,.07),(5,1,.8,.38,.55,3.2,.08)],
            {'Body size':'Side','Pitch':'Pitch'},{'Height':'Height','Terminal width':'PinWidth'},
            {'Center pad':'Pad','Terminal length':'End'},18,'Height',
            'Leadless package with four pads per side, a central exposed pad and a top index dot.',
            'Inspect the underside footprint and package clearance on a dense PCB.',
            'Side is the square outline. Keep the center pad narrower than Side minus twice End to clear the outer pads.',
            ['QFN16','SMD IC','безвивідний корпус','мікросхема QFN'])


def header(d):
    p = Part(**d)
    shroud, elbow = 'Wall' in d, 'Offset' in d
    if shroud:
        box(p,'Housing',['-Length/2','-Width/2',0],'Length','Width','Height')
        box(p,'Housing',['-Length/2+Wall','-Width/2+Wall','Floor'],'Length-2*Wall','Width-2*Wall',
            'Height','Plug recess','cut')
        box(p,'Housing',['-Key/2','-Width/2-1 mm','Floor'],'Key','Wall+2 mm','Height','Polarizing notch','cut')
        centers = [(f'{i-2}*Pitch',y) for y in ('-Pitch/2','Pitch/2') for i in range(5)]
    else:
        start = 'Offset' if elbow else '-Pitch/2'
        box(p,'Housing',['-2*Pitch',start,0],'4*Pitch','Pitch','Height')
        centers = [(f'{i-1.5}*Pitch','0 mm') for i in range(4)]
    pins = []
    for i,(x,y) in enumerate(centers):
        name = 'Pin '+str(i+1)
        pins.append(name)
        if elbow:
            box(p,'Housing',[x+'-Pin/2','Offset-1 mm','(Height-Pin)/2'],'Pin','Pitch+2 mm','Pin',
                name+' passage','cut')
            box(p,name,[x+'-Pin/2','-Pin/2','(Height-Pin)/2'],'Pin','Pin/2+Offset+Pitch+Reach','Pin')
            box(p,name,[x+'-Pin/2','-Pin/2','-Tail'],'Pin','Pin','Tail+(Height-Pin)/2',name+' return')
        else:
            box(p,'Housing',[x+'-Pin/2',y+'-Pin/2',-1],'Pin','Pin','Height+2 mm',name+' passage','cut')
            extent = 'Tail+Floor+Reach' if shroud else 'Tail+Height+Reach'
            box(p,name,[x+'-Pin/2',y+'-Pin/2','-Tail'],'Pin','Pin',extent)
    molded(p,'Housing')
    p.finish(pins,GOLD,material='Brass')
    return p


def receptacle(d):
    # The hollow brass contact, its bottom and its tail form one continuous body.
    # Straight and stacking headers differ in pitch count and spacer geometry.
    dip = 'Rows' in d
    stack = 'Stand' in d
    n = 6 if stack else 4
    p = Part(**d, Sleeve='Opening+2*Wall', Floor='Height-Depth')
    width = 'Rows+Pitch' if dip else 'Pitch'
    box(p,'Housing',[f'-{n/2:g}*Pitch','-('+width+')/2',0],f'{n}*Pitch',width,'Height')
    if dip:
        box(p,'Housing',['-1.5*Pitch','-(Rows-Pitch)/2',-1],'3*Pitch','Rows-Pitch',
            'Height+2 mm','Center window','cut')
        drill(p,'Housing',['-2*Pitch',0,-1],'Pitch*.75','Height+2 mm','Orientation key')
    if stack:
        for side,x in [('Left','-3*Pitch'),('Right','2.7*Pitch')]:
            box(p,'Housing',[x,'-Pitch/2','-Stand'],'Pitch*.3','Pitch','Stand',side+' spacer')
    contacts=[]
    for y in (['-Rows/2','Rows/2'] if dip else ['0 mm']):
        for i in range(n):
            name = 'Socket '+str(len(contacts)+1)
            contacts.append(name)
            x = f'{i-(n-1)/2}*Pitch'
            box(p,'Housing',[x+'-Sleeve/2',y+'-Sleeve/2','Floor-Wall'],'Sleeve','Sleeve',
                'Depth+Wall+1 mm',name+' pocket','cut')
            box(p,'Housing',[x+'-TailWidth/2',y+'-TailWidth/2','-Tail'],'TailWidth','TailWidth',
                'Floor+Tail',name+' feedthrough','cut')
            box(p,name,[x+'-Sleeve/2',y+'-Sleeve/2','Floor-Wall'],'Sleeve','Sleeve','Depth+Wall')
            box(p,name,[x+'-Opening/2',y+'-Opening/2','Floor'],'Opening','Opening','Depth+1 mm',
                name+' mouth','cut')
            box(p,name,[x+'-TailWidth/2',y+'-TailWidth/2','-Tail'],'TailWidth','TailWidth',
                'Tail+Floor-Wall',name+' tail')
    molded(p,'Housing')
    p.finish(contacts,GOLD,material='Brass')
    return p


def shunt(d):
    p = Part(**d)
    box(p,'Housing',['-Pitch','-Pitch/2',0],'2*Pitch','Pitch','Height')
    box(p,'Housing',['-Pitch*0.8','-Pitch*.3',-1],'Pitch*1.6','Pitch*.6','Depth+1 mm','Bridge pocket','cut')
    box(p,'Bridge',['-Pitch*.8','-Pitch*.3',0],'Pitch*1.6','Pitch*.6','Depth')
    for side,x in [('Left','-Pitch/2'),('Right','Pitch/2')]:
        box(p,'Bridge',[x+'-Opening/2','-Opening/2',-1],'Opening','Opening','Depth+1 mm',side+' entry','cut')
    for side,y in [('Front','-Pitch/2'),('Back','Pitch*.5')]:
        box(p,'Housing',['-Pitch',y+'-Pitch*.08','Height*0.82'],'2*Pitch','Pitch*.16',
            'Height*.1',side+' grip')
    polymer(p,['Housing'],'Insulating resin','#2652aa',1.35)
    p.finish('Bridge',GOLD,material='Brass')
    return p


def connectors():
    def part(*args):
        family('connectors',*args)
    pitch = {'Pitch':'Pitch'}
    seat = {'Square pin':'Pin','PCB tail':'Tail'}
    header_rows = [(2.54,.64,2.54,6,3),(2,.5,2,4,2.5),(1.27,.4,1.5,3,2)]
    part('pin-header','Straight pin header 1×4',header,'Pitch Pin Height Reach Tail',
         header_rows,pitch,{'Housing height':'Height','Mating length':'Reach'},seat,5,'Tail',
         'Single row of four square posts passing through an insulating strip.',
         'Locate a straight plug-in connector on a prototype or control board.',
         'Reach is the exposed length above the housing. Tail is the projection below the PCB seating plane.',
         ['male pin strip','Dupont','штирьовий роз’єм','гребінка','штифти'])
    part('angled-pin-header','Right-angle pin header 1×4',header,'Pitch Pin Height Reach Tail Offset',
         [(*row,row[0]) for row in header_rows],pitch,
         {'Housing height':'Height','Mating length':'Reach','Offset':'Offset'},seat,5,'Tail',
         'Four bent terminals in a strip with horizontal mating ends and vertical solder tails.',
         'Reserve space alongside a board edge for cable access.',
         'Offset runs from the PCB hole row to the back of the insulating strip. Lead elbows have square corners.',
         ['male connector','90 degree header','кутовий роз’єм','кутова гребінка'])
    part('box-header','Keyed box header 2×5',header,
         'Pitch Pin Length Width Height Wall Floor Reach Tail Key',
         [(2.54,.64,20.3,8.9,9,1.1,2.5,6,3,4.5),(2,.5,16,7,7.5,.9,2,5,2.5,3.6),
          (1.27,.4,12.7,5.1,5.5,.8,1.5,3.5,2,2.8)],pitch,
         {'Length':'Length','Width':'Width','Height':'Height','Key width':'Key'},seat,
         11,'Tail','Recessed ten-pin board connector with a polarization notch in the front wall.',
         'Check access for a keyed ribbon cable socket.',
         'Pitch sets row and column spacing. Reach starts at the recess floor. Keep the pin tips inside the shroud.',
         ['IDC10','2x5','ribbon cable','IDC','роз’єм шлейфа','штирьовий роз’єм'])
    common = 'Pitch Height Depth Opening Wall TailWidth Tail'
    sockets = [(2.54,8.5,6.5,.78,.16,.55,3),(2,6.4,4.4,.64,.15,.46,2.5),
               (1.27,4.5,3.3,.5,.1,.36,2)]
    socket_specs = {'Housing height':'Height','Socket depth':'Depth','Mouth width':'Opening'}
    tails = {'PCB tail':'Tail','Tail width':'TailWidth'}
    part('socket-header','Female socket header 1×4',receptacle,common,sockets,pitch,socket_specs,tails,
         5,'Tail','Four hollow contact sleeves with straight solder tails in a single-row body.',
         'Check mating depth and board clearance against a four-pin vertical header.',
         'Opening is the clear width at each contact. Depth measures insertion from the top. Contact springs are omitted.',
         ['female connector','socket strip','гніздова колодка','гніздо','роз’єм мама'])
    part('stacking-header','Stacking socket header 1×6',receptacle,common+' Stand',
         [(*row[:-1],length,stand) for row,length,stand in zip(sockets,[11,9,7],[1.4,1,.75])],
         pitch,{**socket_specs,'Foot height':'Stand'},tails,7,'Tail',
         'Six sockets on molded end spacers with extended through-board tails.',
         'Pass signals through a board stack while retaining access from above.',
         'Tail is measured from the housing underside. Subtract Stand and board thickness for the free length below the PCB.',
         ['stackable connector','long pins','shield header','міжплатний роз’єм','довгі контакти'])
    part('dip-8-socket','Open-frame DIP-8 socket',receptacle,common+' Rows',
         [(2.54,h,depth,.72,.16,.48,tail,7.62) for h,depth,tail in [(5,4,3),(4.2,3.45,2.8),(7,5,3.5)]],
         {'Height':'Height'},{'Lead pitch':'Pitch','Row spacing':'Rows','Socket depth':'Depth'},tails,
         9,'Tail','Eight-contact socket with an open center, a locating notch and two rows of recessed contacts.',
         'Check installed height for a removable dual in-line device.',
         'Rows is the distance between contact rows. Depth measures available lead insertion. The elastic contacts are simplified.',
         ['DIP8','IC socket','панелька DIP','панелька мікросхеми'])
    part('jumper-shunt','Two-pin jumper shunt',shunt,'Pitch Height Depth Opening',
         [(2.54,6.5,6.1,.78),(2,5,4.4,.64),(1.27,3.6,3.2,.5)],pitch,
         {'Height':'Height','Insertion':'Depth'},{'Opening':'Opening','Width':lambda d:mm(d['Pitch']*2)},
         2,'Height','Insulated bridge with two square pin entries and grip ridges at the closed end.',
         'Reserve room to install or remove a configuration link over two adjacent pins.',
         'The entry face sits at Z zero. Match Pitch to the header and keep pin insertion within Depth. The contact is simplified.',
         ['jumper cap','shunt link','перемичка','джампер'])


if __name__ == '__main__':
    main(dict(boards=boards,packages=packages,connectors=connectors,cooling=cooling))
    assert len(set().union(*ITEMS.values())) == 28
    if not SELECT or 'connectors' in SELECT:
        verify_connectors()
