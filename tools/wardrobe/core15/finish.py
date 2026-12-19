import bpy,bmesh,json,os
from pathlib import Path
here=Path(__file__).parent
objs=bpy.data.objects
a=objs['Features'];b=a.copy();b.data=a.data.copy();b.name='bob02';bpy.context.collection.objects.link(b)
for o in (a,b):
 o.modifiers.remove(o.modifiers['Bob visibility'])
 bm=bmesh.new();bm.from_mesh(o.data)
 bmesh.ops.delete(bm,geom=[v for v in bm.verts if not any((f.material_index==3)==(o==b) for f in v.link_faces)],context='VERTS')
 bm.to_mesh(o.data);bm.free()
 assert len(o.data.vertices)
for key in ['short02','long01','braid01','ponytail01']:
 sub=objs[key].modifiers.new('Strand smoothing','SUBSURF');sub.levels=0;sub.render_levels=1
a=objs['Forma']
m=a.data.copy();m.name='HeadSource';m.use_fake_user=True
bm=bmesh.new();bm.from_mesh(m);idx=bm.verts.layers.int.new('source_vertex')
for v in bm.verts:v[idx]=v.index
bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<1.37],context='VERTS')
bm.to_mesh(m);bm.free()
key=a.shape_key_add(name='Cheek',from_mix=False)
import math
for v in key.data:
 x,y,z=v.co
 v.co.x+=math.copysign(.004,x)*math.exp(-((z-1.465)/.032)**2-((abs(x)-.05)/.024)**2-((y+.075)/.052)**2)
p=bpy.data.texts['preview.py'];src=p.as_string()
exec((here/'extend.py').read_text())
p.clear();p.write(src)
compile(src,'preview.py','exec')
bpy.context.scene['version']='1.5'
exec(src,globals())
for n in [*catalog,*bases,*styles]:
 o=objs[n];o['pivot']=list(sum((v.co for v in o.data.vertices),Vector())/len(o.data.vertices))
 if n not in styles:
  fabric(o,designs.get(n,['cotton'])[0])
bpy.ops.wm.save_as_mainfile(filepath=str(Path(os.environ['FIT_OUT'])/'Fitting.blend'))
