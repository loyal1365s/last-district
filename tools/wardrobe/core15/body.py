"""Rebind Forma to the complete evaluated MPFB surface. Never trim its faces."""
import os,sys,json,bpy,bmesh,numpy as np
from pathlib import Path
from mathutils.kdtree import KDTree
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'avatar'))
from shape import shapes,variants,controls
out=Path(os.environ['FIT_OUT'])
s=bpy.context.scene
objects=bpy.data.objects
old=objects['Forma'];old.name='Features'
with bpy.data.libraries.load(str(out/'Surface.blend')) as (src,dst):dst.objects=['Recovered']
body=objects['Recovered'];body.name='Forma';s.collection.objects.link(body)
body.parent=None
m=body.data;m.name='ContinuousBody'
rig=old.find_armature()
body.modifiers.new('Deform','ARMATURE').object=rig
files=[{'body':np.load(out/(n+'.npy'))} for n in ['Base']+variants]
p,*delta=shapes(files,'body')
assert np.max(abs(p-np.array([v.co[:] for v in m.vertices])))<.0001
x,y,z=p.T
def bell(a):return np.clip(1-a*a,0,1)**2
f=.16*bell((z-.32)/.17)
delta.append(np.stack([(x-np.sign(x)*.136)*f,(y-.005)*f,0*f],axis=1))
u=(abs(x)-.185)*.69+(1.29-z)*.724
v=(abs(x)-.185)*.724-(1.29-z)*.69
f=.12*bell((u-.118)/.112)*bell(v/.115)*np.clip((abs(x)-.185)/.06,0,1)
delta.append(np.stack([np.sign(x)*v*f*.724,(y+.065)*f,v*f*.69],axis=1))
body.shape_key_add(name='Basis')
for key,d in zip(controls+['Calf','UpperArm'],delta):
    k=body.shape_key_add(name=key,from_mix=False)
    k.slider_min=-1
    k.data.foreach_set('co',(p+d).astype('f').ravel())
idx=KDTree(len(p))
for i,pt in enumerate(p):idx.insert(pt,i)
idx.balance()
lookup=np.array([idx.find(v.co)[1] for n in ['Features','base_top','base_bottom'] for v in objects[n].data.vertices])
for o in s.objects:
    if o.type=='MESH' and 'bind' in o.data.attributes:
        for a in o.data.attributes['bind'].data:a.value=int(lookup[a.value])
for n in ('lining_base_top','lining_base_bottom','Legs'):objects.remove(objects[n],do_unlink=True)
ids={i for face in old.data.polygons if old.data.materials[face.material_index].name=='Human' for i in face.vertices}
tree=KDTree(len(ids))
for i in ids:tree.insert(old.data.vertices[i].co,i)
tree.balance()
colors=np.array([old.data.color_attributes['Dermis'].data[tree.find(pt)[1]].color[:] for pt in p])
knee=bell((z-.455)/.088)
colors[:,1]-=.06*knee;colors[:,3]+=.08*knee
attr=m.color_attributes.new(name='Dermis',type='FLOAT_COLOR',domain='POINT')
attr.data.foreach_set('color',colors.astype('f').ravel())
bm=bmesh.new();bm.from_mesh(old.data)
bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index in ids],context='VERTS')
bm.to_mesh(old.data);bm.free()
# A flat technical surface on private regions is part of the continuous mesh itself.
# No liner object or replacement geometry is used.
mat=bpy.data.materials['Human']
tech=bpy.data.materials.new('Technical zones');tech.use_nodes=True
bs=tech.node_tree.nodes['Principled BSDF']
bs.inputs['Base Color'].default_value=(.054,.085,.126,1);bs.inputs['Roughness'].default_value=.86
m.materials.clear();m.materials.append(mat);m.materials.append(tech)
for face in m.polygons:
    X,Y,Z=face.center
    face.material_index=int((1.071<Z<1.244 and abs(X)<.185) or (.697<Z<.915 and abs(X)<.216))
    face.use_smooth=True
# Regional micro relief and oil response on brow, cheek, knuckles and feet.
region=(bell((z-1.476)/.073)*.53+bell((z-1.545)/.042)*.28+
    np.clip((abs(x)-.37)/.055,0,1)*.52+bell((z-.064)/.08)*.55+knee*.32)
a=m.attributes.new('FineSkin','FLOAT','POINT');a.data.foreach_set('value',region.astype('f'))
g=mat.node_tree
field=g.nodes.new('ShaderNodeAttribute');field.attribute_name='FineSkin';field.location=(-1050,-1450)
for label,channel,base,weight in [('Pore depth','Strength',.285,.44),('Oil variation','Scale',85,94)]:
    mix=g.nodes.new('ShaderNodeMath');mix.operation='MULTIPLY_ADD';mix.label=label+' by region'
    mix.location=(-770,-1420 if channel=='Strength' else -1610)
    mix.inputs[1].default_value=weight;mix.inputs[2].default_value=base
    g.links.new(field.outputs['Fac'],mix.inputs[0]);g.links.new(mix.outputs[0],g.nodes[label].inputs[channel])
mat.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value=(1,.49,.27)
# Source-level neck interface. Runtime seam stays welded.
neck=[e for e in m.edges if (z[e.vertices[0]]-1.37)*(z[e.vertices[1]]-1.37)<0 and abs(x[e.vertices[0]])<.12]
body['neck_edges']=json.dumps([list(e.vertices) for e in neck])
for key,where in [('HeadInterface',z>=1.37),('NeckSeam',abs(z-1.37)<.026),('TorsoCoverage',(z>1.10)&(z<1.205)&(abs(x)<.126)),('HipCoverage',(z>.764)&(z<.826)&(abs(x)<.141))]:
    group=body.vertex_groups.new(name=key);group.add(np.where(where)[0].tolist(),1,'REPLACE')
    if 'Coverage' in key:
        mask=body.modifiers.new(key,'MASK');mask.vertex_group=key;mask.invert_vertex_group=True
        mask.show_viewport=mask.show_render=False
sub=body.modifiers.new('Surface','SUBSURF');sub.levels=1;sub.render_levels=2
print('BODY',len(m.vertices),len(m.polygons),len(neck),len(m.uv_layers),len(body.vertex_groups),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Complete.blend'))
