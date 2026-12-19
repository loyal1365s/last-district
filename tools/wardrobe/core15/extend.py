def cut(start,end,new=''):
 global src
 i=src.index(start);j=src.index(end,i)
 src=src[:i]+new+src[j:]
def rep(a,b):
 global src
 assert a in src,a
 src=src.replace(a,b)
cut("    m=bpy.data.objects['Legs']","    cache['last']")
cut("    legs=bpy.data.objects['Legs']","    for slot in slots:")
cut("    if not bpy.data.objects['Legs']","    for slot in slots:",'''    total=0
    for base in bases:
        if not objs[base].hide_viewport:previous.append(tree(base))
''')
rep(" and s['hair']!='bob02'","")
rep("    mod=objs['Forma'].modifiers['Bob visibility']","    for k,v in zip(objs['Features'].data.shape_keys.key_blocks,objs['Forma'].data.shape_keys.key_blocks):k.value=v.value")
cut("    if mod.show_viewport","    for name in styles:")
rep("        if name!='bob02':","        if name in objs:")
cut('def bases_update','def setfit',(here/'runtime.py').read_text()+'\n')
rep("    changes=np.concatenate","    changes=np.concatenate")
rep("list(keys)[1:]]","list(keys)[1:] if k.name!='Cheek']")
rep("for k in list(keys)[1:])","for k in list(keys)[1:] if k.name!='Cheek')")
rep("    cache['last']={}","    cache['last']={}\n    cache['norm']={n:array(objs[n].data.vertices,'normal') for n in catalog}")
rep('    if name==s[\'top\']',"""        dart=(.006*chest+.008*waist+.004*shoulder)*torso*hem
        x-=np.clip(x/.12,-1,1)*dart
        y-=np.clip((y+.015)/.11,-1,1)*dart*np.where(y>0,1.05,.72)
        sleeve=np.clip((side-.24)/.11,0,1)
        y-=sleeve*np.clip(y/.068,-1,1)*.005
        z+=cuff*.004
    q+=cache['norm'][name]*objs[name].q_fit*(.0017 if name in designs else .009)
    if name==s['top']""")
rep("'accessories','base_top'","'accessories','under','base_top'")
rep("order[5:7]","order[6:8]")
rep("if k in bases and visible(s,bases[k])","if k in bases and (visible(s,bases[k]) or visible(s,'under'))")
rep('    if compact:ui.popover','    if not compact:detail(ui,s,t,label,button)\n    if compact:ui.popover')
rep('def register():','def register():\n    props()')
rep('def pick(s,slot,name):','def pick(s,slot,name):\n    if locked(s,slot):return False')
rep("        if not i:update_state","        if locked(s,'hair'):return\n        if not i:update_state")
rep("        s[slot]=colors[value]","        if locked(s,slot):return\n        s[slot]=colors[value]")
rep("        if act=='language':","""        if key in layer_keys and act not in ('focus','guard') and locked(s,key):return {'CANCELLED'}
        if act in ('guard','zero','material','swatch','closefit','regularfit','relaxed'):
            o=objs[item(s,key)]
            if act=='guard':
                o.q_lock=not o.q_lock;o.hide_select=o.q_lock
                o.lock_location=o.lock_rotation=o.lock_scale=(o.q_lock,)*3
            elif act=='zero':
                o.q_pos=o.q_rot=(0,0,0);o.q_scale=(1,1,1);o.q_uniform=1;o.q_fit=0
            elif act=='material':fabric(o,next_value(fabrics,o['fabric']));bases_update(s)
            elif act=='swatch':
                g=o.data.materials[0].node_tree
                col=g.nodes['Textile tint'].inputs[2] if 'Textile tint' in g.nodes else g.nodes['Principled BSDF'].inputs['Base Color']
                o['swatch']=(o.get('swatch',-1)+1)%len(style['colors'])
                col.default_value=(*list(style['colors'].values())[o['swatch']],1)
            else:o.q_fit={'closefit':-.72,'regularfit':0,'relaxed':1}[act]
        elif act=='language':""")
rep("    action:bpy","    bl_options={'REGISTER','UNDO'}\n    action:bpy")
rep("1.4'","1.5'")
rep("        z+=cuff*.004","""        z+=cuff*.004
        # Shape the lower sweep separately from the wrist and side seam.
        sweep=np.clip((1.018-z)/.20,0,1)*np.clip((.285-side)/.039,0,1)
        x-=sweep*np.clip(x/.21,-1,1)*(.024 if name=='jacket' else .009)
        y-=sweep*np.clip((y+.015)/.153,-1,1)*(.013 if name=='jacket' else .004)""")
rep("            box.prop(s,'alpha_'+name","            controlsrow=box.row();controlsrow.enabled=not locked(s,name)\n            controlsrow.prop(s,'alpha_'+name")
rep("if k in bases:box.prop","if k in bases and not locked(s,k):box.prop")
rep("if visible(s,slot) else 'on'","if visible(s,slot) or visible(s,'under') else 'on'")
rep("        box.prop(s,'forma_tint'","        tintrow=box.row();tintrow.enabled=not locked(s,'hair')\n        tintrow.prop(s,'forma_tint'")
rep("        if act in ('guard'","        if act=='haircolor' and locked(s,'hair'):return {'CANCELLED'}\n        if act in ('guard'")
rep("        return BVHTree.FromObject(bpy.data.objects[name],graph)","""        ob=objs[name].evaluated_get(graph)
        return BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],[tuple(f.vertices) for f in ob.data.polygons])""")
rep("    cache['last']={}","""    from mathutils.kdtree import KDTree
    verts=objs['Forma'].data.vertices
    kd=KDTree(len(verts))
    for v in verts:kd.insert(v.co,v.index)
    kd.balance()
    for n in designs:
        targets,_=cache[n]
        neighbours=[kd.find_n(Vector(pt),4) for pt in targets['M']]
        ids=np.asarray([[a[1] for a in row] for row in neighbours])
        weight=np.asarray([[1/(.00001+a[2]**2) for a in row] for row in neighbours],dtype='f')
        weight/=weight.sum(axis=1,keepdims=True)
        cache[n]=(targets,np.einsum('ijkl,jk->ijl',changes[:,ids],weight))
    cache['last']={}""")
