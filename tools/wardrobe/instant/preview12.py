import bpy,json,math
from mathutils import Vector
exec(bpy.data.texts['fit.py'].as_string())
catalog,tapes,words,slots,over=json.loads(bpy.data.texts['data'].as_string())
profiles={'average':{},'slim':{'mass':-.85},'heavy':{'mass':1},'broad':{'breadth':.65},'wide':{'pelvis':.65}}
controls=('mass','stature','breadth','bust','midriff','pelvis')
items={slot:[n for n,item in catalog.items() if item[0]==slot] for slot in slots}
cache={}
busy=False

def array(data,field):
    result=np.empty(len(data)*3,dtype='f')
    data.foreach_get(field,result)
    return result.reshape(-1,3)

def prepare():
    keys=bpy.data.objects['Forma'].data.shape_keys.key_blocks
    base=array(keys[0].data,'co')
    changes=np.array([array(k.data,'co')-base for k in list(keys)[1:]])
    cache.clear()
    for name in catalog:
        mesh=bpy.data.objects[name].data
        bound=np.array([v.value for v in mesh.attributes['bind'].data])
        targets={k:array(mesh.attributes['fit_'+k].data,'vector') for k in sizes if 'fit_'+k in mesh.attributes}
        cache[name]=(targets,changes[:,bound,:].copy())
    m=bpy.data.objects['Legs'].data
    bound=np.array([v.value for v in m.attributes['bind'].data])
    cache['legs']=(array(m.attributes['pattern'].data,'vector'),changes[:,bound,:].copy())
    cache['last']={}
    cache['tape']=(np.array(tapes[0]),np.cumsum([0]+tapes[1][:-1]))

def allowed(s,slot,name):
    if not name:return True
    if slot=='outer':return s['top'] in over[name]
    if slot=='top' and s['outer']:return name in over[s['outer']]
    return True

def refresh(s):
    if not cache:prepare()
    obj=bpy.data.objects['Forma']
    keys=obj.data.shape_keys.key_blocks
    mass=s.forma_mass
    values={'MassUp':max(mass,0),'MassDown':max(-mass,0)}
    values.update({k.title():getattr(s,'forma_'+k) for k in controls[1:]})
    weights=tuple(values.get(k.name,k.value) for k in list(keys)[1:])
    for k,v in zip(list(keys)[1:],weights):
        if k.value!=v:k.value=v
    w=np.asarray(weights,dtype='f')
    edges,starts=cache['tape']
    lengths=np.linalg.norm(np.einsum('ijk,j->ik',edges,[1,*w[:14]]),axis=1)
    body=dict(zip(('height','span','chest','waist','hip','thigh'),np.add.reduceat(lengths,starts)))
    reports={}
    legs=bpy.data.objects['Legs']
    short=s['bottom'] in ('shorts','skirt')
    if short and cache['last'].get('legs')!=weights:
        start,changes=cache['legs']
        legs.data.vertices.foreach_set('co',(start+np.einsum('i,ijk->jk',w,changes)).ravel())
        legs.data.update()
        cache['last']['legs']=weights
    if legs.hide_viewport==short:legs.hide_viewport=legs.hide_render=not short
    for slot in slots:
        name=s[slot]
        if not name:continue
        row=catalog[name]
        size=s[slot+'_size']
        targets,morphs=cache[name]
        signature=(weights,size,s['bottom'] if slot in ('top','outer','feet') else '',s['bottom_size'] if s['bottom'] and slot in ('top','outer') else '',s['top'] if slot=='outer' else '',s['top_size'] if slot=='outer' and s['top'] else '')
        if cache['last'].get(name)!=signature:
            q=targets[size]+np.einsum('i,ijk->jk',w,morphs)
            x,y,z=q.T
            if slot=='feet' and s['bottom'] in ('trousers','jeans',''):
                # Keep the upper sock/shaft under the pant leg.
                shrink=.26*np.clip((z-.074)/.055,0,1)
                x-=(x-.136*np.sign(x))*shrink
                y*=1-shrink
            if slot in ('outer','top') and s['bottom']:
                spread=max(0,sizes[s['bottom_size']]-sizes[size])/628
                f=spread*np.clip((1.02-z)/.1,0,1)/np.maximum(.05,np.hypot(x,y))
                x+=x*f;y+=y*f
            if slot=='outer' and s['top']:
                f=(.007+max(0,sizes[s['top_size']]-sizes[size])/628)*np.clip((.27-abs(x))/.09,0,1)/np.maximum(.06,np.hypot(x,y))
                x+=x*f;y+=y*f
            mesh=bpy.data.objects[name].data
            mesh.vertices.foreach_set('co',q.ravel());mesh.update()
            cache['last'][name]=signature
        if row[2]:reports[name]=assess(row,size,body)
    for name,row in catalog.items():
        o=bpy.data.objects[name];hide=s[row[0]]!=name
        if o.hide_viewport!=hide:o.hide_viewport=hide
        if o.hide_render!=hide:o.hide_render=hide
    for slot in ('top','bottom'):
        mod=obj.modifiers['Base '+slot]
        if mod.show_viewport!=bool(s[slot]):mod.show_viewport=mod.show_render=bool(s[slot])
    s['fit']=json.dumps(reports)
    s['pairs']=-1

def intersections(s):
    # Expensive diagnostics stay off the slider path. Only selected slots participate.
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    def tree(name):
        return BVHTree.FromObject(bpy.data.objects[name],graph)
    previous=[tree('Forma')]
    if not bpy.data.objects['Legs'].hide_viewport:previous.append(tree('Legs'))
    total=0
    for slot in slots:
        if not s[slot]:continue
        current=tree(s[slot])
        total+=sum(len(current.overlap(other)) for other in previous)
        previous.append(current)
    return total

def pending():
    if 'Forma' in bpy.data.objects:refresh(bpy.context.scene)
def edited(s,context):
    if busy:return
    s['wear_body']='custom'
    if bpy.app.background:refresh(s)
    elif not bpy.app.timers.is_registered(pending):
        bpy.app.timers.register(pending,first_interval=.016)

def preset(s,name):
    global busy
    busy=True
    try:
        for c in controls:setattr(s,'forma_'+c,profiles[name].get(c,0))
        s['wear_body']=name
    finally:busy=False
    refresh(s)

def initialize(s):
    for slot in slots:
        if slot not in s:s[slot]={'top':'tee','bottom':'trousers'}.get(slot,'')
        if slot+'_size' not in s:s[slot+'_size']='M'
    s['version']='1.2'
    prepare()
    refresh(s)
def inspect_view(s,space,key):
    cam=s.camera
    cam.location={'front':(0,-3,.82),'side':(3,0,.82),'rear':(0,3,.82)}[key]
    cam.rotation_euler=(Vector((0,0,.82))-cam.location).to_track_quat('-Z','Y').to_euler()
    region=space.region_3d
    region.view_location=(0,0,.82)
    region.view_distance=2.65
    region.view_rotation=cam.rotation_euler.to_quaternion()
    region.view_perspective='ORTHO'
    space.lock_camera=False

class Wear(bpy.types.Operator):
    bl_idname='forma.choose'
    bl_label='Forma'
    action:bpy.props.StringProperty()
    def execute(self,context):
        s=context.scene
        act,_,key=self.action.partition(':')
        def next_value(seq,current):
            seq=list(seq)
            return seq[(seq.index(current)+1)%len(seq)] if current in seq else seq[0]
        if act=='language':s['wear_language']=next_value(words,s['wear_language'])
        elif act=='scan':s['pairs']=intersections(s)
        elif act=='body':preset(s,next_value(profiles,s['wear_body']))
        elif act=='reset':preset(s,'average')
        elif act in ('front','side','rear'):inspect_view(s,context.space_data,act)
        elif key in slots:
            if act=='remove':s[key]=''
            elif act=='size' and s[key] and catalog[s[key]][2]:
                s[key+'_size']=next_value(sizes,s[key+'_size'])
            elif act=='cycle':
                choices=[n for n in items[key] if allowed(s,key,n)]
                if not choices:
                    self.report({'WARNING'},words[s['wear_language']]['conflict'])
                    return {'CANCELLED'}
                s[key]=next_value(choices,s[key])
            else:return {'CANCELLED'}
            refresh(s)
        else:return {'CANCELLED'}
        if context.area:context.area.tag_redraw()
        return {'FINISHED'}

class Fitting(bpy.types.Panel):
    bl_idname='FORMA_PT_fitting'
    bl_label='Forma 01   /   1.2'
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category='Forma'
    def draw(self,context):
        s=context.scene;t=words[s['wear_language']]
        rtl=t['direction']=='rtl'
        show=visual if rtl else str
        def button(layout,act,label,icon='NONE'):
            layout.operator('forma.choose',text=show(label),translate=False,icon=icon).action=act
        def line(box,text):
            r=box.row();r.alignment='RIGHT' if rtl else 'LEFT'
            r.label(text=show(text),translate=False)
        layout=self.layout
        button(layout,'language',t['language']+'   /   '+t['name'],'WORLD')
        box=layout.box()
        line(box,t['body'])
        button(box,'body',t[s['wear_body']])
        for c in controls:box.prop(s,'forma_'+c,text=show(t[c]),translate=False,slider=True)
        button(box,'reset',t['reset'])
        for section in ('upper','lower','accessories'):
            box=layout.box();line(box,t[section])
            for slot,group in slots.items():
                if group!=section:continue
                name=s[slot]
                button(box,'cycle:'+slot,t[slot]+'  ·  '+t[name or 'none'])
                if not name:continue
                row=box.row(align=True)
                def size():
                    if catalog[name][2]:button(row,'size:'+slot,t['size']+' '+s[slot+'_size'])
                    else:line(row,t['one'])
                def remove():button(row,'remove:'+slot,t['remove'],'X')
                for action in ([remove,size] if rtl else [size,remove]):action()
        box=layout.box();line(box,t['inspection'])
        row=box.row(align=True)
        for k in (['rear','side','front'] if rtl else ['front','side','rear']):button(row,k,t[k])
        value=str(s['pairs']).translate(str.maketrans('0123456789',t['digits']))
        button(box,'scan',t['pairs']+('  '+value if s['pairs']>=0 else ''))
        line(layout,t['ease'])
        for g,zones in json.loads(s['fit']).items():
            line(layout,t[g])
            for zone,(_,ease,status) in zones.items():
                number=format(ease,'.1f').translate(str.maketrans('0123456789.',t['digits']+t['decimal']))
                line(layout,'  '.join((t[zone],t[status],number,t['cm'])))
        if s['outer']:line(layout,t['layers'])
def open_panel():
    for area in bpy.context.screen.areas:
        if area.type!='VIEW_3D':continue
        space=area.spaces.active
        space.show_region_ui=True
        space.overlay.show_overlays=False
        space.shading.type='SOLID'
        space.shading.color_type='TEXTURE'
        inspect_view(bpy.context.scene,space,'front')
        for region in area.regions:
            if region.type=='UI':
                try:region.active_panel_category='Forma'
                except (RuntimeError,TypeError,AttributeError):pass
        area.tag_redraw()
def register():
    for c in controls:
        bound=1 if c=='mass' else .65
        setattr(bpy.types.Scene,'forma_'+c,bpy.props.FloatProperty(min=-bound,max=bound,precision=2,update=edited))
    initialize(bpy.context.scene)
    for cls in [Wear,Fitting]:
        old=getattr(bpy.types,cls.__name__,None) or getattr(bpy.types,cls.bl_idname,None)
        if old:bpy.utils.unregister_class(old)
        bpy.utils.register_class(cls)
    if not bpy.app.background:bpy.app.timers.register(open_panel,first_interval=.8)
if __name__=='__main__':register()
