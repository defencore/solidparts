"""Slotted extrusion stock, guide wheels and matching CNC slide."""
import sys
from component import build
from drive_parts import polygon
from motion import Part, STEEL
from special_bearings import polymer


def rail(p, size, rows, vee=True):
    # Walk each edge counterclockwise with local coordinates along the
    # extrusion face and into the slot. All dimensions are in millimetres.
    throat, neck, lip, floor, core = (3, 5.6, 2, 6, 4.2) if size == 20 else (4, 7.8, 3, 9, 6.8)
    lip_cut = 1 if vee else .25
    channel = [(-throat-lip_cut,0),(-throat,lip_cut),(-throat,lip),(-neck,lip),
               (-neck,lip*1.5),(-floor*.46,floor)]
    channel += [(-x,y) for x,y in reversed(channel)]
    a,b = size/2, size*rows/2
    shape = []
    for x,y,dx,dy,n in [(-a,-b,1,0,1),(a,-b,0,1,rows),(a,b,-1,0,1),(-a,b,0,-1,rows)]:
        shape.append([x+dx*.45,y+dy*.45])
        for j in range(n):
            for u,v in channel:
                t = size*(j+.5)+u
                shape.append([x+dx*t-dy*v,y+dy*t+dx*v])
        shape.append([x+dx*(size*n-.45),y+dy*(size*n-.45)])
    polygon(p,'Slot and lip outline',shape)
    p.add('solid.extrude', name='Extrusion', distance='Length', body_name='Rail')
    for i in range(rows):
        y=size*(i+.5)-b
        p.add('solid.cylinder', name=f'Core bore {i+1}', base=[0,y,-1], diameter=core,
              height='Length+2 mm', operation='cut', targets=['Rail'])
        if i:
            # Leave a web between the diagonal slot backs and the hollow core.
            polygon(p,f'Web {i}',[[x,y+v] for x,v in [
                (-2.5,-5),(2.5,-5),(6,-8.5),(6,-11.5),
                (2.5,-15),(-2.5,-15),(-6,-11.5),(-6,-8.5)]])
            p.add('solid.extrude', name=f'Hollow {i}', distance='Length + 2 mm',
                  start_offset=-1, operation='cut', targets=['Rail'])
    p.finish('Rail','#aebbc7',material='Aluminum')


def extrusion(d, size, rows):
    p = Part(**d)
    rail(p,size,rows,size==20)
    return p


def roller(p, name, bore):
    # The two 45-degree lands roll on the chamfers at the mouth of slot 6.
    polygon(p,name+' tread',[[bore,'-WheelWidth/2'],[9.45,'-WheelWidth/2'],[9.45,-4.5],
            [11.95,-2],[11.95,2],[9.45,4.5],[9.45,'WheelWidth/2'],[bore,'WheelWidth/2']],'XZ')
    p.add('solid.revolve', name=name+' rim', body_name=name, axis='Z')
    p.add('solid.cylinder',name=name+' witness', base=[6,0,'WheelWidth/2-0.5 mm'],
          height=1, diameter=1.5,operation='cut',targets=[name])


def wheel(d):
    p=Part(**d)
    roller(p,'Wheel','Bore/2')
    polymer(p,['Wheel'],'Acetal','#434e5a',1.41)
    return p


def carriage(d):
    p=Part(**d,WheelWidth='10.3 mm',Track='19.95 mm',Radius='9.95 mm',
           Z='max(0 mm, min(Length-PlateLength, Position)) + PlateLength/2',Span='PlateLength-20 mm')
    rail(p,20,1)
    p.add('solid.box',name='Carriage plate',body_name='Plate',corner=[-30,12,'-PlateLength/2'],
          length=60,width=6,height='PlateLength')
    names,rollers=[],[]
    for n,(side,z) in enumerate([('-', '-Span/2'),('+','-Span/2'),('-','Span/2'),('+','Span/2')],1):
        x='-Track' if side=='-' else 'Track'
        w=f'Wheel {n}'
        pin=f'Pin {n}'
        names.append(pin)
        rollers.append(w)
        p.add('solid.cylinder',name='Axle bore '+str(n),axis='Y',base=[x,11,z],
              diameter=5.1,height=8,operation='cut',targets=['Plate'])
        p.add('solid.cylinder',name='Shoulder '+str(n),axis='Y',base=[x,-5.3,z],
              height=23.3,diameter=5,body_name=pin)
        for y,h,detail in [(-7.3,2,'Head'),(5.3,6.7,'Spacer')]:
            p.add('solid.cylinder',name=detail+' '+str(n),axis='Y',base=[x,y,z],
                  height=h,diameter=8,operation='join',targets=[pin])
        roller(p,w,2.55)
        p.add('solid.move',name=w+' rolling',bodies=[w],axis=[0,0,1],
              angle=('' if side=='-' else '-')+'(Z-PlateLength/2)/Radius*57.295779513 deg')
        p.add('solid.move',name=w+' mount',bodies=[w],axis=[1,0,0],angle=-90,translate=[x,0,z])
    for i,(x,z) in enumerate([(-10,-10),(10,-10),(-10,10),(10,10)]):
        p.add('solid.cylinder',name='Tool mount '+str(i+1),axis='Y',base=[x,11,z],
              diameter=5.5,height=8,operation='cut',targets=['Plate'])
    polymer(p,rollers,'Acetal','#434e5a',1.41)
    p.finish(names,STEEL)
    p.finish('Plate','#5587ae',material='Aluminum')
    p.add('solid.move',name='Gantry travel',bodies=['Plate',*names,*rollers],translate=[0,0,'Z'])
    return p


def generate(only):
    def add(slug, *args, **kwargs):
        if not only or slug in only:
            build('cnc/rails',slug,*args,**kwargs)
    for size,rows in [(20,1),(20,2),(20,3),(20,4),(30,1),(40,1)]:
        code=str(size)+str(size*rows)
        kind='V-slot' if size==20 else 'T-slot'
        slot=6 if size==20 else 8
        add('profile-'+code,kind+' extrusion '+code,
            lambda d:extrusion(d,size,rows),[dict(Length=l) for l in [150,100,200,300,400,500,600,1000]],
            family='extrusion',standard=code,options={'Length':'Length'},
            specs={'Section':f'{size} × {size*rows} mm','Material':'Aluminum'},
            seat={'Slot width':f'{slot} mm','Core bore':'4.2 mm' if slot==6 else '6.8 mm'},
            description=f'{kind} aluminum extrusion with {slot} mm slots and a {size} × {size*rows} mm section.',
            application='Use as a frame member, adjustable support or linear rail in a CNC machine or 3D printer.',
            principle='Choose a section before setting Length. The stock runs along Z. Slot lips and core bores keep their cross section when cut to length.',
            keywords=['aluminium','extruded profile','frame','CNC','верстатний профіль','алюмінієвий профіль','конструкційний профіль','ЧПУ',kind])
    add('v-slot-wheel','V-slot guide wheel',wheel,[dict(Bore=b,WheelWidth=w) for b,w in [(5.1,10.3),(5.1,11),(6.1,11),(8.1,12)]],
        options={'Bore':'Bore','Wheel width':'WheelWidth'},specs={'Material':'Acetal','Outside diameter':'23.9 mm'},
        seat={'Slot width':'6 mm'},keywords=['v wheel','ролик','каретка','колесо','CNC'],
        description='Plain-bearing acetal wheel with opposing 45° lands.',
        application='Guide a light carriage on a slot 6 rail with chamfered lips.',
        principle='The running surfaces contact the slot edges. The small recess on one face marks wheel rotation.')
    add('v-slot-carriage','V-slot roller carriage',carriage,
        [dict(Length=l,PlateLength=w,Position=(l-w)/2) for l,w in [(160,62),(220,80),(300,80)]],
        options={'Length':'Length','Plate length':'PlateLength'},bodies=10,source='Assembly',
        specs={'Profile':'2020','Travel':lambda d:str(d['Length']-d['PlateLength'])+' mm'},
        seat={'Tool mounting':'20 × 20 mm','Wheel bore':'5.1 mm'},keywords=['v slot gantry','V-slot gantry plate','роликова каретка','портал','ЧПУ','3D printer'],
        notes={'Position':'Distance from the lower rail end to the bottom of the moving plate.'},
        description='Four plain-bearing wheels carry a tool plate along a 2020 V-slot rail.',
        application='Check travel and mounting clearances in a light CNC gantry.',
        principle='Change Position from zero to Length minus PlateLength. The plate, axle pins and four wheels travel together. Each wheel turns according to the direction of contact.')


if __name__=='__main__':
    generate(sys.argv[1:])
