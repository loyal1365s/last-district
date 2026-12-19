"""Run once on an unmodified A. Writes only B."""
import bpy,numpy as np,os,json,hashlib
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc
out=Path(os.environ['FIT_OUT'])
root=Path(os.environ['FIT_ROOT'])
ob=bpy.data.objects['Forma'];m=ob.data
def pts(seq):return np.array([v.co[:] for v in seq])
p=pts(m.shape_keys.key_blocks[0].data)
source={}
def record(f):
    source[str(f.relative_to(root))]=hashlib.sha256(f.read_bytes()).hexdigest()
    return str(f)
design={'chin/chin-width-decr':.44,'chin/chin-triangle':.26,'mouth/mouth-upperlip-volume-incr':.47,'mouth/mouth-lowerlip-volume-incr':.32,'nose/nose-point-width-decr':.26,'nose/nose-nostrils-width-decr':.19}
for side,w in [('l',.28),('r',.31)]:
    design['cheek/'+side+'-cheek-bones-incr']=w
    design['cheek/'+side+'-cheek-volume-decr']=.18
change=np.zeros_like(p)
for k,w in design.items():
    d=np.loadtxt(record(root/'bl_ext/local/mpfb/data/targets'/(k+'.target.gz')))
    d=d[d[:,0]<len(p)]
    change[d[:,0].astype(int)]+=w*d[:,[1,3,2]]*[.1,-.1,.1]
change*=np.minimum(1,.005/np.maximum(np.linalg.norm(change,axis=1),1e-8))[:,None]
a=m.attributes['StudioRest']
a.data.foreach_set('vector',(change+np.array([v.vector[:] for v in a.data])).astype('f').ravel())
ks=m.shape_keys.key_blocks
for k in ks:k.value=0.
for mod in ob.modifiers:mod.show_viewport=mod.type=='SUBSURF'
ob.modifiers['Surface'].levels=1
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
mesh=bpy.data.meshes.new_from_object(ob.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
b=ob.copy();b.name='Atelier';b.data=mesh;bpy.context.collection.objects.link(b)
b.modifiers['Deform'].show_viewport=True
b.modifiers['Surface'].render_levels=1
ob.hide_render=True;ob.hide_set(True)
m.calc_loop_triangles()
faces=[tuple(f.vertices) for f in m.loop_triangles]
tree=BVHTree.FromPolygons(p.tolist(),faces,all_triangles=True)
idx=[];wt=[]
for v in mesh.vertices:
    hit,_,j,_=tree.find_nearest(v.co)
    ids=faces[j];idx.append(ids)
    wt.append(poly_3d_calc([ks[0].data[i].co for i in ids],hit))
for name,data in [('Indices',idx),('Weights',wt)]:
    mesh.attributes.new('Cage'+name,'FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array(data,'f').ravel())
base=pts(mesh.vertices)
for k in ks:
    key=b.shape_key_add(name=k.name,from_mix=False)
    if k==ks[0]:continue
    key.slider_min=k.slider_min;key.slider_max=k.slider_max
    if k.name!='Tailoring':
        key.data.foreach_set('co',(base+np.einsum('ijk,ij->ik',(pts(k.data)-p)[idx],wt)).astype('f').ravel())
        dr=key.driver_add('value').driver
        var=dr.variables.new();var.name='control';var.type='SINGLE_PROP'
        var.targets[0].id_type='KEY';var.targets[0].id=m.shape_keys;var.targets[0].data_path=k.path_from_id('value')
        dr.expression='control'
for obj in bpy.data.objects:
    for mod in obj.modifiers:
        if mod.type=='SHRINKWRAP' and mod.target==ob:mod.target=b
for item in ['training','shirt','jacket']:
    wrap=bpy.data.objects[item].modifiers.new('Atelier clearance','SHRINKWRAP')
    wrap.target=b;wrap.wrap_method='NEAREST_SURFACEPOINT';wrap.wrap_mode='OUTSIDE'
    wrap.offset={'training':.002,'shirt':.003,'jacket':.006}[item]
im=bpy.data.images.load(record(root/'art/skins/young_caucasian_female2/young_lightskinned_female_diffuse2.png'));im.pack()
uv=np.array([v.uv[:] for v in mesh.uv_layers.active.data])
idx=np.array([v.vertex_index for v in mesh.loops])
raw=np.empty(len(im.pixels),'f');im.pixels.foreach_get(raw)
W,H=im.size
rgb=raw.reshape(H,W,4)[(uv[:,1]*H).astype(int),(uv[:,0]*W).astype(int),:3]
sums=np.zeros_like(base);np.add.at(sums,idx,rgb)
gain=np.clip((sums[idx]/np.bincount(idx)[idx,None]+.03)/(rgb+.03),.78,1.23)
gain[base[idx,2]>1.405]=1.
mesh.color_attributes['SeamGain'].data.foreach_set('color',np.column_stack([gain,np.ones(len(idx))]).astype('f').ravel())
del raw
bpy.data.materials['Human'].node_tree.nodes['Image Texture'].image=im
(out/'Reports'/'sources.json').write_text(json.dumps(source,indent=2))
txt=bpy.data.texts['preview.py']
src=txt.as_string().replace("tree('Forma')","tree('Atelier')").replace("objs['Forma'].data.materials[i]","objs['Atelier'].data.materials[i]").replace("objs['Forma'].modifiers['TorsoCoverage'","objs['Atelier'].modifiers['TorsoCoverage'")
src=src.replace('    weights=tuple(values',"""    for key,extra in {'Stature':.26,'Inseam':.28,'Reach':.12,'Midriff':-.21,'Pelvis':.19,'UpperLeg':.08,'Breadth':-.08}.items():
        v=values.get(key,0)
        values[key]=v+extra*(1-abs(v))
    weights=tuple(values""")
src=src.replace("        cache['correction']={'Forma':dv}", """        surface=objs['Atelier'].data
        if 'bridge' not in cache:
            cache['bridge']=(array(surface.attributes['CageIndices'].data,'vector').astype(int),array(surface.attributes['CageWeights'].data,'vector'))
        ids,wt=cache['bridge']
        kb=surface.shape_keys.key_blocks
        target=array(kb[0].data,'co')+np.einsum('ijk,ij->ik',dv[ids],wt)
        kb['Tailoring'].data.foreach_set('co',target.astype('f').ravel())
        kb['Tailoring'].value=1.;surface.update()
        cache['correction']={'Forma':dv}""")
txt.clear();txt.write(src)
exec(src,globals())
s=bpy.context.scene;s.name='B Atelier'
print('options',list(styles),list(colors),list(style['tones']),list(profiles))
clear_outfit(s);s['hair']='short02';s['hair_color']='black'
preset(s,'average');assert pick(s,'under','training')
bpy.ops.wm.save_as_mainfile(filepath=str(Path(os.environ['FIT_OUT'])/'B/Fitting.blend'))
