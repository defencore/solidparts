"""Machine grips and operator wheels. Run from the project root, optionally with part IDs."""
import sys

from component import build
from configure_pairs import read
from enclosure_parts import angle, box, drill, round_bar
from hardware import mm
from motion import Part, ROOT, run
from special_bearings import polymer
from threaded_parts import designation, pitch

GRIPS = 'mechanisms/controls'
WHEELS = 'mechanisms/handwheels'
AL = '#aebcca'


def make(group, slug, name, shape, rows, *, description, application, principle, keywords,
         options, seat, specs, bodies=1, **extra):
    if sys.argv[1:] and slug not in sys.argv[1:]:
        return
    build(group, slug, name, shape, rows, options=options, specs=specs, seat=seat, bodies=bodies,
          description=description, application=application, principle=principle,
          keywords=keywords, **extra)
    for file in (ROOT.parent / group / slug).rglob('*.sc'):
        check = Part()
        check.add('inspect.interference')
        edits = {'Height': mm(float(next(x['expr'] for x in read(file)['params']
                                           if x['name']=='Height').split()[0])+.5)}
        if 'ShaftAngle' in rows[0]:
            edits['ShaftAngle'] = '47 deg'
        check.add('parameters.change', changes=edits)
        check.add('inspect.measure')
        check.add('inspect.interference')
        _, change, report, _ = run(check.steps, '--in', file)
        assert not change['errors'] and report['body_count'] == bodies, file
        assert all(b['closed'] and b['volume_mm3'] > 0 for b in report['bodies']), file


def pattern(p, name, feature, count):
    p.add('solid.pattern.circular', name=name, features=[feature], axis='Z', count=count)


def grip(d, style):
    p = Part(**d, Neck='Nominal*2.1')
    # Z=0 is the seating face, shared by all six tapped grips.
    body = 'Grip'
    if style == 'ball-knob':
        p.cylinder('Flat foot', 'Neck', 'Height-Diameter/2', body_name=body)
        p.add('solid.sphere', name='Ball', operation='join', targets=[body],
              center=[0,0,'Height-Diameter/2'], diameter='Diameter')
    elif style == 'tapered-grip':
        p.add('solid.cone', name='Tapered handle', diameter='Neck', top_diameter='Diameter',
              height='Height-Rim', body_name=body)
        p.cylinder('End band','Diameter','Rim','Height-Rim','join')
    elif style == 'star-knob':
        p.cylinder('Lower boss','Neck','Height-Crown',body_name=body)
        p.cylinder('Crown','Diameter','Crown','Height-Crown','join')
        drill(p,body,['Diameter*.57',0,'Height-Crown-1 mm'],'Scallop','Crown+2 mm','Finger recess')
        pattern(p,'Six finger recesses','Finger recess',6)
    elif style == 'wing-knob':
        p.cylinder('Thread boss','Neck','Height*.75',body_name=body)
        box(p,body,['-Span/2+Wing/2','-Wing/2','Height*.3'],'Span-Wing','Wing','Height*.35','Wing web')
        for sign,side in [('-','Left'),('','Right')]:
            round_bar(p,body,[sign+'(Span-Wing)/2',0,'Height*.3'],'Wing','Height*.7',side+' ear')
    elif style == 'tee-knob':
        p.cylinder('Stem','Neck','Height-Bar/2',body_name=body)
        round_bar(p,body,['-Span/2',0,'Height-Bar/2'],'Bar','Span','Crossbar','X')
    elif style == 'locking-lever':
        p.cylinder('Thread boss','Neck','Height',body_name=body)
        box(p,body,[0,'-Width/2','Height*.54'],'Reach','Width','Height*.42','Lever arm')
        round_bar(p,body,['Reach',0,'Height*.38'],'Width*1.3','Height*.62','Palm end')
    # A cosmetic thread auto-selects the metric size as the nominal diameter changes.
    drill(p,body,[0,0,-1],'Nominal','TapDepth+1 mm','Socket')
    p.add('solid.thread', name='Tapped socket', face=[d['Nominal']/2,0,d['TapDepth']/2],modeled=False)
    polymer(p,[body],'Black polyamide','#404b58',1.15)
    return p


def grips():
    for slug, title, extra, sizes, description, use, terms in [
        ('ball-knob','Tapped ball knob','Diameter',
         [(6,27,13,25),(5,22,11,20),(8,35,17,32),(10,43,21,40)],
         'Spherical grip with a flat mounting foot and a blind tapped socket.',
         'Finish a machine lever or a selector rod. Check hand clearance around the ball.',
         ['ball handle','lever knob','кульова ручка','кулька важеля']),
        ('star-knob','Six-lobe star knob','Diameter Crown Scallop',
         [(6,22,12,40,12,15),(5,18,10,32,10,12),(8,28,16,50,15,19),(10,34,20,63,18,24)],
         'Six scallops form finger grips around a raised clamping boss.',
         'Hand-tighten a fence, stop or slotted guide. The lower boss clears the slot edges.',
         ['clamping knob','star nut','ручка зірочка','ручка зірка','затискна ручка']),
        ('wing-knob','Twin wing knob','Span Wing',
         [(6,20,11,40,9),(5,17,9,32,7),(8,26,14,50,12),(10,30,17,63,14)],
         'Two raised ears and a narrow web sit on a cylindrical threaded boss.',
         'Lock an adjustment on a fixture where the grip must fit between ribs.',
         ['wing nut','butterfly grip','гайка баранець','баранчик','крильчаста ручка']),
        ('tee-knob','T-bar knob','Span Bar',
         [(6,32,14,60,16),(5,25,12,50,13),(8,40,16,80,22),(10,48,20,100,26)],
         'A transverse cylindrical grip on a tall tapped stem.',
         'Pull a sliding pin or turn a threaded spindle. Allow the full crossbar swing.',
         ['T handle','tee grip','Т-подібна ручка','руківʼя']),
        ('tapered-grip','Tapered lever grip','Diameter Rim',
         [(8,70,24,26,9),(6,50,18,20,7),(10,85,28,32,12),(12,100,32,38,14)],
         'Long tapered grip with a cylindrical end band and an axial threaded socket.',
         'Fit a hand-operated feed lever. The larger end faces away from the thread.',
         ['lever handle','taper handle','конічне руківʼя','ручка важеля']),
        ('locking-lever','Offset clamping lever','Reach Width',
         [(6,22,13,55,11),(5,18,10,40,9),(8,28,17,75,15),(10,34,22,95,18)],
         'One-sided clamping arm with a deep round boss and a broad fingertip end.',
         'Check the swept clearance of a fixed lever on a sliding stop. Reach ends at the tip center.',
         ['clamp lever','locking handle','важіль затиску','затискний важіль'])]:
        fields = ('Nominal Height TapDepth '+extra).split()
        rows = [dict(zip(fields,row,strict=True)) for row in sizes]
        dimension = extra.split()[0]
        make(GRIPS,slug,title,lambda d:grip(d,slug),rows,description=description,
             application=use,principle='Height starts at the seating face. Keep TapDepth inside the boss. '
             'The socket has a cosmetic metric thread. Choose a matching thread row before editing the grip.',
             keywords=terms,options={'Thread':designation,dimension:dimension},seat={'Tap depth':'TapDepth','Pitch':pitch},
             specs={'Height':'Height','Material':'Polyamide'})


def rotary(d):
    p = Part(**{k:v for k,v in d.items() if k!='ShaftAngle'})
    angle(p,'ShaftAngle','0 deg')
    return p


def dial(d):
    p = rotary(d)
    p.cylinder('Dial skirt','Diameter','Skirt',body_name='Dial')
    p.cylinder('Finger drum','Diameter*.8','Height-Skirt','Skirt','join')
    drill(p,'Dial',['Diameter*.407',0,'Skirt'],'Diameter*.055','Height','Flute')
    pattern(p,'Grip flutes','Flute',24)
    box(p,'Dial',['Diameter*.2','-MarkWidth/2','Height-.6 mm'],'Diameter*.3','MarkWidth',1,'Pointer line','cut')
    p.bore('Height')
    p.finish('Dial','#465870',material='Aluminum')
    p.add('solid.move',name='Dial reading',bodies=['Dial'],axis=[0,0,1],angle='ShaftAngle')
    return p


def wheel(d, style):
    p = rotary(d)
    p.cylinder('Spindle boss','HubDiameter','Height',body_name='Handwheel')
    web_z = '(Height-Web)/2'
    if style == 'single-crank':
        box(p,'Handwheel',[0,'-ArmWidth/2',web_z],'Radius','ArmWidth','Web','Crank arm')
        round_bar(p,'Handwheel',['Radius',0,web_z],'ArmWidth','Web','Round end')
        round_bar(p,'Handwheel',['Radius',0,'(Height+Web)/2'],'Pin','GripLength+1 mm','Grip axle')
        round_bar(p,'Handwheel',['Radius',0,'(Height+Web)/2+GripLength+1 mm'],'Pin*1.7','Pin*.4','Axle head')
        round_bar(p,'Sleeve',['Radius',0,'(Height+Web)/2+.5 mm'],'GripDiameter','GripLength')
        drill(p,'Sleeve',['Radius',0,'(Height+Web)/2'],'Pin+.2 mm','GripLength+1 mm','Grip journal')
        drill(p,'Sleeve',['Radius+GripDiameter*.52',0,'(Height+Web)/2'],'GripDiameter*.2',
              'GripLength+1 mm','Finger channel')
        polymer(p,['Sleeve'],'Grip polymer','#455568',1.16)
    else:
        if style == 'spoke-handwheel':
            box(p,'Handwheel',[0,'-Spoke/2',web_z],'Diameter*.48','Spoke','Web','Radial arm')
            pattern(p,'Three spokes','Radial arm',3)
        else:
            p.cylinder('Center web','Diameter*.96','Web',web_z,'join')
            if style == 'perforated-handwheel':
                drill(p,'Handwheel',['Diameter*.32',0,-1],'HoleDiameter','Height+2 mm','Lightening hole')
                pattern(p,'Six pockets','Lightening hole',6)
        # A revolved rim preserves the cylindrical grip and its two bevels.
        p.add('sketch.create',name='Rim profile',plane='XZ')
        p.add('sketch.line',points=[
            ['Diameter/2-Rim','-(Height-Rim)/2'],['Diameter/2-Rim*.18','-(Height-Rim)/2'],
            ['Diameter/2','-Height/2+Rim*.32'],['Diameter/2','-Height/2-Rim*.32'],
            ['Diameter/2-Rim*.18','-(Height+Rim)/2'],['Diameter/2-Rim','-(Height+Rim)/2']],
            closed=True,infer=False)
        p.add('sketch.finish')
        p.add('solid.revolve',name='Grip rim',axis='Z',operation='join',targets=['Handwheel'])
    p.bore('Height',targets=['Handwheel'])
    p.finish('Handwheel',AL,material='Aluminum')
    if style == 'single-crank':
        # The free grip translates with the crank but keeps its absolute orientation.
        p.add('solid.move',name='Orbit sleeve',bodies=['Sleeve'],
              translate=['Radius*(cos(ShaftAngle)-1)','Radius*sin(ShaftAngle)',0])
    p.add('solid.move',name='Wheel angle',bodies=['Handwheel'],axis=[0,0,1],angle='ShaftAngle')
    return p


def wheels():
    make(GRIPS,'dial-knob','Fluted indicator knob',dial,
         [dict(Bore=b,Diameter=d,Height=h,Skirt=s,MarkWidth=w,ShaftAngle=0)
          for b,d,h,s,w in [(6,25,17,3,1),(4,16,12,2,.8),(5,20,14,2,1),(8,32,22,4,1.2)]],
         options={'Bore':'Bore','Diameter':'Diameter'},specs={'Height':'Height','Material':'Aluminum'},
         seat={'Skirt thickness':'Skirt'},units={'ShaftAngle':'deg'},
         description='Fluted instrument dial with a recessed pointer line and a wide skirt.',
         application='Set the panel clearance and pointer direction on a rotary control.',
         principle='Bore is the shaft diameter. Set ShaftAngle in degrees to read the pointer from the positive X axis.',
         keywords=['potentiometer knob','rotary knob','ручка потенціометра','регулятор','лімб'])
    for slug, name, desc, keys in [
        ('spoke-handwheel','Three-spoke handwheel','Three radial spokes connect a raised boss to a beveled rim.',
         ['spoked wheel','маховик зі спицями']),
        ('dish-handwheel','Recessed handwheel','Solid center web with a deep recess on both sides of the hand rim.',
         ['disc wheel','суцільний маховик','дисковий маховик']),
        ('perforated-handwheel','Perforated handwheel','Six circular windows leave a continuous grip around the web.',
         ['lightened wheel','полегшений маховик','маховик з отворами'])]:
        rows = []
        for b,d,h,hub,rim,web in [(12,100,26,28,12,7),(8,63,20,21,8,5),(10,80,23,24,10,6),
                                  (14,125,30,34,15,8),(16,160,36,40,18,10)]:
            row = dict(Bore=b,Diameter=d,Height=h,HubDiameter=hub,Rim=rim,Web=web,ShaftAngle=0)
            if slug == 'spoke-handwheel':
                row['Spoke'] = web*1.6
            if slug == 'perforated-handwheel':
                row['HoleDiameter'] = d*.2
            rows.append(row)
        make(WHEELS,slug,name,lambda d:wheel(d,slug),rows,options={'Bore':'Bore','Diameter':'Diameter'},
             seat={'Hub diameter':'HubDiameter','Hub length':'Height'},specs={'Rim width':'Rim','Material':'Aluminum'},
             units={'ShaftAngle':'deg'},description=desc,
             application='Drive a feed screw or position a machine table by hand.',
             principle='Select the bore and rim diameter together. Height is the axial boss length. '
             'Set ShaftAngle in degrees to check the wheel orientation.',keywords=['hand wheel','штурвал',*keys])
    make(WHEELS,'single-crank','Crank with revolving grip',lambda d:wheel(d,'single-crank'),
         [dict(Bore=b,Radius=r,Height=h,HubDiameter=hub,Web=web,ArmWidth=arm,Pin=pin,
               GripLength=l,GripDiameter=g,ShaftAngle=0)
          for b,r,h,hub,web,arm,pin,l,g in [(10,63,22,24,12,18,6,50,18),(8,50,18,20,10,15,5,40,15),
              (12,80,25,28,14,22,8,63,22),(16,100,32,36,18,26,10,80,28)]],
         options={'Bore':'Bore','Radius':'Radius'},seat={'Hub diameter':'HubDiameter','Hub length':'Height'},
         specs={'Grip length':'GripLength','Grip diameter':'GripDiameter','Material':'Aluminum / polyamide'},
         bodies=2,source='Assembly',units={'ShaftAngle':'deg'},
         description='A single crank arm carries a free sleeve on a headed axle.',
         application='Check the hand path and axial clearance on a manual feed spindle.',
         principle='Radius is the shaft-to-grip distance. Change ShaftAngle to turn the arm. The sleeve orbits '
                   'with its axle while the finger channel keeps a fixed orientation.',
         keywords=['hand crank','revolving handle','корба','кривошип','ручка з обертовим руківʼям'])


if __name__ == '__main__':
    grips()
    wheels()
