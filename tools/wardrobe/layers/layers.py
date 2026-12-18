# Extends the registered 1.3 data and callbacks in the same Blender text namespace.
appearance=json.loads(bpy.data.texts['appearance'].as_string())
styles=appearance['styles']
colors=appearance['shades']
for lang,labels in appearance['labels'].items():words[lang].update(labels)
layer_keys=['hair','head','accessories','base_top','base_bottom','top','bottom','outer','feet']
def visible(s,slot):return '' if s.get('hidden_'+slot,False) else s[slot]
def item(s,k):
    if k=='accessories':return ''
    if k in bases:return k if s['present_'+k] else ''
    return s[k]

def show_object(o,enabled):
    if o.hide_viewport==enabled:o.hide_viewport=not enabled
    if o.hide_render==enabled:o.hide_render=not enabled

def hair_update(s):
    objs=bpy.data.objects
    current=visible(s,'hair')
    tint=colors.get(s['hair_color'],s.forma_tint)
    mod=objs['Forma'].modifiers['Bob visibility']
    if mod.show_viewport!=(current!='bob02'):mod.show_viewport=mod.show_render=current!='bob02'
    for name in styles:
        if name!='bob02':
            ob=objs[name]
            show_object(ob,name==current)
            if name==current:
                for a,b in zip(list(ob.data.shape_keys.key_blocks)[1:],list(objs['Forma'].data.shape_keys.key_blocks)[1:]):
                    if a.value!=b.value:a.value=b.value
        if name==current:
            node=bpy.data.materials[name].node_tree.nodes['Hair tint']
            if tuple(node.outputs[0].default_value[:3])!=tuple(tint):node.outputs[0].default_value=(*tint,1)

def bases_update(s):
    for name,slot in bases.items():
        covered=bool(visible(s,slot))
        amt=getattr(s,'alpha_'+name)
        active=bool(item(s,name)) and not s['hidden_'+name] and amt<100
        show_object(bpy.data.objects[name],not covered and active)
        show_object(bpy.data.objects['lining_'+name],not covered and (not active or amt>0))
        bs=bpy.data.materials[name].node_tree.nodes['Principled BSDF']
        if abs(bs.inputs['Alpha'].default_value-(1-amt/100))>.0001:bs.inputs['Alpha'].default_value=1-amt/100

def setfit(name,q,x,y,z,s):
    # Evaluate pattern adjustments from the cached rest state, never cumulatively.
    if name in ('jacket','blazer'):
        side=np.abs(x)
        torso=np.clip((.258-side)/.068,0,1)
        waist=np.exp(-((z-1.024)/.144)**2)
        chest=np.exp(-((z-1.181)/.118)**2)
        shoulder=np.exp(-((z-1.302)/.061)**2)
        hem=np.clip((z-.74)/.1,0,1)
        strength=1 if name=='jacket' else .45
        if s['outer_size']=='XL' and name=='jacket':strength*=.82
        if s['top']=='shirt' and name=='jacket':strength*=.86
        x-=strength*torso*np.sign(x)*np.clip(side/.135,0,1)*(.022*waist+.011*chest+.006*shoulder+.008)*hem
        y-=strength*torso*np.clip((y+.022)/.095,-1,1)*(.018*waist+.009*chest+.007)*hem
        z-=strength*shoulder*.005*np.clip(side/.17,0,1)*torso
        # Bring long cuffs towards the wrist without shrinking the entire sleeve.
        cuff=np.clip((side-.34)/.155,0,1)
        x-=np.sign(x)*cuff*strength*.018
        z+=cuff*strength*.013
    if name==s['top'] and s['bottom'] and s['tucked']:
        hem=np.clip((1.0-z)/.105,0,1)*np.clip((.24-np.abs(x))/.06,0,1)
        x*=1-.09*hem;y*=1-.095*hem
    if name==s['bottom'] and s['top'] and s['tucked']:
        f=np.clip((z-.8)/.12,0,1)
        x*=1+.044*f;y*=1+.054*f
    if name==s['bottom'] and s['feet'] and s['boots_out']:
        f=np.clip((.26-z)/.125,0,1)
        x-=(x-.136*np.sign(x))*.32*f;y*=1-.34*f

def effective(s):
    # Read the active stack without deleting hidden selections.
    class Active:
        def __getitem__(self,k):return visible(s,k) if k in slots else s[k]
        def __getattr__(self,k):return getattr(s,k)
        def __setitem__(self,k,v):s[k]=v
    return Active()
def refresh(s):
    fit_active(effective(s))
    bases_update(s)
    hair_update(s)
def tint_changed(s,context):
    s['hair_color']='customhair';hair_update(s)
def base_changed(s,context):
    bases_update(s);s['pairs']=-1
def update_state(s,k,act):
    if act=='focus':
        s['focus']=k;return
    if act=='order':
        key='tucked' if k=='top' else 'boots_out'
        s[key]=not s[key]
    elif act=='eye':
        if not item(s,k):return
        s['hidden_'+k]=not s['hidden_'+k]
    elif act=='remove':
        old=item(s,k)
        if not old:return
        s['last_'+k]=old
        if k in bases:s['present_'+k]=False
        else:s[k]=''
        s['hidden_'+k]=False
    elif act=='restore':
        old=s.get('last_'+k,'')
        if not old or (k in slots and not allowed(s,k,old)):return
        if k in bases:s['present_'+k]=True
        else:s[k]=old
        s['hidden_'+k]=False
    s['focus']=k
    refresh(s)

def init_layers(s):
    for k in layer_keys:
        if 'hidden_'+k not in s:s['hidden_'+k]=False
    for k in bases:
        if 'present_'+k not in s:s['present_'+k]=True
    for k,v in dict(hair='bob02',hair_color='brown',tucked=False,boots_out=False,focus='hair').items():
        if k not in s:s[k]=v
def hair_prop():
    def entries(s,context):
        key=('hair',s['wear_language'])
        if key not in enum_storage:
            t=words[s['wear_language']]
            rows=[('nonehair',visual(t['nonehair']),'','X',0)]
            rows.extend((n,visual(t[n]),visual(t[n]),previews[n].icon_id if previews and n in previews else 'USER',i+1) for i,n in enumerate(styles))
            enum_storage[key]=rows[::-1] if t['direction']=='rtl' else rows
        return enum_storage[key]
    def get(s):return styles.index(s['hair'])+1 if s['hair'] else 0
    def select(s,i):
        if not i:update_state(s,'hair','remove');return
        s['hair']=styles[i-1];s['focus']='hair';s['hidden_hair']=False
        hair_update(s);s['pairs']=-1
    return bpy.props.EnumProperty(items=entries,get=get,set=select)
def extra_setup():
    if previews:
        folder=Path(bpy.data.filepath).parent/'Thumbnails'
        for name in styles:
            f=folder/(name+'.png')
            if f.exists():previews.load(name,str(f),'IMAGE')
    bpy.types.Scene.visual_hair=hair_prop()

def draw_manager(panel,ctx):
    s=ctx.scene
    if 'focus' not in s:return
    t=words[s['wear_language']];rtl=t['direction']=='rtl'
    label=visual if rtl else str
    ui=panel.layout
    compact=ctx.region.type=='TOOLS' and ctx.region.width<150
    def button(row,action,key,title,icon='NONE',selected=False,preview=0):
        kw={'icon_value':preview} if preview else {'icon':icon}
        row.operator('forma.choose',text='' if compact else label(t[title]),translate=False,depress=selected,**kw).action=action+':'+key
    if compact:ui.popover(panel='FORMA_PT_stack',text='',icon='PREFERENCES')
    ui.label(text='' if compact else label(t['manager']),icon='RENDERLAYERS')
    order=list(layer_keys)
    if s['tucked']:order[5:7]=['bottom','top']
    if s['boots_out']:order.insert(order.index('bottom'),order.pop())
    for k in order:
        name=item(s,k);hidden=s['hidden_'+k]
        thumb=previews[name].icon_id if previews and name in previews else 0
        box=ui.box() if not compact else ui
        if not compact:
            row=box.row()
            row.alignment='RIGHT' if rtl else 'LEFT'
            status='hidden' if hidden else 'active'
            if k in bases and getattr(s,'alpha_'+k)>=100:status='hidden'
            if not name:status='removed' if s.get('last_'+k) else 'none'
            elif k in bases and visible(s,bases[k]):status='covered'
            row.label(text=label(t.get(k,t['base'])+' · '+t[status]),translate=False)
        button(box,'focus',k,name or k,'RADIOBUT_ON' if name else 'RADIOBUT_OFF',s['focus']==k,thumb)
        if compact:continue
        if name:
            row=box.row(align=True)
            actions=[('eye','show' if hidden else 'hide','HIDE_ON' if hidden else 'HIDE_OFF'),('remove','remove','X')]
            for act,text,ic in (actions[::-1] if rtl else actions):button(row,act,k,text,ic)
            if k in bases:box.prop(s,'alpha_'+k,text=label(t['transparency']),slider=True,translate=False)
            if k=='top' and s['bottom']:button(box,'order',k,'outsidehem' if s['tucked'] else 'inside','ARROW_LEFTRIGHT')
            if k=='feet' and s['bottom']:button(box,'order',k,'underfoot' if s['boots_out'] else 'ankle','ARROW_LEFTRIGHT')
        elif s.get('last_'+k):button(box,'restore',k,'restore','LOOP_BACK')
    ui.separator()
class LayerPanel(bpy.types.Panel):
    bl_idname='FORMA_PT_stack'
    bl_label='Forma 1.4'
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category='Forma +'
    draw=draw_manager
