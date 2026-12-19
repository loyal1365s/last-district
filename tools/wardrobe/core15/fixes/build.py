from pathlib import Path
import bpy,bmesh,json,os,numpy as np
here=Path(__file__).parent
out=Path(os.environ['FIT_OUT'])
p=bpy.data.texts['preview.py'];src=p.as_string()
def rep(a,b):
 global src
 assert a in src,a
 src=src.replace(a,b)
rep('class Wear(', (here/'controls.py').read_text()+'\nclass Wear(')
rep('    for cls in [Wear,Fitting,LayerPanel]:','    for cls in [Wear,Fitting,LayerPanel,FORMA_GGT_axes]:')
rep("        if key in layer_keys and act", """        if act in ('clear','previous','inspect','move','rotation','scale','apply','cancel','zero') and not key:
            tool_command(s,act);return {'FINISHED'}
        if key in layer_keys and act""")
rep('    if not compact:detail(ui,s,t,label,button)','    if not compact:tools_ui(ui,s);detail(ui,s,t,label,button)')
rep("        line(box,t['body'])","        tools_ui(layout,s)\n        line(box,t['body'])")
rep('        box=layout.box()\n        tools_ui(layout,s)','        tools_ui(layout,s)\n        box=layout.box()')
rep('    o.location=Vector(o.q_pos)','    o.location=r.to_matrix()@Vector(o.q_pos)')
rep('        space.show_region_ui=True','        space.show_region_ui=True;space.show_gizmo=True')
rep("        s[slot]=colors[value]","        s['present_'+slot]=True;s['hidden_'+slot]=False;s['focus']=slot\n        s[slot]=colors[value];refresh(s)")
rep("    q+=cache['norm'][name]*objs[name].q_fit*(.0017 if name in designs else .009)",'''    side=np.abs(x)
    def peak(a,b):return np.exp(-((z-a)/b)**2)
    if name==s['bottom'] and name!='skirt':
        knee=peak(.444,.085)
        y+=.0055*knee*np.clip((y+.012)/.05,-1,1)
        x+=.003*knee*np.clip((x-.133*np.sign(x))/.047,-1,1)
        region=.63+.42*peak(.80,.12)+.36*peak(.61,.12)+.29*knee
    else:
        region=.58+.44*peak(1.02,.12)+.32*peak(1.19,.09)+.23*peak(1.295,.06)
        if name in ('jacket','blazer'):
            sleeve=np.clip((side-.235)/.098,0,1)
            y-=.006*sleeve*np.clip(y/.07,-1,1)
            x-=np.sign(x)*.004*peak(1.27,.064)*np.clip(side/.14,0,1)
            y-=np.clip(y/.11,-1,1)*.004*peak(1.025,.112)*(1-sleeve)
    q+=cache['norm'][name]*(region*objs[name].q_fit*(.0014 if name in designs else .009))[:,None]''')
p.clear();p.write(src)
body=bpy.data.objects['Forma']
g=bpy.data.materials['Human'].node_tree
uv=g.nodes.new('ShaderNodeUVMap');uv.uv_map=body.data.uv_layers.active.name
for n in g.nodes:
 if n.type=='TEX_IMAGE':g.links.new(uv.outputs[0],n.inputs[0])
 if n.type=='NORMAL_MAP':n.uv_map=uv.uv_map
for name in ['Diagnostic','Technical zones']:
 mat=bpy.data.materials.get(name) or bpy.data.materials.new(name)
 mat.use_nodes=True;mat.use_fake_user=True
 g=mat.node_tree;bs=g.nodes['Principled BSDF']
 mix=g.nodes.new('ShaderNodeMixRGB')
 mix.inputs[1].default_value=(.042,.14,.21,1);mix.inputs[2].default_value=(.017,.038,.076,1)
 if name=='Diagnostic':
    w=g.nodes.new('ShaderNodeWireframe');w.inputs[0].default_value=.00021
 else:
    w=g.nodes.new('ShaderNodeTexNoise');w.inputs['Scale'].default_value=370
 g.links.new(w.outputs[0],mix.inputs[0]);g.links.new(mix.outputs[0],bs.inputs[0])
 bs.inputs['Roughness'].default_value=.86
bpy.data.materials['Human'].use_fake_user=True
exec(src,globals())
for n in [*styles,*bases,*catalog]:objs[n]['committed']=snapshot(objs[n])
for n in designs:
 o=objs[n];m=o.data;bm=bmesh.new();bm.from_mesh(m)
 edge=[v for v in bm.verts if v.is_boundary]
 for _ in range(7):
    points=[]
    for v in edge:
        near=[e.other_vert(v).co for e in v.link_edges if e.is_boundary]
        if len(near)==2:points.append((v,.54*v.co+.23*(near[0]+near[1])))
    for v,pt in points:v.co=pt
 bm.normal_update()
 vg=o.vertex_groups.new(name='Hem binding');vg.add([v.index for v in edge],1,'REPLACE')
 for v in bm.verts:
    v.co+=v.normal*(.0016 if v.is_boundary else .00065)
 bm.to_mesh(m);bm.free()
 delta=array(m.vertices,'co')-array(m.attributes['fit_M'].data,'vector')
 for size in sizes:
    a=m.attributes['fit_'+size].data;a.foreach_set('vector',(array(a,'vector')+delta).ravel())
 o.modifiers['Bound edge'].thickness=.00135
 wrap=o.modifiers.new('Body clearance','SHRINKWRAP');wrap.target=body;wrap.wrap_method='NEAREST_SURFACEPOINT';wrap.wrap_mode='OUTSIDE';wrap.offset=.002
 o.modifiers.move(len(o.modifiers)-1,1)
 piping=o.modifiers.new('Rolled hem','DISPLACE');piping.vertex_group=vg.name;piping.strength=.002;piping.mid_level=.5
 o.modifiers.move(len(o.modifiers)-1,2)
s=bpy.context.scene;s['focus']='top'
prepare();refresh(s)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Fitting.blend'))
