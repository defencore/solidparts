"""Build and verify the front-panel hardware with python3 tools/cad/panel_parts.py."""

from component import build
from configure_pairs import read
from enclosure_parts import box, drill, round_bar
from hardware import hexagon, mm, profile
from motion import CHROME, STEEL, Part, ROOT, run
from special_bearings import polymer


GROUP = 'enclosures/panel-parts'
LED, CLIP = 'through-hole-led', 'led-panel-clip'
JACK, BUTTON = 'panel-dc-jack', 'panel-push-button'

# Lens, flange, lens height from the base, flange thickness, panel cutout,
# bezel diameter, overall length of the fitted clip and design panel thickness.
PACKAGES = [(5, 5.8, 8.6, 1, 6.35, 8, 6.8, 1.5), (3, 3.8, 5.3, .8, 4.4, 6, 5, 1),
            (8, 9, 11, 1.4, 12, 14, 16.5, 2), (10, 11, 13.5, 1.5, 14, 16, 18, 2)]


def led(d):
    p = Part(**d, Equator='Height-Diameter/2')
    p.cylinder('Lens barrel', 'Diameter', 'Equator', body_name='Lens')
    p.add('solid.sphere', name='Lens dome', center=[0,0,'Equator'],
          diameter='Diameter', operation='join')
    p.cylinder('Seating flange', 'Flange', 'Rim', 0, 'join')
    box(p,'Lens',['Diameter/2+0.02 mm','-Flange/2',-1],'Flange/2','Flange','Rim+2 mm',
        'Cathode flat','cut')
    polymer(p,['Lens'],'Diffused epoxy','#e23331',1.2)
    for name, x, length in [('Anode','-LeadPitch/2','LeadLength'),
                            ('Cathode','LeadPitch/2','LeadLength-1 mm')]:
        box(p,name,[x+'-LeadWidth/2','-LeadWidth/2','-('+length+')'],'LeadWidth','LeadWidth',length)
    p.finish(['Anode','Cathode'],CHROME,material='Copper')
    return p


def clip(d):
    # The LED enters from below. Its lens passes through the front collar.
    # Four fingers separate at the relief cuts and retain the flange from behind.
    p = Part(**d, Bore='Diameter+0.1 mm', Seat='Flange+0.12 mm',
             Neck='PanelHole-0.1 mm', Tail='Length-Rim', Shoulder='PanelThickness+0.2 mm',
             Stop='Shoulder+Lip+0.12 mm', Entry='Flange-0.24 mm')
    p.steps.extend(profile('Clip section',[
        ['Bore/2','-Rim + 0.15 mm'], ['Bore/2+0.15 mm','-Rim'],
        ['Bezel/2-0.22 mm','-Rim'], ['Bezel/2','-Rim+0.22 mm'],
        ['Bezel/2',0], ['Neck/2',0], ['Neck/2','PanelThickness'],
        ['Neck/2+0.3 mm','PanelThickness+0.12 mm'], ['Neck/2','PanelThickness+0.85 mm'],
        ['Neck/2','Tail'], ['Seat/2','Tail'], ['Seat/2','Stop+0.6 mm'],
        ['Entry/2','Stop+0.16 mm'], ['Entry/2','Stop'], ['Seat/2','Stop'],
        ['Seat/2','Shoulder'], ['Bore/2','Shoulder']]))
    p.add('solid.revolve', name='Snap body', axis='Z', body_name='Clip', operation='new')
    for axis,x,y,w,h in [('X','-Bezel/2','-Slot/2','Bezel','Slot'),
                         ('Y','-Slot/2','-Bezel/2','Slot','Bezel')]:
        box(p,'Clip',[x,y,'-Tail-1 mm'],w,h,'Tail+0.9 mm',axis+' relief','cut')
    polymer(p,['Clip'],'Black nylon','#3a424d',1.15)
    return p


def indicators():
    build(GROUP, LED, 'Round through-hole LED', led,
          [dict(Diameter=a, Flange=b, Height=c, Rim=f, LeadPitch=2.54, LeadWidth=.5, LeadLength=l)
           for a,b,c,f,*_ in PACKAGES for l in (8,25)],
          options={'Diameter':'Diameter','Lead length':'LeadLength'}, bodies=3,
          specs={'Body height':'Height','Lead spacing':'LeadPitch','Square lead':'LeadWidth',
                 'Material':'Diffused epoxy / copper'},
          seat={'Flange diameter':'Flange','Flange thickness':'Rim',
                'Lens clearance':lambda d:mm(d['Diameter']+.1)},
          description='Domed indicator with two square leads and a flat on the cathode side.',
          application='Set the spacing between the PCB and front panel, then choose a clip for the lens diameter.',
          principle='Height includes the flange. LeadLength measures the long lead below the lens. '
                    'The cathode ends 1 mm above the anode tip. Lens clearance is for a bare lens. Use the clip cutout when fitting a holder.',
          notes={'LeadPitch':'Distance between lead centers.', 'LeadLength':'From the lens base to the anode tip.'},
          keywords=['LED diode','THT','indicator','round led','світлодіод','світлодіоди','індикатор'])
    build(GROUP, CLIP, 'Snap-in LED clip', clip,
          [dict(Diameter=a, Flange=b, Lip=f, PanelHole=h, Bezel=z, Length=l, PanelThickness=t,
                Rim=1 if a<8 else 1.5, Slot=.45 if a<8 else .8) for a,b,_,f,h,z,l,t in PACKAGES],
          options={'Diameter':'Diameter','Panel hole':'PanelHole'},
          specs={'Bezel diameter':'Bezel','Overall length':'Length','Material':'Nylon'},
          seat={'Panel thickness':'PanelThickness','LED flange':'Flange',
                'Lens bore':lambda d:mm(d['Diameter']+.1)},
          description='Split nylon sleeve with four retaining fingers and a recessed seat for a flanged LED.',
          application='Use Diameter to select the LED and PanelHole to size the enclosure cutout.',
          principle='PanelThickness locates the snap shoulder below the bezel. Match Flange and Lip to the LED base. '
                    'Use 25 mm leads with 8 and 10 mm clips to reach beyond the sleeve. '
                    'The fingers are in their seated position. Allow for flex during installation.',
          notes={'PanelHole':'Nominal panel cutout.', 'Lip':'LED flange thickness.', 'Slot':'Width of each finger gap.'},
          keywords=['led holder','indicator bezel','panel mount','кліпса','тримач світлодіода','світлодіод'])


def barrel_thread(p, z):
    # Sweep a shallow V-groove in the bushing. Keep the ends clear of the shoulder.
    outer = 'Barrel/2+0.05*Pitch'
    root = 'Barrel/2-0.38*Pitch'
    center = '('+z+')-0.5*Pitch'
    p.steps.extend(profile('Mounting profile',[[outer,center+'+0.33*Pitch'],[root,center+'+0.08*Pitch'],
                                               [root,center+'-0.08*Pitch'],[outer,center+'-0.33*Pitch']]))
    p.add('solid.coil', name='Bushing thread', sketch='Mounting profile', axis='Z',
          pitch='Pitch', height='Depth-Pitch', operation='cut', clockwise=False)
    p.add('browser.visibility', items=['Mounting profile'], visible=False)


def locknut(p, z):
    p.steps.extend(hexagon('Nut flats','Flats',z))
    p.add('solid.extrude', name='Panel nut', body_name='Locknut', distance='NutHeight', operation='new')
    drill(p,'Locknut',[0,0,z+'-1 mm'],'Barrel+0.08 mm','NutHeight+2 mm','Major bore clearance')
    p.finish('Locknut',STEEL)


def terminal(p, body, x, z):
    # Flat terminal with an eye for the wire. z denotes its free end.
    box(p,body,[x+'-0.9 mm',-.2,z],1.8,.4,'TabLength')
    drill(p,body,[x,-1,z+'+1.2 mm'],.9,2,body+' eye','Y')
    p.finish(body,CHROME,material='Copper')


def socket(d):
    p = Part(**d, Barrel='PanelHole-0.1 mm', Recess='Plug+0.2 mm')
    p.cylinder('Threaded sleeve','Barrel','Depth',body_name='Sleeve')
    barrel_thread(p,'0 mm')
    drill(p,'Sleeve',[0,0,-1],'Recess','Depth+2 mm','Plug opening')
    p.finish('Sleeve',CHROME,material='Brass')
    locknut(p,'PanelThickness')
    p.cylinder('Insulating body','Body','BodyLength','-BodyLength', body_name='Housing')
    drill(p,'Housing',[0,0,'Depth-Insertion'],'Recess','Insertion','Plug seat')
    polymer(p,['Housing'],'Black thermoplastic','#343943',1.25)
    p.cylinder('Socket pin','Pin-0.1 mm','Insertion-1.4 mm','Depth-Insertion', body_name='Center pin')
    p.add('solid.sphere', name='Contact tip', center=[0,0,'Depth-1.4 mm'],
          diameter='Pin-0.1 mm', operation='join', targets=['Center pin'])
    p.finish('Center pin', '#ebbc76', material='Brass')
    terminal(p,'Pin lug','0 mm','-BodyLength-TabLength')
    terminal(p,'Sleeve lug','Body*0.34','-BodyLength-TabLength')
    return p


def sockets():
    build(GROUP,JACK,'DC barrel panel jack',socket,
          [dict(Plug=5.5,Pin=pin,PanelHole=8,PanelThickness=panel,Body=11,BodyLength=7,
                Insertion=9.5,Depth=5.5,Pitch=.8,Flats=10,NutHeight=2,TabLength=8.5)
           for pin in (2.1,2.5) for panel in (2,1)],
          options={'Plug diameter':'Plug','Pin diameter':'Pin','Panel thickness':'PanelThickness'},
          specs={'Body diameter':'Body','Body length':'BodyLength','Sleeve length':'Depth',
                 'Tab length':'TabLength','Material':'Brass / thermoplastic / copper'},
          seat={'Panel hole':'PanelHole','Nominal plug':lambda d:f"5.5 × {d['Pin']:g} mm",
                'Socket depth':'Insertion','Nut flats':'Flats','Thread pitch':'Pitch'}, bodies=6,
          description='Rear-mounted coaxial DC jack with a threaded front sleeve, locknut and two solder tabs.',
          application='Plan connector access and rear wiring space in a small instrument enclosure.',
          principle='Use Pin for the nominal plug bore. The contact is slightly undersize. PanelThickness positions '
                    'the nut in front of the panel. Keep the nut inside the sleeve length. The nut bore and internal '
                    'connections are simplified for layout.',
          notes={'Pin':'Nominal mating plug bore.', 'Depth':'Front sleeve length.', 'Insertion':'Socket depth from the front.'},
          keywords=['DC socket','barrel power connector','dc jack',
                    'гніздо живлення','роз’єм живлення','розʼєм DC','панельне гніздо'])


def button(d):
    p = Part(**d, Barrel='PanelHole-0.1 mm', Cavity='Cap+1.1 mm', Stem='PanelHole*0.15',
             Wire='PanelHole*0.022', SpringOD='PanelHole*0.32', LugPitch='PanelHole*0.45',
             Shift='min(Travel,max(0 mm,Press))', StopZ='-Depth+Travel+2.8 mm',
             SpringLength='-2 mm-StopZ-Shift-Wire-0.04 mm', Front='-Depth+0.8 mm+Travel-Shift')
    p.cylinder('Threaded shell','Barrel','Depth','-Depth',body_name='Case')
    barrel_thread(p,'Depth')
    p.steps.extend(profile('Bezel profile',[[0,0],['Bezel/2',0],['Bezel/2','-Rim+0.55 mm'],
                                            ['Bezel/2-0.55 mm','-Rim'],[0,'-Rim']]))
    p.add('solid.revolve',name='Raised bezel',axis='Z',operation='join',targets=['Case'])
    drill(p,'Case',[0,0,'-Depth-1 mm'],'Cavity','Depth','Plunger chamber')
    drill(p,'Case',[0,0,-2],'Cap+0.28 mm','Rim+3 mm','Face clearance')
    p.finish('Case', CHROME)
    locknut(p,'-PanelThickness-NutHeight')

    # Plunger stop bears on the underside of the bezel. At full travel the
    # bridge lands on both stationary pads. The stem slides in a fixed guide.
    p.cylinder('Insulating cap','Cap','Rim+1 mm',-1,body_name='Plunger')
    p.cylinder('Retaining shoulder','Cap+0.72 mm',1,-2,'join',targets=['Plunger'])
    p.cylinder('Stem','Stem','Depth-Travel-3.3 mm','-Depth+Travel+1.3 mm','join',targets=['Plunger'])
    p.add('solid.move',name='Press switch',bodies=['Plunger'],translate=[0,0,'-Shift'])
    polymer(p,['Plunger'],'Blue acetal','#2877bd',1.41)
    box(p,'Contact bridge',['-LugPitch/2-0.78 mm',-.78,'Front'],'LugPitch+1.56 mm',1.56,.5)
    p.finish('Contact bridge','#e6b875',material='Brass')
    p.cylinder('Bottom cap','Barrel-0.9 mm',2,'-Depth-2 mm',body_name='Base')
    p.cylinder('Guide disc','Cavity',1,'StopZ-1 mm',body_name='Guide')
    drill(p,'Guide',[0,0,'StopZ-2 mm'],'Stem+0.18 mm',3,'Stem clearance')
    for side,x in [('Left','-LugPitch/2'),('Right','LugPitch/2')]:
        body = side+' terminal'
        drill(p,'Base',[x,0,'-Depth-3 mm'],1.4,4,side+' feedthrough')
        terminal(p,body,x,'-Depth-2 mm-TabLength')
        round_bar(p,body,[x,0,'-Depth-2 mm'],1.4,2.8,side+' fixed contact')
    polymer(p,['Guide','Base'],'Black insulator','#333c4a',1.32)

    p.add('solid.coil', name='Four turns', body_name='Return spring', diameter='SpringOD',
          section_size='Wire', axis='Z', turns=4, pitch='SpringLength/4')
    p.add('solid.move',name='Seat spring',bodies=['Return spring'],translate=[0,0,'StopZ+Wire/2+0.02 mm'])
    p.finish('Return spring',STEEL)
    return p


def buttons():
    # Panel opening, rim OD, button diameter, rim height, barrel depth,
    # thread pitch, hex AF, nut height, terminal projection and button stroke.
    sizes = [(16,19,11.6,2,12,1,19,2.5,5.8,1), (12,14,8,1.6,10,.75,14,2,4.4,.75),
             (19,22,15,2,14,1,22,3,8,1.2), (22,25,17.8,2,15.5,1,25,3,6.4,1.5)]
    build(GROUP, BUTTON, 'Momentary panel push button',button,
          [dict(PanelHole=h, Bezel=b, Cap=c, Rim=r, Depth=l, Pitch=p, Flats=f, NutHeight=n,
                TabLength=t, Travel=s, Press=0, PanelThickness=2) for h,b,c,r,l,p,f,n,t,s in sizes],
          options={'Panel hole':'PanelHole'}, bodies=9,
          specs={'Cap diameter':'Cap','Bezel diameter':'Bezel','Barrel depth':'Depth','Travel':'Travel',
                 'Spring wire':lambda d:mm(d['PanelHole']*.022),'Spring diameter':lambda d:mm(d['PanelHole']*.32),
                 'Material':'Steel / acetal / copper'},
          seat={'Panel thickness':'PanelThickness','Nut flats':'Flats','Thread pitch':'Pitch',
                'Rear projection':lambda d:mm(d['Depth']+2+d['TabLength'])},
          description='Flush spring-return actuator with a threaded metal barrel and two rear terminals.',
          application='Check finger access, the panel opening, nut clearance and wire space behind a control panel.',
          principle='Change Press from zero to Travel to lower the plunger, compress the spring and seat the contact bridge. '
                    'Hide Case to inspect the moving parts. PanelThickness sets the mounting nut position. '
                    'The nut has a plain clearance bore. This is a mechanical layout without electrical or force ratings.',
          notes={'Press':'Displacement into the panel in mm. Limited to Travel.',
                 'Travel':'Distance from the bridge to the open contacts.',
                 'PanelThickness':'Distance from the bezel to the retaining nut.'},
          keywords=['momentary','pushbutton','panel switch','metal button','normally open','1NO',
                    'кнопка','без фіксації','моментна кнопка','панельна кнопка','вимикач'])


def verify(slug, path, count):
    doc = read(path)
    names = {col['param'] for col in doc['configs']['columns']}
    d = {p['name']:float(p['expr'].split()[0]) for p in doc['params'] if p['name'] in names}
    if slug == BUTTON:
        stroke = d['Travel']
        changes = [dict(Press=stroke/2), dict(Press=stroke), dict(Press=stroke+.25,PanelThickness=2.25)]
    elif slug == LED:
        changes = [dict(LeadLength=d['LeadLength']+1)]
    else:
        changes = [dict(PanelThickness=d['PanelThickness']+.2)]

    p, samples = Part(), []
    for edits in [{}, *changes]:
        if edits:
            p.add('parameters.change',changes={key:mm(value) for key,value in edits.items()})
        samples.append((len(p.steps),{**d,**edits}))
        p.add('inspect.measure')
        p.add('inspect.interference')
    if slug != LED:
        # Rear-mounted jacks and front-mounted controls share the panel datum.
        z = '0 mm' if slug == JACK else '-PanelThickness'
        p.cylinder('Panel blank','PanelHole+10 mm','PanelThickness',z,body_name='Test panel')
        p.cylinder('Panel opening','PanelHole','PanelThickness+2 mm',z+'-1 mm','cut',targets=['Test panel'])
    if slug == JACK:
        p.cylinder('Plug gauge','Plug','Insertion+1 mm','Depth-Insertion',body_name='Gauge')
        p.cylinder('Pin clearance','Pin','Insertion+3 mm','Depth-Insertion-1 mm','cut',targets=['Gauge'])
    elif slug == CLIP:
        # A plug gauge matching the lens and flange must fit behind all four fingers.
        p.cylinder('Lens gauge','Diameter','Shoulder+Rim+1 mm','-Shoulder',body_name='Gauge')
        p.cylinder('Flange gauge','Flange','Lip','-Shoulder-Lip','join',targets=['Gauge'])
    if slug != LED:
        p.add('inspect.interference')
    results = run(p.steps,'--in',path)
    if slug != LED:
        assert results[-1]['checked'] == count+(1 if slug == BUTTON else 2), path
    for i, values in samples:
        bodies = {b['name']: b for b in results[i]['bodies']}
        assert len(bodies) == results[i+1]['checked'] == count, path
        assert all(b['closed'] and b['volume_mm3'] > 0 for b in bodies.values()), path

        def check(body, end, target):
            z = bodies[body]['bbox'][end][2]
            assert abs(z-target) < .003, (path,body,end,z,target)

        if slug == BUTTON:
            offset = min(stroke,values['Press'])
            check('Plunger','max',d['Rim']-offset)
            check('Return spring','max',-2.02-offset)
            check('Return spring','min',-d['Depth']+stroke+2.82)
            check('Locknut','max',-values['PanelThickness'])
            for side in ('Left terminal','Right terminal'):
                check('Contact bridge','min',bodies[side]['bbox']['max'][2]+stroke-offset)
        elif slug == LED:
            check('Anode','min',-values['LeadLength'])
            check('Cathode','min',1-values['LeadLength'])
            check('Lens','max',d['Height'])
        elif slug == JACK:
            check('Locknut','min',values['PanelThickness'])
            check('Center pin','min',d['Depth']-d['Insertion'])
            check('Pin lug','min',-d['BodyLength']-d['TabLength'])
        else:
            check('Clip','min',d['Rim']-d['Length'])


def verify_all():
    for slug,count in [(CLIP,1),(LED,3),(JACK,6),(BUTTON,9)]:
        paths = sorted((ROOT.parent/GROUP/slug).rglob('*.sc'))
        assert paths, slug
        for path in paths:
            verify(slug,path,count)
        print(f'{slug}: {len(paths)} models passed fit and parameter checks',flush=True)


if __name__ == '__main__':
    for generate in [indicators,sockets,buttons]:
        generate()
    verify_all()
