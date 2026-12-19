import os,bpy,json
from pathlib import Path
out=Path(os.environ['FIT_OUT'])
folder=Path(__file__).parent
txt=bpy.data.texts['preview.py'];src=txt.as_string()
def rep(a,b):
 global src
 assert a in src,a
 src=src.replace(a,b)
bpy.data.texts.new('sizing.json').write((folder/'sizing.json').read_text())
rep('def prepare():',(folder/'tapes.py').read_text()+'\n'+(folder/'interface.py').read_text()+'\ndef prepare():')
rep("k.name!='Cheek'","k.name not in ('Cheek','Tailoring')")
rep("    cache['last']={}","    prep_cm(chunks,kd)\n    cache['last']={}")
rep('    weights=tuple(values',"""    values.update(Bust=0.,Reach=s.forma_reach,Inseam=s.forma_inseam)
    weights=tuple(values""")
i=src.index("    edges,starts=cache");j=src.index('    reports={}',i)
src=src[:i]+"    body=cm_update(s,w)\n"+src[j:]
rep("            x,y,z=q.T","            if name in cache['correction']:q+=cache['correction'][name]\n            x,y,z=q.T")
rep("    initialize(bpy.context.scene)","    cm_props()\n    initialize(bpy.context.scene)")
rep("        for c in controls:setattr", """        for k in ['rib','underbust','chest',*offsets]:s['set_'+k]=0.
        s['band_choice']=s['cup_choice']='manual'
        s.forma_reach=s.forma_inseam=0.
        for c in controls:setattr""")
rep("        for c in controls:box.prop(s,'forma_'+c,text=show(t[c]),translate=False,slider=True)","        cm_panel(layout,s,t,show,line)")
rep("        if act in ('clear','previous'", """        if act in ('band','cup','step'):
            choose_measure(s,act,key);return {'FINISHED'}
        if act in ('clear','previous'""")
rep("['Human','Technical zones']","['Human']")
txt.clear();txt.write(src)
for n in ['Forma','base_top','base_bottom']:
 o=bpy.data.objects[n];o.shape_key_add(name='Tailoring',from_mix=False)
o=bpy.data.objects['Forma'];m=o.data
# Retain an opaque neutral modesty finish, with continuous boundaries interpolated
# in undeformed coordinates instead of a different blue slot on whole polygons.
m.materials.pop(index=1)
for f in m.polygons:f.material_index=0
mat=m.materials[0];g=mat.node_tree
attr=m.attributes.new('CutCoordinates','FLOAT_VECTOR','POINT')
for v in m.vertices:attr.data[v.index].vector=v.co
def node(typ,x,y):
 n=g.nodes.new('ShaderNode'+typ);n.location=(x,y);return n
att=node('Attribute',-1350,-2400);att.attribute_name='CutCoordinates'
sp=node('SeparateXYZ',-1100,-2400);g.links.new(att.outputs['Vector'],sp.inputs[0])
def calc(op,a,b,x,y):
 n=node('Math',x,y);n.operation=op;g.links.new(a,n.inputs[0])
 if isinstance(b,float):n.inputs[1].default_value=b
 else:g.links.new(b,n.inputs[1])
 return n.outputs[0]
x=calc('ABSOLUTE',sp.outputs[0],0.,-930,-2350);z=sp.outputs[2]
def panel(center,radius,width,h):
 d=calc('SUBTRACT',z,center,-890,h)
 d=calc('ABSOLUTE',d,0.,-715,h)
 mask=calc('LESS_THAN',d,radius,-530,h)
 side=calc('LESS_THAN',x,width,-525,h-158)
 return calc('MULTIPLY',side,mask,-321,h)
mask=calc('MAXIMUM',panel(1.177,.066,.165,-2440),panel(.817,.075,.216,-2790),-90,-2520)
knit=node('BsdfPrincipled',180,-2200)
knit.inputs['Base Color'].default_value=(.092,.077,.072,1)
knit.inputs['Roughness'].default_value=.86
noise=node('TexNoise',-270,-1910);noise.inputs['Scale'].default_value=600
g.links.new(att.outputs['Vector'],noise.inputs[0])
bump=node('Bump',-48,-1910);bump.inputs['Distance'].default_value=.00035;bump.inputs['Strength'].default_value=.22
g.links.new(noise.outputs[0],bump.inputs['Height']);g.links.new(bump.outputs[0],knit.inputs['Normal'])
output=g.nodes['Material Output'].inputs[0];old=output.links[0].from_socket
mix=node('MixShader',550,-580);g.links.new(old,mix.inputs[1]);g.links.new(knit.outputs[0],mix.inputs[2])
g.links.new(mask,mix.inputs[0]);g.links.new(mix.outputs[0],output)
# Preserve the old texture branches and explicitly bind their UVs.
for n in g.nodes:
 if n.type=='NORMAL_MAP':n.uv_map=m.uv_layers.active.name
# Preserve garment borders while keeping the fitted base outside the skin.
for n in ('base_top','base_bottom'):
 garment=bpy.data.objects[n]
 wrap=garment.modifiers.new('Skin clearance','SHRINKWRAP')
 wrap.target=o;wrap.wrap_method='NEAREST_SURFACEPOINT';wrap.wrap_mode='OUTSIDE';wrap.offset=.0035
 garment.modifiers.move(len(garment.modifiers)-1,len(garment.modifiers)-2)
exec(src,globals())
s=bpy.context.scene
print('DEFAULT',s['measurements'])
for c in chart['delta']:
 choose_measure(s,'band','75');choose_measure(s,'cup',c)
 print(c,json.loads(s['measurements'])['chest'])
preset(s,'average')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Fitting.blend'))
