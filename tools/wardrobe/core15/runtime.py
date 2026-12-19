cfg=json.loads(bpy.data.texts['designs'].as_string())
designs=cfg['designs']
fabrics=cfg['fabrics']
objs=bpy.data.objects
profiles.setdefault('broad',dict(breadth=.63,bust=.26,upperarm=.26,mass=.25))
words['en']['broad']='Broad';words['fa']['broad']='چهارشانه'
def fabric(o,kind):
    o['fabric']=kind
    g=o.data.materials[0].node_tree
    bs=g.nodes['Principled BSDF']
    rough,alpha,sheen=fabrics[kind]
    def node(t,x,y):
        q=g.nodes.new('ShaderNode'+t);q.location=(x,y);return q
    def connect(src,to):g.links.new(src,to)
    def calc(op,a,b,x,y):
        q=node('Math',x,y);q.operation=op
        connect(a,q.inputs[0])
        if isinstance(b,float):q.inputs[1].default_value=b
        else:connect(b,q.inputs[1])
        return q.outputs[0]
    if 'Density' not in g.nodes:
        density=node('Value',-560,-990);density.name='Density'
        col=bs.inputs['Base Color']
        if col.is_linked:
            tint=node('MixRGB',-240,510);tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1
            connect(col.links[0].from_socket,tint.inputs[1]);connect(tint.outputs[0],col)
            tint.inputs[2].default_value=(1,1,1,1);tint.name='Textile tint'
        uv=node('TexCoord',-1620,-820).outputs['UV']
        bands=[]
        for i,axis in enumerate('XY'):
            w=node('TexWave',-1400,-700-i*410);w.bands_direction=axis
            connect(uv,w.inputs[0]);w.inputs['Scale'].default_value=95
            bands.append(calc('GREATER_THAN',w.outputs[0],.78,-1140,-690-i*180))
        net=calc('MAXIMUM',*bands,-920,-720);net.node.name='net'
        vor=node('TexVoronoi',-1420,-1570);vor.inputs['Scale'].default_value=115
        connect(uv,vor.inputs[0])
        ring=calc('SINE',calc('MULTIPLY',vor.outputs[0],19.,-1140,-1470),0.,-945,-1470)
        lace=calc('MAXIMUM',calc('GREATER_THAN',ring,.17,-730,-1470),calc('MULTIPLY',net,.55,-720,-780),-514,-1350)
        lace.node.name='lace'
        alpha_out=calc('MULTIPLY',density.outputs[0],1.,-267,-1020);alpha_out.node.name='Weave'
        connect(alpha_out,bs.inputs['Alpha'])
        if not bs.inputs['Normal'].is_linked:
            noise=node('TexNoise',-1150,-2040);connect(uv,noise.inputs[0]);noise.inputs['Scale'].default_value=840
            bump=node('Bump',-820,-1920);bump.inputs['Distance'].default_value=.00034;bump.inputs['Strength'].default_value=.26
            connect(noise.outputs[0],bump.inputs['Height']);connect(bump.outputs[0],bs.inputs['Normal'])
    fac=g.nodes['Weave'].inputs[1]
    for link in list(fac.links):g.links.remove(link)
    if kind in ('net','lace'):connect(g.nodes[kind].outputs[0],fac)
    bs.inputs['Sheen Weight'].default_value=sheen
    bs.inputs['Roughness'].default_value=rough
    g.nodes['Density'].outputs[0].default_value=alpha
    if o.name in bases:setattr(bpy.context.scene,'alpha_'+o.name,(1-alpha)*100)
def locked(s,k):
    n=item(s,k)
    return bool(n and objs[n].q_lock)
def adjust(o,ctx):
    if 'pivot' not in o:return
    from mathutils import Euler
    p=Vector(o['pivot']);r=Euler(o.q_rot)
    scale=Vector((o.q_uniform,)*3 if o.q_link else o.q_scale)
    o.rotation_euler=r;o.scale=scale
    o.location=Vector(o.q_pos)+p-r.to_matrix()@Vector([a*b for a,b in zip(p,scale)])
    cache['last'].pop(o.name,None)
    refresh(ctx.scene)
def props():
    p=bpy.props;obj=bpy.types.Object
    obj.q_lock=p.BoolProperty()
    obj.q_link=p.BoolProperty(default=True,update=adjust)
    obj.q_uniform=p.FloatProperty(default=1,min=.7,max=1.3,update=adjust)
    obj.q_scale=p.FloatVectorProperty(default=(1,1,1),min=.7,max=1.3,update=adjust)
    obj.q_pos=p.FloatVectorProperty(subtype='TRANSLATION',min=-.3,max=.3,precision=3,update=adjust)
    obj.q_rot=p.FloatVectorProperty(subtype='EULER',update=adjust)
    obj.q_fit=p.FloatProperty(min=-1,max=1,update=adjust)
    obj.q_opacity=p.FloatProperty(min=0,max=100,subtype='PERCENTAGE',get=lambda o:o.data.materials[0].node_tree.nodes['Density'].outputs[0].default_value*100,set=opacity)
    obj.q_clear=p.FloatProperty(min=0,max=100,subtype='PERCENTAGE',get=lambda o:100-o.q_opacity,set=lambda o,v:opacity(o,100-v))
    bpy.types.Scene.q_mask=p.BoolProperty(update=lambda s,c:bases_update(s))
def opacity(o,v):
    if o.name in bases:setattr(bpy.context.scene,'alpha_'+o.name,100-v)
    else:o.data.materials[0].node_tree.nodes['Density'].outputs[0].default_value=v/100
    bases_update(bpy.context.scene)
def bases_update(s):
    for n,k in bases.items():
        amt=getattr(s,'alpha_'+n)
        show_object(objs[n],bool(item(s,n) and not s['hidden_'+n] and not visible(s,k) and not visible(s,'under') and amt<100))
        g=objs[n].data.materials[0].node_tree
        if 'Density' in g.nodes:g.nodes['Density'].outputs[0].default_value=1-amt/100
        mod=objs['Forma'].modifiers['TorsoCoverage' if k=='top' else 'HipCoverage']
        mod.show_render=mod.show_viewport=bool(s.q_mask and not objs[n].hide_render and amt==0 and objs[n].get('fabric') not in ('net','lace') and all(abs(x)<.00001 for x in [*objs[n].location,*objs[n].rotation_euler]) and tuple(objs[n].scale)==(1,1,1))
def detail(ui,s,t,label,button):
    k=s['focus'];n=item(s,k)
    ui.prop(s,'q_mask',text=label(t['check']))
    ui.prop(objs['Forma'].data.shape_keys.key_blocks['Cheek'],'value',text=label(t['face']))
    if not n:return
    o=objs[n];box=ui.box()
    button(box,'guard',k,'unlock' if o.q_lock else 'lock','LOCKED' if o.q_lock else 'UNLOCKED')
    if o.q_lock:return
    def prop(obj,key,title):box.prop(obj,key,text=label(t[title]),translate=False)
    for key,title in [('q_pos','position'),('q_rot','rotate'),('q_link','linked'),('q_uniform' if o.q_link else 'q_scale','scale3')]:prop(o,key,title)
    button(box,'zero',k,'resetitem')
    if k=='hair':return
    if n in catalog:
        prop(o,'q_fit','adjust')
        for title in ['closefit','regularfit','relaxed']:button(box,title,k,title)
    g=o.data.materials[0].node_tree
    bs=g.nodes['Principled BSDF']
    button(box,'material',k,o['fabric'])
    prop(o,'q_opacity','opacity');prop(o,'q_clear','transparency')
    prop(bs.inputs['Roughness'],'default_value','rough')
    col=g.nodes['Textile tint'].inputs[2] if 'Textile tint' in g.nodes else bs.inputs['Base Color']
    prop(col,'default_value','fabric')
    button(box,'swatch',k,'fabric','COLOR')
