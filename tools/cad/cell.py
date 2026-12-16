"""Build and verify industrial assemblies in zero-pose world coordinates.

Run python3 tools/cad/cell.py grippers [optional slug ...]. Dimensions in mm,
angles in degrees. A joint's origin and axis are in the initial world frame.
Declare parents before children. All value arrays share the same time grid.
Use CELL_META=1 to rebuild descriptions and CELL_FULL=1 for swept checks.
"""
from importlib import import_module
from functools import lru_cache
import json
import math
import os
import sys
from configure_pairs import read,write
from native_format import original_format
from motion import Part, ROOT, run
from cell_joints import describe_axes,control_parameters,connect

BASE=ROOT.parent/'robotics'
GROUPS={
    'robots': ('Industrial robots','Articulated and horizontal arms for transfer, loading and palletizing.'),
    'grippers': ('Industrial grippers','Pneumatic gripping units with guided jaw motion and tooling interfaces.'),
    'axis': ('Linear axes & gantries','Powered slides, Cartesian robots and transfer axes for automation cells.'),
    'rotary': ('Rotary axes & positioners','Rotary actuators, positioners and indexing mechanisms for tools and workpieces.'),
    'tools': ('End-of-arm tooling','Pickup, fastening, inspection and processing tools for robot wrists.'),
    'mobile': ('Mobile robot drives','Traction, steering and payload transfer for autonomous platforms.'),
    'joint-motors': ('Robot joint reducers','Motorized robot joints with fabrication models for the housing, transmission and tool flange.'),
}
STUDY='Operating cycle'
MACHINES={
    'lasers':('XY laser machines','Compare belt, moving-table and screw layouts with purchased process equipment.'),
    'mills':('CNC mills','Three linear axes with optional indexing and tilting workholding.'),
    'edm':('Wire EDM','Inspect wire brakes, take-up drives, independent XY/UV heads, table feeds and water circuits.'),
    'openprinters':('Open 3D printers','Moving beds and overhead bridges with accessible extrusion and feed systems.'),
    'closedprinters':('Enclosed 3D printers','Cartesian FDM printers with moving beds, doors and removable panels.'),
    'fixtures':('Milling stages','Linear feed, fourth-axis indexing and two-axis tilting tables.'),
}

# For these parts the procurement reference describes raw stock. The CAD
# body and the instructions specify the machining required before assembly.
MACHINED = {
    'lc40-carrier-blank','chuck-step-shoe','die-mht2-32dz','die-mhw2-20d1',
    'grip-hook-blank','vacuum-carrier-blank','agv-bridge-stock','amr-axle-plate',
    'amr-camera-bracket','amr-coupler-pin','amr-coupling-blank','amr-draw-eye',
    'amr-rocker-plate','amr-side-plate','amr-skid-plate','amr-tote-cradle',
}


def category(group):
    if group.removesuffix('-stock') in MACHINES:
        return ROOT.parent/'cnc'/('machine-parts' if group.endswith('-stock') else 'machines')/group.removesuffix('-stock')
    if group.endswith('-stock'):
        return BASE/'parts'/group
    if group in ('joint-motors','rotary'):
        return BASE/'robot-drives'/group
    return BASE/group


def vec(axis):
    if isinstance(axis,str):
        assert axis in ('X','Y','Z')
        return [int(axis==s) for s in 'XYZ']
    norm=math.hypot(*axis)
    return [v/norm for v in axis]


@lru_cache(maxsize=None)
def turned_stock(path):
    """Read a single turned part. Reject unhandled features instead of dropping them."""
    doc=read(path)
    if doc['units']!='mm' or any(doc.get(k) for k in ('links','components','configs')):
        raise ValueError(f'Expected standalone millimetre stock: {path}')
    params={p['name']:p['expr'] for p in doc['params']}
    features=doc['features']
    body,=features[0]['body_names']
    x,y,z=features[0]['base']
    shape=[]
    for i,f in enumerate(features):
        if (f['type']!='cylinder' or f['suppressed'] or f['axis']!=[0,1,0] or
            f['base'][::2]!=[x,z] or (not i and f['operation']!='new_body') or
            (i and (f['operation'] not in ('join','cut') or f['participants']!=[body]))):
            raise ValueError(f'Expected coaxial cylinders in {path}, feature {i+1}')
        diameter=f['radius'].removeprefix('(').removesuffix(') / 2')
        if f['radius']!=f'({diameter}) / 2':
            raise ValueError(f'Unsupported stock radius in {path}')
        def mm(value):
            return float(params.get(value,value).removesuffix(' mm'))
        shape.append((f['base'][1]-y,mm(diameter),mm(f['height']),f['operation']))
    color='#%02x%02x%02x'%tuple(doc['appearances']['bodies'][body]['color'])
    return shape,color,doc['materials'][body]


class Cell:
    def __init__(self,slug,name,description,application,principle,tags=()):
        self.slug=slug
        self.name=name
        self.description=description
        self.application=application
        self.principle=principle
        self.tags=list(tags)
        self.specs={}
        self.seat={}
        self.phases=[]
        self.parts={}
        self.joints={}
        self.purchases=[]
        self.stock_items={}
        self.shared_stock={}
        self.machined=set()
        self.orders={}
        self.quoted=set()
        self.quote_notes={}
        self.frames=set()
        self.params=[]
        self.flex=[]

    def use(self,slug,variant,note,qty=1):
        self.purchases.append(dict(item=slug,variant=variant,note=note,quantity=qty))

    def order(self,row):
        key,size=row['item'],row['variant']
        return self.orders.get((key,size),self.orders.get(key))

    def screws(self,key,qty,note):
        for row in self.purchases:
            if row['item']=='socket-head-cap' and row['variant']==key:
                row['quantity']+=qty
                if note not in row['note']:row['note']+=' '+note
                return
        self.use('socket-head-cap',key,note,qty)

    def stock(self,slug,name,code,note,qty=1,specs=None,seat=None,bodies=None):
        self.stock_items[slug]=(name,code,specs or {},seat or {},bodies)
        self.use(slug,'default',note,qty)

    def place_turned(self,category_id,slug,name,base,axis='Y',group='base'):
        """Place an existing catalog model with its own name and motion group."""
        path=category(category_id+'-stock')/slug/'model.sc'
        if self.shared_stock.setdefault(slug,path)!=path:
            raise ValueError(f'Conflicting stock sources for {slug}')
        assert name not in self.parts and axis in ('X','Y')
        self.parts[name]=dict(stock=slug,base=base,axis=axis,group=group)

    def joint(self,key,name,axis,origin,values,kind='revolute',parent='base'):
        assert key!='base' and key not in self.joints and kind in ('slider','revolute'),(key,kind)
        assert parent=='base' or parent in self.joints,(key,parent)
        assert values[0]==0 and any(values) and all(map(math.isfinite,values)),(key,values)
        if self.joints:
            assert len(values)==len(next(iter(self.joints.values()))['values']),(key,values)
        self.joints[key]=dict(name=name,axis=vec(axis),origin=list(origin),values=list(values),kind=kind,parent=parent)

    def _new(self,name,color,group,kind,**params):
        assert name not in self.parts,(self.slug,name)
        self.parts[name]=dict(color=color,group=group,steps=[(kind,dict(operation='new',**params))])

    def _edit(self,name,kind,**params):
        self.parts[name]['steps'].append((kind,params))

    def box(self,name,xyz,dims,color,group='base'):
        self._new(name,color,group,'box',corner=xyz,length=dims[0],width=dims[1],height=dims[2])

    def profile(self,name,points,z,height,color,group='base'):
        self._new(name,color,group,'profile',points=points,z=z,length=height)

    def cut(self,name,xyz,dims):
        self._edit(name,'box',operation='cut',corner=xyz,length=dims[0],width=dims[1],height=dims[2])

    def join_box(self,name,xyz,dims):
        self._edit(name,'box',operation='join',corner=xyz,length=dims[0],width=dims[1],height=dims[2])

    def cyl(self,name,xyz,diameter,length,color,axis='Z',group='base'):
        self._new(name,color,group,'cylinder',base=xyz,diameter=diameter,height=length,axis=axis)

    def cone(self,name,xyz,diameter,top_diameter,height,color,group='base'):
        self._new(name,color,group,'cone',base=xyz,diameter=diameter,top_diameter=top_diameter,height=height)

    def cut_cone(self,name,xyz,diameter,top_diameter,height):
        self._edit(name,'cone',operation='cut',base=xyz,diameter=diameter,top_diameter=top_diameter,height=height)

    def hex_socket(self,name,center,width,depth):
        x,y,z=center
        r=width/math.sqrt(3)
        points=[(x+r*math.cos(i*math.pi/3),y+r*math.sin(i*math.pi/3)) for i in range(6)]
        self._edit(name,'profile',points=points,z=z,length=-depth,operation='cut')

    def sphere(self,name,center,diameter,color,group='base'):
        self._new(name,color,group,'sphere',center=center,radius=diameter/2)

    def hole(self,name,xyz,diameter,length,axis='Z'):
        self._edit(name,'cylinder',operation='cut',base=xyz,diameter=diameter,height=length,axis=axis)

    def join_cyl(self,name,xyz,diameter,length,axis='Z'):
        self._edit(name,'cylinder',operation='join',base=xyz,diameter=diameter,height=length,axis=axis)

    def ring(self,name,xyz,outer,bore,length,color,axis='Z',group='base'):
        self.cyl(name,xyz,outer,length,color,axis,group)
        base=[x-u for x,u in zip(xyz,vec(axis))]
        self.hole(name,base,bore,length+2,axis)

    def rotate(self,name,angle,axis='Z',origin=(0,0,0)):
        if not angle: return
        if any(origin): self._edit(name,'move',translate=[-v for v in origin])
        self._edit(name,'move',axis=vec(axis),angle=angle,translate=origin)


def axes(cell):
    result=[]
    occupied={p['group'] for p in cell.parts.values()}
    assert cell.frames<=cell.joints.keys()
    assert occupied=={'base',*cell.joints}-cell.frames,(cell.slug,'Bad group')
    for key,j in cell.joints.items():
        members=[n for n,p in cell.parts.items() if p['group']==key]
        if key in cell.frames:
            # Only a compound rotation may use a body-free reference frame.
            assert not members and key in cell.couplings
            assert any(k in occupied and child['parent']==key and k in cell.couplings
                       for k,child in cell.joints.items())
        else:
            assert members, (cell.slug,'Empty stage',key)
        result.append(dict(**j,key=key,bodies=members))
    describe_axes(cell,result)
    return result


def add_param(p,name,value,unit,note=''):
    p.add('parameters.add',name=name,expression=value,unit=unit,favorite=bool(note),
          **({'comment':note} if note else {}))


def place_turned(p,cell,placed,name,part):
    slug=part['stock']
    shape,color,material=turned_stock(cell.shared_stock[slug])
    base,axis=part['base'],part['axis']
    if slug in placed:
        source,(x,y,z),direction=placed[slug]
        rotation={}
        if direction!=axis:
            # SolidCraft applies the rotation around the world origin before translation.
            x,y=(y,-x) if axis=='X' else (-y,x)
            rotation=dict(axis=[0,0,1],angle=-90 if axis=='X' else 90)
        p.add('solid.move',name=name+' placement',bodies=[source],copy=True,body_name=name,
              translate=[a-b for a,b in zip(base,(x,y,z))],**rotation)
    else:
        placed[slug]=(name,base,axis)
        for i,(offset,diameter,height,operation) in enumerate(shape):
            start=[a+offset*b for a,b in zip(base,vec(axis))]
            target=dict(targets=[name],operation=operation) if i else dict(body_name=name,operation='new')
            p.add('solid.cylinder',name=f'{name} {i+1}',base=start,axis=axis,
                  diameter=diameter,height=height,**target)
    p.finish(name,color,material=material)


def components(cell,drives,bodies=None):
    p=Part()
    placed={}
    names=list(cell.parts) if bodies is None else list(bodies)
    assert names
    if drives:
        for slug in cell.shared_stock:
            quantity=sum(part.get('stock')==slug for part in cell.parts.values())
            rows=[r for r in cell.purchases if r['item']==slug and r['variant']=='default']
            if len(rows)!=1 or quantity!=rows[0]['quantity']:
                raise ValueError(f'{cell.slug}: BOM mismatch for {quantity} placements of {slug}')
        control_parameters(p,drives,add_param)
        for values in cell.params:add_param(p,*values)
    else:
        body=names[0]
        first=cell.parts[body]['steps'][0][1]
        dimensions=[k for k in ('length','diameter','radius','height','width','section_size','pitch') if isinstance(first.get(k),(float,int))]
        assert dimensions,body
        if not hasattr(cell,'machine'):dimensions=dimensions[:1]
        stock={k:'Stock'+k.title() for k in dimensions}
        for k,feature in stock.items():
            add_param(p,feature,f'{first[k]:.12g} mm','mm',body+' nominal '+k+'. Verify mating features after editing.')
    for index,key in enumerate(['base']+[d['key'] for d in drives]):
        if index: p.add('component.create',name=drives[index-1]['component'],parent='root',grounded=False)
        for name in names:
            part=cell.parts[name]
            if drives and part['group']!=key: continue
            if 'stock' in part:
                place_turned(p,cell,placed,name,part)
                continue
            for j,(kind,params) in enumerate(part['steps']):
                if not drives and j>=len(part['steps'])-part.get('stock_skip',0):continue
                data=dict(params)
                if drives:data.update(part.get('cycle_geometry',{}).get(j,{}))
                if not j:
                    data['body_name']=name
                    if not drives and name==body: data.update(stock)
                elif kind=='move': data['bodies']=[name]
                elif kind=='thread': pass # Selected by the cylindrical face.
                else: data['targets']=[name]
                if kind=='profile':
                    p.add('sketch.create',name=name+' outline',plane='XY',offset=data['z'])
                    p.add('sketch.line',points=data['points'],closed=True,infer=False)
                    p.add('sketch.finish')
                    target=dict(operation='cut',targets=[name]) if j else dict(body_name=name)
                    p.add('solid.extrude',name=name+' section',distance=data['length'],**target)
                    p.add('browser.visibility',items=[name+' outline'],visible=False)
                else:
                    p.add('solid.'+kind,name=f'{name} {j+1}',**data)
            p.finish(name,part['color'],material=part.get('material','Aluminum'))
        if index:p.add('component.activate',component='root')
    if drives:
        connect(p,cell,drives,STUDY)
    return p


def predict(drives,member,point,phase):
    lookup={j['key']:j for j in drives}
    while member!='base':
        j=lookup[member]
        seq=j['values']
        index=min(int(phase),len(seq)-2)
        value=seq[index]+(seq[index+1]-seq[index])*(phase-index)
        v=j['axis']
        if j['kind']=='slider':
            point=[x+value*u for x,u in zip(point,v)]
        else:
            angle=math.radians(value)
            c,s=math.cos(angle),math.sin(angle)
            r=[x-y for x,y in zip(point,j['origin'])]
            dot=sum(u*x for u,x in zip(v,r))
            point=[o+c*r[k]+s*(v[k-2]*r[k-1]-v[k-1]*r[k-2])+(1-c)*dot*v[k] for k,o in enumerate(j['origin'])]
        member=j['parent']
    return point


def check_controls(model,drives):
    """Exercise the saved assembly with no active study or pose expressions."""
    p=Part()
    inputs=[j for j in drives if 'driver' not in j]
    cases=[]
    for axis in inputs:
        # Test each input independently away from the keyframes.
        value=max(axis['values'],key=abs)*.37
        p.add('joint.drive',joint=axis['name'],value=value)
        p.add('joint.list')
        p.add('joint.drive',joint=axis['name'],value=0)
        cases.append((axis,value))
    # Test the same inverse motion solver that a drag uses. Pick a point
    # off-axis, and prefer a sliding follower, e.g. a jaw on the gripper.
    choice=next((j for j in drives if j.get('driver') and j['kind']=='slider' and
                 j['parent']=='base' and abs(j['ratio'])==1),inputs[0])
    trial=max(choice['values'],key=abs)
    amount=math.copysign(min(5,abs(trial)/2),trial)
    v=choice['axis']
    offset=vec('XYZ'[min(range(3),key=lambda i:abs(v[i]))])
    point=[a+20*b for a,b in zip(choice['origin'],offset)]
    driver=choice.get('driver',choice['key'])
    moves=[dict(j,values=[0,amount*j.get('ratio',1)/choice.get('ratio',1) if
                          j.get('driver',j['key'])==driver else 0]) for j in drives]
    dest=predict(moves,choice['key'],point,1)
    p.add('joint.reach',occurrence=choice['component']+':1',at=point,point=dest,continuous=True)
    results=iter(run(p.steps,'--in',model))
    for axis,value in cases:
        assert next(results)['moved'],axis['name']
        joint_list=next(results)
        assert not any(joint_list[k] for k in ('conflicts','errors','floating')),axis['name']
        positions={j['name']:j['values'][0]['value'] for j in joint_list['joints']}
        for j in drives:
            expected=(value*j.get('ratio',1) if j.get('driver',j['key'])==axis['key'] else 0)
            assert abs(positions[j['name']]-expected)<.0001,(axis['name'],j['name'],expected,positions)
        assert next(results)['moved'],axis['name']
    drag=next(results)
    assert drag['moved'] and drag['error_mm']<.002,(choice['name'],drag)


def verify(model,drives,count,full=False,exact=False):
    p=Part()
    p.add('inspect.measure')
    p.add('inspect.interference')
    if drives:
        n=len(drives[0]['values'])-1
        p.add('joint.list')
        for i,j in enumerate(drives,1):
            p.add('motion.trace',occurrence=j['component']+':1',study=STUDY,point=[17.5,-21.9,33.7],samples=n*4+1)
        sweep=full and not exact
        divisions=max(2,math.ceil(24/n)) if full and exact else 2
        if sweep:p.add('motion.interference',study=STUDY,budget_s=240)
        for k in range(1,divisions*n+1):
            p.add('parameters.change',name='Cycle',expression=f'{100*k/(n*divisions):.13g}')
            p.add('component.list')
            if not sweep:p.add('inspect.interference')
    results=iter(run(p.steps,'--in',model))
    report=next(results)
    assert report['body_count']==count and len(report['bodies'])==count, (model,report['body_count'],count)
    for b in report['bodies']:
        assert b['closed'] and b['volume_mm3']>0,(model,b['name'])
    next(results)
    if not drives:return
    joints=next(results)
    assert not any(joints[k] for k in ('conflicts','errors','floating')),joints
    for j in drives:
        trace=next(results)
        assert trace['stopped_at'] is None and len(trace['points'])==n*4+1,(j['name'],trace['stopped_at'])
        for k,xyz in enumerate(trace['points']):
            expected=predict(drives,j['key'],[17.5,-21.9,33.7],k/4)
            assert math.dist(expected,xyz)<.005,(j['name'],k,expected,xyz)
    if sweep:
        report=next(results)
        assert report['clear'] and not report['truncated'],str(report)[:500]
    for k in range(1,divisions*n+1):
        assert not next(results)['errors']
        tree=next(results)['components'][0]['children']
        assert len(tree)==len(drives)
        for node,j in zip(tree,drives):
            origin=predict(drives,j['key'],[0,0,0],k/divisions)
            transform=node['transform']
            assert math.dist(origin,transform[3][:3])<.002,(j['name'],k,origin,transform)
            for i in range(3):
                tip=predict(drives,j['key'],vec('XYZ'[i]),k/divisions)
                assert math.dist(tip,[x+y for x,y in zip(origin,transform[i][:3])])<.0001,(j['name'],k,tip,transform)
        if not sweep:next(results)
    check_controls(model,drives)


def save_model(steps,model,title):
    """Save only the native history and container, omitting the CLI's display cache."""
    run([*steps, dict(command='file.save',params=dict(path=str(model),cache=False,preview=False))])
    data=read(model)
    data['name']=title
    write(model,original_format(data))


def build(cell,filename,title,drives=None,bodies=None):
    from linked_models import cell_fingerprint, materialize
    p=components(cell,drives or [],bodies)

    def checked_model(model):
        save_model(p.steps,model,title)
        verify(model,drives or [],len(bodies or cell.parts),full=os.environ.get('CELL_FULL')=='1',
               exact=cell.slug in ('cycloidal-actuator','wire-edm','edm-wire-feed','wire-edm-xy','edm-dancer-feed') or os.environ.get('CELL_EXACT')=='1')

    # An explicit cell build always runs the requested motion checks, even on a cache hit.
    materialize(filename,cell_fingerprint(title,p.steps),checked_model,rebuild=True)


def dump(x):
    if isinstance(x,dict):
        x={k:str(v) if k in ('name','standard') else v for k,v in x.items()}
    return json.dumps(x,ensure_ascii=False,allow_nan=False)


def item(path,data,specs,seat):
    variants=[dict(id='default',options={},specs=specs,seat=seat)]
    (path/'item.yml').write_text(''.join(f'{k}: {dump(v)}\n' for k,v in dict(data,variants=variants).items()))
    paragraphs=['# '+data['name'],data['description'],data['application'],data['principle']]
    for title,rows in [('Mechanical data',specs),('Installation',seat)]:
        if rows:paragraphs+=['## '+title,'\n'.join(f'- {k} — {v}' for k,v in rows.items())]
    if data.get('order'):
        paragraphs+=['## Order reference',data['order']]
    if data.get('machine'):
        paragraphs+=['## Assembly sequence','\n'.join(f'{i}. {s}' for i,s in enumerate(data['machine']['steps'],1))]
    if 'bom' in data:
        op=data['operation']
        names={j['key']:j['name'] for j in op['axes']}
        controls=[]
        for j in op['axes']:
            if j.get('driver'):
                control=f"Follows {names[j['driver']]} × {j['ratio']:.8g}"
            else:
                unit='mm' if j['kind']=='slider' else 'deg'
                control=f"Drive from {min(j['values']):.7g} to {max(j['values']):.7g} {unit}"
            members=', '.join(j['bodies'])
            effect='Moves '+members if members else 'Carries '+', '.join(k['name'] for k in op['axes'] if k['parent']==j['key'])
            controls.append(f"- {j['name']} — {control}. {effect}.")
        covers=(' Hide '+', '.join(op['covers'])+' to see the drive.') if op['covers'] else ''
        paragraphs+=['## Mechanical bill of materials','\n'.join(f"- {r['quantity']} × {r.get('order',r['item'])} ({r['variant']}) — {r['note']}" for r in data['bom']),
                     '## Manual motion in SolidCraft',
                     'Leave **Cycle = -1** and drag a moving part or choose **Assemble → Drive Joints**. Component properties list the connected parts.'+covers,
                     '\n'.join(controls),'## Operating cycle',
                     'Play **Operating cycle** in manual mode. Set **Cycle** from 0 to 100 to hold a pose. Set it back to **-1** to move freely. To return home use **0** then **-1**. Limits describe the example travel. Check clearance when moving axes independently.',
                     '\n'.join(f"- {j['name']} ({'mm' if j['kind']=='slider' else 'degrees'}) — "+' → '.join(f'{v:g}' for v in j['values']) for j in data['operation']['axes'])]
    (path/'README.md').write_text('\n\n'.join(paragraphs)+'\n')


def code_prefix(group,index):
    series=MACHINES if group in MACHINES else GROUPS
    return ('CNC' if group in MACHINES else 'IND')+f'.{list(series).index(group)+1:02}.{index:02}.'


def record(group,index,cell,owners,only_meta=False):
    folder=category(group)/cell.slug
    drives=axes(cell)
    n=len(drives[0]['values'])-1
    assert cell.purchases and drives and cell.seat,(cell.slug,'missing BOM, axes or seat')
    assert not cell.phases or len(cell.phases)==n,(cell.slug,'phase count',n,cell.phases)
    machine=group in MACHINES
    code=code_prefix(group,index)
    if machine:
        assert cell.steps and all(cell.machine[k] for k in ('area','application','drive')),cell.slug
        assert set(cell.machined)<=cell.stock_items.keys(),cell.slug
        assert cell.quoted<=cell.stock_items.keys() and not cell.quoted.intersection(cell.machined),cell.slug
        assert cell.quote_notes.keys()<=cell.quoted
        assert len(set((r['item'],r['variant']) for r in cell.purchases))==len(cell.purchases),cell.slug
    bom=[dict(row,code=code+f'{i:03}') for i,row in enumerate(cell.purchases,1)]
    if machine:
        linked={key for r in bom for key in (r['item'],(r['item'],r['variant']))}
        assert cell.orders.keys()<=linked,(cell.slug,cell.orders.keys()-linked)
        for row in bom:
            if ref:=cell.order(row):row['order']=ref
    tags=['machine','верстат','станок','чпу','чпк',*cell.machine.values()] if machine else ['робот','робототехніка','industrial robotics']
    data=dict(name=cell.name,standard=code+'000',source='Assembly',family='machine' if machine else 'robot-cell',description=cell.description,
              application=cell.application,principle=cell.principle,bom=bom,
              # Machine components have their own searchable records. Mixing
              # their thread sizes and lengths invents combinations in search.
              keywords=[*cell.tags,*tags] if machine else [*cell.tags,*tags,*[str(v[1]) for v in cell.stock_items.values()]],
              operation=dict(axes=drives,covers=getattr(cell,'covers',[]),phases=cell.phases or [f'Step {i+1}' for i in range(n)]))
    if machine:
        data['machine']=dict(cell.machine,steps=cell.steps)
        if cell.flex:data['operation']['flex']=cell.flex
    if not only_meta:
        cell.code=code+'000'
        build(cell,folder/'model.sc',cell.name,drives)
    item(folder,data,{'Cycle steps':str(n),'Moving axes':str(len(drives)),**cell.specs},cell.seat)
    for slug in cell.stock_items:
        owner=owners[slug]
        target=category(group+'-stock')/slug
        # A partial build may need another cell's missing part on a fresh checkout.
        # Use the same geometry as the full group and leave that cell's metadata alone.
        if owner is not cell and (only_meta or (target/'model.sc').is_file()):continue
        name,sku,specs,seat,bodies=owner.stock_items[slug]
        assert slug!=cell.slug,(slug,'use different slug for stock')
        if slug in owner.shared_stock:
            assert owner.shared_stock[slug]==target/'model.sc' and not bodies,slug
        elif not bodies:
            assert len(owner.stock_items)==1,(slug,'supply explicit bodies')
            bodies=list(owner.parts)
        if slug not in owner.shared_stock and not only_meta and os.environ.get('CELL_ASSEMBLIES')!='1':
            build(owner,target/'model.sc',name,bodies=bodies)
        if owner is not cell:continue
        note=next(r['note'] for r in bom if r['item']==slug)
        made = group=='joint-motors' or slug in MACHINED or slug in cell.machined
        info=dict(name=name,source='Custom' if made else 'Purchased',standard=str(sku),family='machine-stock' if machine else 'robot-stock',
                  description=note,application='Used in '+cell.name+'. '+cell.application,
                  principle='Machine from the specified blank. Check mating fits and clearances on a sample before assembly.' if made else 'Nominal installation geometry. Confirm the configuration, mounting dimensions and service connections against the selected supplier drawing.',
                  keywords=[str(sku)] if machine else [str(sku),*cell.tags])
        if machine and not made and slug in cell.orders:
            info['order']=cell.orders[slug]
            if info['order'] not in info['keywords']:info['keywords'].append(info['order'])
        if slug in cell.quoted:
            info['quote']=True
            info['principle']=cell.quote_notes.get(slug,'Request a supplier drawing and quotation for this interface. Dimensions are space allowances for integration.')
        item(target,info,specs or {'Reference':str(sku)},seat or (cell.seat if len(bom)==1 else {}))
    print(cell.slug,len(cell.parts),'bodies',len(drives),'axes',flush=True)


def index(group,items,title,description):
    if not items:return
    folder=category(group)
    folder.mkdir(exist_ok=True,parents=True)
    (folder/'index.yml').write_text(f'name: {dump(title)}\ndescription: {dump(description)}\nitems:\n'+
                                   ''.join(f'  - {name}/item.yml\n' for name in items))


def generate(group,selected=()):
    import traceback
    title,description=(MACHINES if group in MACHINES else GROUPS)[group]
    prefix='machine_' if group in MACHINES else 'cell_'
    designs=list(import_module(prefix+group.replace('-','_')).designs())
    ids=[c.slug for c in designs]
    owners={}
    for c in designs:
        for slug in c.stock_items:
            owners.setdefault(slug,c)
    assert len(ids)==len(set(ids)) and set(selected)<=set(ids),selected
    failed=[]
    for i,c in enumerate(designs,1):
        if selected and c.slug not in selected:continue
        try:
            record(group,i,c,owners,os.environ.get('CELL_META')=='1')
        except Exception as exc:
            failed.append(c.slug)
            print('FAILED',c.slug,str(exc)[:600],flush=True)
            if selected:traceback.print_exc(limit=4)
    index(group,ids,title,description)
    index(group+'-stock',owners,title+' · parts','Components and mounting geometry for '+title.lower()+'.')
    if failed:sys.exit('Failed: '+', '.join(failed))


if __name__=='__main__':
    generate(sys.argv[1],sys.argv[2:])
