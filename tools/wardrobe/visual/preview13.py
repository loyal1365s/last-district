import bpy,json,math
from mathutils import Vector
exec(bpy.data.texts['fit.py'].as_string())
catalog,tapes,words,slots,over=json.loads(bpy.data.texts['data'].as_string())
style=json.loads(bpy.data.texts['style'].as_string())
profiles=style['profiles']
anchors=json.loads(bpy.data.texts['anchors'].as_string()) if 'anchors' in bpy.data.texts else {}
for lang in words:words[lang].update(style['labels'][lang])
bases={k:v['coveredBy'] for k,v in style['layers'].items() if 'coveredBy' in v}
controls=('mass','stature','breadth','bust','midriff','pelvis','athletic','belly','upperleg','upperarm','calf')
morph_ids={'upperarm':'UpperArm','upperleg':'UpperLeg'}
def morph(k):return morph_ids.get(k,k.title())
items={slot:[n for n,item in catalog.items() if item[0]==slot] for slot in slots}
cache={}
busy=False

def array(data,field):
    result=np.empty(len(data)*3,dtype='f')
    data.foreach_get(field,result)
    return result.reshape(-1,3)

def prepare():
    chunks=[]
    for name in ['Forma',*bases]:
        keys=bpy.data.objects[name].data.shape_keys.key_blocks
        base=array(keys[0].data,'co')
        chunks.append(np.array([array(k.data,'co')-base for k in list(keys)[1:]]))
    changes=np.concatenate(chunks,axis=1)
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
    values.update({morph(k):getattr(s,'forma_'+k) for k in controls[1:]})
    weights=tuple(values.get(k.name,k.value) for k in list(keys)[1:])
    for k,v in zip(list(keys)[1:],weights):
        if k.value!=v:k.value=v
    for name,slot in bases.items():
        garment=bpy.data.objects[name]
        for k,v in zip(list(garment.data.shape_keys.key_blocks)[1:],weights):
            if k.value!=v:k.value=v
        hide=bool(s[slot])
        if garment.hide_viewport!=hide:garment.hide_viewport=garment.hide_render=hide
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
            # Compact-support interpolation in control space. Never carry a
            # contact correction into an outfit with a different lower layer.
            for profile,grade,target,offsets in anchors.get(name,[]):
                if size!=grade:continue
                if target!='Forma' and (s['bottom']!=target or s['bottom_size']!=size):continue
                d2=sum((getattr(s,'forma_'+k)-profiles[profile].get(k,0))**2 for k in controls)
                if d2>=.16:continue
                delta=np.asarray(offsets)
                q[delta[:,0].astype(int)]+=delta[:,1:]*(1-d2/.16)**2
            mesh=bpy.data.objects[name].data
            mesh.vertices.foreach_set('co',q.ravel());mesh.update()
            cache['last'][name]=signature
        if row[2]:reports[name]=assess(row,size,body)
    for name,row in catalog.items():
        o=bpy.data.objects[name];hide=s[row[0]]!=name
        if o.hide_viewport!=hide:o.hide_viewport=hide
        if o.hide_render!=hide:o.hide_render=hide
    jacket=bpy.data.objects['jacket']
    lift={'tee':.006,'shirt':.012}.get(s['top'],0)
    if 'Sleeve ease' in jacket.modifiers:
        jacket.modifiers['Sleeve ease'].strength=lift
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
    for base,slot in bases.items():
        if not s[slot]:previous.append(tree(base))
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
    s['version']='1.3'
    for name in [*bases,'tone']:
        if name not in s:s[name]='sand' if name=='tone' else 'slate'
        shade(s,name)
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

def shade(s,name):
    if name=='tone':
        g=bpy.data.materials['Human'].node_tree
        g.nodes['Complexion'].outputs[0].default_value=(*style['tones'][s[name]],1)
    else:
        mat=bpy.data.materials[name]
        rgba=(*style['colors'][s[name]],1)
        mat.diffuse_color=rgba
        mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=rgba

def pick(s,slot,name):
    if name and (name not in items[slot] or not allowed(s,slot,name)):return False
    s[slot]=name
    refresh(s)
    return True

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
        elif act=='shade':
            s[key]=next_value(style['tones' if key=='tone' else 'colors'],s[key])
            shade(s,key)
        elif act=='scan':s['pairs']=intersections(s)
        elif act=='body':preset(s,next_value(profiles,s['wear_body']))
        elif act=='reset':preset(s,'average')
        elif act in ('front','side','rear'):inspect_view(s,context.space_data,act)
        elif act=='pick':
            if not pick(s,catalog[key][0],key):return {'CANCELLED'}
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
    bl_label='Forma 01   /   1.3'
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
        button(box,'shade:tone',t['tone']+' · '+t[s['tone']])
        line(layout,t['wardrobe'])
        for slot in [*sorted(slots,key=lambda x:style['layers'][x]['order']), 'accessories']:
            box=layout.box()
            line(box,t[slot])
            if not items.get(slot):
                line(box,t['empty'])
                continue
            name=s[slot]
            if previews:
                box.template_icon_view(s,'visual_'+slot,show_labels=True,scale=4.2,scale_popup=6.0)
            else:button(box,'cycle:'+slot,t['different'])
            if not name:
                line(box,t['none'])
                continue
            line(box,t['on']+' · '+t[name])
            row=box.row(align=True)
            def size():
                if catalog[name][2]:button(row,'size:'+slot,t['size']+' '+s[slot+'_size'])
                else:line(row,t['one'])
            def remove():button(row,'remove:'+slot,t['remove'],'X')
            for action in ([remove,size] if rtl else [size,remove]):action()
        line(layout,t['base'])
        for name,slot in bases.items():
            box=layout.box()
            if previews and name+'_slate' in previews:
                box.template_icon_view(s,'visual_'+name,show_labels=True,scale=3.2,scale_popup=5.0)
            line(box,t[name]+' · '+t['covered' if s[slot] else 'on'])
            button(box,'shade:'+name,t['color']+' · '+t[s[name]])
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
        space.shading.type='MATERIAL'
        space.shading.color_type='TEXTURE'
        inspect_view(bpy.context.scene,space,'front')
        for region in area.regions:
            if region.type=='UI':
                try:region.active_panel_category='Forma'
                except (RuntimeError,TypeError,AttributeError):pass
        area.tag_redraw()
previews=None
enum_storage={}
def choices(slot,s):
    t=words[s['wear_language']]
    show=visual if t['direction']=='rtl' else str
    valid=[n for n in items[slot] if allowed(s,slot,n)]
    key=(slot,s['wear_language'],tuple(valid))
    if key not in enum_storage:
        entries=[('empty',show(t['none']),'','X',0)]
        for n in valid:
            entries.append((n,show(t[n]),show(t[n]),previews[n].icon_id if previews else 'MESH_DATA',items[slot].index(n)+1))
        if t['direction']=='rtl':entries.reverse()
        enum_storage[key]=entries
    return enum_storage[key]

def icon_property(slot):
    def entries(s,context):return choices(slot,s)
    def get(s):return items[slot].index(s[slot])+1 if s[slot] else 0
    def set_value(s,value):pick(s,slot,items[slot][value-1] if value else '')
    return bpy.props.EnumProperty(items=entries,get=get,set=set_value)

def palette(slot):
    colors=list(style['colors'])
    def entries(s,context):
        key=(slot,s['wear_language'])
        if key not in enum_storage:
            text=words[s['wear_language']]
            rows=[(c,visual(text[c]),visual(text[c]),previews[slot+'_'+c].icon_id,i) for i,c in enumerate(colors)]
            enum_storage[key]=rows[::-1] if text['direction']=='rtl' else rows
        return enum_storage[key]
    def get(s):return colors.index(s[slot])
    def set_value(s,value):
        s[slot]=colors[value]
        shade(s,slot)
    return bpy.props.EnumProperty(items=entries,get=get,set=set_value)

def setup_cards():
    global previews
    import bpy.utils.previews
    folder=Path(bpy.data.filepath).parent/'Thumbnails'
    if all((folder/(n+'.png')).exists() for n in [*catalog,*bases]):
        previews=bpy.utils.previews.new()
        for name in [*catalog,*bases]:previews.load(name,str(folder/(name+'.png')),'IMAGE')
        for base in bases:
            names=[base+'_'+c for c in style['colors']]
            if all((folder/(n+'.png')).exists() for n in names):
                for n in names:previews.load(n,str(folder/(n+'.png')),'IMAGE')
                setattr(bpy.types.Scene,'visual_'+base,palette(base))
    for slot in slots:setattr(bpy.types.Scene,'visual_'+slot,icon_property(slot))

def register():
    for c in controls:
        bound=1 if c=='mass' else .65
        setattr(bpy.types.Scene,'forma_'+c,bpy.props.FloatProperty(min=0 if c=="athletic" else -bound,max=1 if c=="athletic" else bound,precision=2,update=edited))
    initialize(bpy.context.scene)
    setup_cards()
    for cls in [Wear,Fitting]:
        old=getattr(bpy.types,cls.__name__,None) or getattr(bpy.types,cls.bl_idname,None)
        if old:bpy.utils.unregister_class(old)
        bpy.utils.register_class(cls)
    if not bpy.app.background:bpy.app.timers.register(open_panel,first_interval=.8)
if __name__=='__main__':register()
