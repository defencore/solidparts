"""Mounting envelopes for instrumentation and position feedback in small machines."""
from enclosure_parts import box, drill, round_bar
from hardware import mm
from motion import Part, CHROME
from operator_parts import make, pattern, rotary, AL
from special_bearings import polymer

GROUP = 'cnc/sensors'
DARK = '#303743'
BLUE = '#3584c1'


def plastic(p, *bodies):
    polymer(p,list(bodies),'Molded housing',DARK,1.16)


def lateral_holes(p, body, y, z, depth, pitch='Pitch', hole='Hole'):
    for side,sign in [('Left','-'),('Right','')]:
        drill(p,body,[sign+pitch+'/2',y,z],hole,depth,side+' mounting hole','Y')


def probe(d):
    p = Part(**d)
    p.cylinder('Sensor barrel','Diameter','Height',body_name='Barrel')
    p.cylinder('Active face','Diameter','Face','Height',body_name='Face')
    p.cylinder('Rear cap','Diameter*.9','Diameter*.3','-Diameter*.3',body_name='Cap')
    p.cylinder('Cable stub','Cable','Tail','-Diameter*.3-Tail','join',targets=['Cap'])
    p.finish('Barrel',CHROME)
    polymer(p,['Face'],'Sensing face',BLUE,1.18)
    plastic(p,'Cap')
    return p


def block(d):
    p = Part(**d)
    box(p,'Housing',['-Width/2','-Depth/2',0],'Width','Depth','Height')
    lateral_holes(p,'Housing','-Depth/2-1 mm','Height*.35','Depth+2 mm')
    box(p,'Face',['-Width/2','-Depth/2','Height'],'Width','Depth','Cap')
    round_bar(p,'Housing',[0,0,'-Tail'],'Cable','Tail','Cable stub')
    plastic(p,'Housing')
    polymer(p,['Face'],'Target face',BLUE,1.18)
    return p


def fork(d):
    p = Part(**d)
    box(p,'Fork',['-Width/2','-Depth/2',0],'Width','Depth','Height')
    box(p,'Fork',['-Gap/2','-Depth/2-1 mm','Height-SlotDepth'],'Gap','Depth+2 mm','SlotDepth+1 mm','Light path','cut')
    lateral_holes(p,'Fork','-Depth/2-1 mm','(Height-SlotDepth)/2','Depth+2 mm')
    drill(p,'Fork',['-Width/2-1 mm',0,'Height-SlotDepth*.4'],'Aperture','Width+2 mm','Optical axis','X')
    plastic(p,'Fork')
    return p


def endstop(d):
    p = Part(**d)
    box(p,'Board',['-Length/2','-Width/2',0],'Length','Width','Height')
    for side,sign in [('Left','-'),('Right','')]:
        drill(p,'Board',[sign+'Pitch/2',0,-1],'Hole','Height+2 mm',side+' mounting hole')
    polymer(p,['Board'],'FR4','#217652',1.85)
    box(p,'Fork',['-ForkWidth/2','-Width/2','Height'],'ForkWidth','Width*.54','Rise')
    box(p,'Fork',['-Gap/2','-Width/2-1 mm','Height+Rise*.24'],'Gap','Width','Rise','Flag slot','cut')
    box(p,'Header',['-PitchPin*1.5','Width/2-2.6 mm','Height'],'PitchPin*3',2.6,2.5)
    plastic(p,'Fork','Header')
    for i,name in enumerate(('Supply','Signal','Ground')):
        box(p,name,[f'PitchPin*{i-1}-.32 mm','Width/2-1.62 mm','Height+2.5 mm'],.64,.64,6)
    p.finish(['Supply','Signal','Ground'],'#d4ab58',material='Brass')
    return p


def temperature(d):
    p = Part(**d)
    p.cylinder('Sheath','Diameter','Height',body_name='Probe')
    p.finish('Probe',CHROME)
    for side,sign in [('First','-'),('Second','')]:
        round_bar(p,side,[sign+'Diameter*.22',0,'Height'],'Wire','Tail')
    polymer(p,['First','Second'],'Insulation','#d4d2cb',1.15)
    return p


def beam(d):
    p = Part(**d)
    box(p,'Beam',['-Length/2','-Width/2',0],'Length','Width','Height')
    lateral_holes(p,'Beam','-Width/2-1 mm','Height/2','Width+2 mm','WindowPitch','Window')
    for sign,side in [('-','Base'),('','Load')]:
        for i in range(2):
            drill(p,'Beam',[sign+f'(Length/2-Inset-{i}*Pitch)',0,-1],'Hole','Height+2 mm',side+f' fixing {i+1}')
    p.finish('Beam',AL,material='Aluminum')
    return p


def encoder(d):
    p = rotary({k:v for k,v in d.items() if k!='Slots'})
    p.add('parameters.add', name='Slots', expression=str(d['Slots']), unit='')
    p.cylinder('Timing disk','Diameter','Thickness',body_name='Disk')
    p.cylinder('Hub','HubDiameter','Height-Thickness','Thickness','join')
    box(p,'Disk',['Diameter*.345','-SlotWidth/2',-1],'Diameter*.12','SlotWidth','Thickness+2 mm','Window','cut')
    pattern(p,'Optical windows','Window','Slots')
    p.bore('Height')
    p.finish('Disk','#485569',material='Aluminum')
    p.add('solid.move',name='Disk orientation',bodies=['Disk'],axis=[0,0,1],angle='ShaftAngle')
    return p


def bracket(d):
    p = Part(**d)
    box(p,'Bracket',['-Width/2',0,0],'Width','Height','Thickness')
    drill(p,'Bracket',[0,'AxisHeight',-1],'PanelHole','Thickness+2 mm','Probe clearance')
    box(p,'Bracket',['-Width/2',0,'-Foot'],'Width','Thickness','Foot','Base flange')
    for sign,side in [('-','Left'),('','Right')]:
        box(p,'Bracket',[sign+'Pitch/2-Slot/2',-1,'-Foot/2-Travel/2'],'Slot','Thickness+2 mm','Travel',
            side+' slot center','cut')
        for end,s in [('start','-'),('finish','+')]:
            drill(p,'Bracket',[sign+'Pitch/2',-1,'-Foot/2'+s+'Travel/2'],'Slot','Thickness+2 mm',side+' '+end,'Y')
    p.finish('Bracket','#acb6c2')
    return p


def sensor(slug, name, shape, keys, rows, options, seat, description, application, principle, tags,
           material='Polymer', bodies=1, **kw):
    dims = [dict(zip(keys.split(),row,strict=True)) for row in rows]
    make(GROUP,slug,name,shape,dims,options=options,seat=seat,specs={'Material':material},bodies=bodies,
         description=description,application=application,principle=principle,keywords=tags,**kw)


if __name__ == '__main__':
    sensor('inductive-sensor','Barrel proximity sensor',probe,'Diameter Height Face Tail Cable',
           [(12,50,4,18,4),(8,38,3,15,3),(18,60,6,22,5),(30,68,8,24,6)],
           {'Diameter':'Diameter','Body length':'Height'},{'Panel hole':lambda d:mm(d['Diameter']+.5),'Face length':'Face','Cable diameter':'Cable'},
           'Cylindrical inductive sensor with a separate sensing face and rear cable outlet.',
           'Reserve a limit sensor position in a carriage bracket. Leave room behind the cable outlet.',
           'Diameter is the nominal barrel thread envelope. Height excludes the front face and tail. '
           'The layout omits threads and locknuts. Set the actual sensing gap from the selected device.',
           ['inductive proximity switch','індуктивний датчик','кінцевик','датчик наближення'],
           'Nickel-plated steel / polymer',3)
    sensor('sensor-angle-bracket','Slotted sensor bracket',bracket,
           'PanelHole Width Height AxisHeight Foot Thickness Slot Travel Pitch',
           [(12.5,32,36,23,24,2,4.5,10,20),(8.5,25,28,18,20,1.5,3.5,8,16),
            (18.5,40,45,28,28,2,5.5,12,26),(30.5,55,60,37,35,3,6.6,16,38)],
           {'Panel hole':'PanelHole','Axis height':'AxisHeight'},{'Slot width':'Slot','Slot travel':'Travel','Hole pitch':'Pitch'},
           'Right-angle sensor support with two adjustment slots and a round register.',
           'Move a barrel sensor toward a passing flag before tightening the foot screws.',
           'AxisHeight starts at the underside of the base. Travel measures the distance between the slot end centers.',
           ['proximity bracket','тримач датчика','кронштейн датчика','кутник датчика'],'Steel',source='Custom')
    sensor('block-proximity-sensor','Rectangular proximity sensor',block,
           'Width Depth Height Cap Pitch Hole Cable Tail',[(18,10,28,4,12,3.2,3.5,15),(12,8,22,3,8,2.4,3,12),(25,15,36,6,17,4.3,4,20)],
           {'Width':'Width','Height':'Height'},{'Hole pitch':'Pitch','Mounting hole':'Hole','Depth':'Depth'},
           'Block sensor with two cross holes and an end-facing target window.',
           'Place an end sensor on a slide where a round barrel has insufficient depth.',
           'Height excludes the sensing cap. Place the hole centers 35 percent of Height above the rear face.',
           ['limit switch','датчик положення','прямокутний датчик','кінцевик'],bodies=2)
    sensor('optical-fork','Fork photoelectric sensor',fork,
           'Gap Width Height Depth SlotDepth Pitch Hole Aperture',[(10,30,30,10,18,19,3.4,2),(5,20,20,8,12,12,2.7,1.4),
             (20,45,50,12,34,30,4.5,2.5),(30,60,68,15,48,42,5.5,3)],
           {'Gap':'Gap','Slot depth':'SlotDepth'},{'Hole pitch':'Pitch','Hole diameter':'Hole','Light aperture':'Aperture'},
           'Slotted optical switch housing with opposing light apertures and two fixing holes.',
           'Pass a flag between the arms to define a home position.',
           'Gap is the clear distance between arms. The beam center lies 40 percent of SlotDepth below the tips.',
           ['photo interrupter','fork sensor','вилковий датчик','оптичний датчик','оптопара'])
    sensor('optical-endstop','Optical endstop board',endstop,
           'Length Width Height ForkWidth Rise Gap Pitch Hole PitchPin',[(33,10,1.6,12,10,3,25,3.2,2.54),
             (24,10,1.6,10,8,3,18,2.5,2.54),(40,15,1.6,16,12,5,32,3.2,2.54)],
           {'Length':'Length','Gap':'Gap'},{'Hole pitch':'Pitch','Mounting hole':'Hole','Board width':'Width','Pin pitch':'PitchPin'},
           'Slotted optical interrupter and a three-pin header on a two-hole board.',
           'Check a printer homing flag, mounting post positions and connector clearance.',
           'Height sets the board thickness. Rise measures the switch above it. The layout omits traces and passives.',
           ['optical limit switch','3d printer','оптичний кінцевик','кінцевий вимикач'],'FR4 / polymer / brass',6)
    sensor('temperature-cartridge','Cartridge temperature probe',temperature,
           'Diameter Height Wire Tail',[(3,15,.8,25),(3,20,.8,30),(4,25,1,35),(6,30,1.4,40)],
           {'Diameter':'Diameter','Length':'Height'},{'Wire diameter':'Wire','Lead projection':'Tail'},
           'Cylindrical temperature probe with two insulated lead stubs.',
           'Check a sensor bore in a heater block and space for the leads.',
           'Height is the insertion length. Tail starts at the sheath end. The leads are straight and the core is omitted.',
           ['thermistor','heater block probe','PT100','термістор','термодатчик','датчик температури'],'Steel / insulation',3)
    sensor('bar-load-cell','Beam load cell',beam,'Length Width Height Window WindowPitch Inset Pitch Hole',
           [(80,12.7,12.7,10,9,5,10,4.2),(55,12.7,12.7,9,8,4,8,3.2),(100,16,16,13,12,6,14,5.2),
            (130,20,20,16,14,8,18,6.2)],
           {'Length':'Length','Height':'Height'},{'End distance':'Inset','Hole pitch':'Pitch','Hole diameter':'Hole','Width':'Width'},
           'Twin overlapping transverse bores form a compliant web between two mounting pads.',
           'Reserve the beam and hole patterns between the scale base and weighing platform.',
           'Keep WindowPitch below Window and leave material above and below the opening. Holes are clearance envelopes. '
           'Gauges, wiring, load ratings and deflection are outside this layout.',
           ['weight sensor','weighing beam','ваги','тензодатчик','датчик ваги'],'Aluminum')
    sensor('encoder-disc','Slotted encoder disk',encoder,
           'Bore Diameter HubDiameter Height Thickness Slots SlotWidth ShaftAngle',
           [(6,50,14,8,1,36,1.6,0),(5,32,12,6,.8,20,1.5,0),(8,65,18,10,1.2,60,1.25,0),(10,90,22,12,1.5,100,1,0)],
           {'Bore':'Bore','Slots':'Slots'},{'Outside diameter':'Diameter','Hub diameter':'HubDiameter','Disk thickness':'Thickness',
                                        'Reading radius':lambda d:mm(.405*d['Diameter'])},
           'Flat encoder wheel with rectangular through windows and a raised central hub.',
           'Check the reading radius and fork clearance for an optical position sensor.',
           'Slots sets the number of windows. Change ShaftAngle to rotate the disk. Keep SlotWidth below the inner window pitch.',
           ['encoder wheel','slotted disc','енкодер','диск енкодера','кодове колесо'],'Aluminum',
           units={'Slots':'','ShaftAngle':'deg'})
