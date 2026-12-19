import os,bpy,json,numpy as np
from pathlib import Path
exec(bpy.data.texts['preview.py'].as_string(),globals())
s=bpy.context.scene
tag=Path(bpy.data.filepath).parent.name
dest=Path(os.environ['FIT_OUT'])/'Reports'/(tag+'.json')
obj=objs.get('Atelier') or objs['Forma']
m=obj.data
m.calc_loop_triangles()
uv=np.array([v.uv[:] for v in m.uv_layers.active.data])
loops=np.array([t.loops[:] for t in m.loop_triangles])
pid=np.array([t.polygon_index for t in m.loop_triangles])
vi=np.array([l.vertex_index for l in m.loops])
tuv=uv[loops]
u,v,w=tuv.transpose(1,0,2)
area=np.abs(np.linalg.det(np.stack([v-u,w-u],axis=1)))/2
bad=(~np.isfinite(tuv)|(tuv<0)|(tuv>1)).any(axis=(1,2))|(area<1e-12)
assert len(np.unique(pid))==len(m.polygons)
cc=array(m.attributes['CutCoordinates'].data,'vector')[vi[loops]]
x,z=cc[:,:,0],cc[:,:,2]
def panel(h,r,a):
    return (x.max(1)>-a)&(x.min(1)<a)&(z.max(1)>h-r)&(z.min(1)<h+r)
mask=panel(1.177,.066,.165)|panel(.817,.075,.216)
outcome=dict(object=obj.name,vertices=len(m.vertices),faces=len(m.polygons),triangles=len(pid),badUVfaces=np.unique(pid[bad]).tolist(),bounds=[uv.min(0).tolist(),uv.max(0).tolist()],opaquePanelPotentialFaces=len(np.unique(pid[mask])),slots=[mat.name for mat in m.materials],assignment=np.bincount([f.material_index for f in m.polygons]).tolist(),rig=obj.find_armature().name,keys=list(m.shape_keys.key_blocks.keys()),maps={},cases={})
points=np.concatenate([uv,tuv.mean(1),((tuv+np.roll(tuv,1,1))/2).reshape(-1,2)])
order=np.argsort(vi)
seams=(np.diff(vi[order])==0)&(np.linalg.norm(np.diff(uv[order],axis=0),axis=1)>1e-5)
for node in m.materials[0].node_tree.nodes:
    if node.type!='TEX_IMAGE':continue
    im=node.image
    W,H=im.size
    raw=np.empty(len(im.pixels),'f');im.pixels.foreach_get(raw)
    a=raw.reshape(H,W,-1)[np.clip((points[:,1]*H).astype(int),0,H-1),np.clip((points[:,0]*W).astype(int),0,W-1)]
    delta=abs(np.diff(a[order,:3],axis=0)[seams]).mean(1)
    outcome['maps'][im.name]=dict(size=[W,H],packed=bool(im.packed_file),input=node.inputs[0].links[0].from_node.name,samples=len(a),bad=int((~np.isfinite(a)).any(1).sum()),black=int((a[:,:3]==0).all(1).sum()),clear=int((a[:,3]==0).sum()),seamPairs=len(delta),rawSeamP95=float(np.percentile(delta,95)))
    del raw
def save():dest.write_text(json.dumps(outcome,indent=2))
save()
clear_outfit(s);assert pick(s,'under','training')
obj.modifiers['Surface'].levels=obj.modifiers['Surface'].render_levels
def check(label):
    bpy.context.view_layer.update()
    mesh=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    xyz=array(mesh.vertices,'co')
    assert np.isfinite(xyz).all()
    r=json.loads(s['measurements'])
    r['surfaceHeightCm']=float(np.ptp(xyz[:,2])*100)
    r['overlapPairs']=intersections(s)
    outcome['cases'][label]=r
    save()
    return xyz.copy()
for name in profiles:
    preset(s,name);check(name)
preset(s,'average')
choose_measure(s,'band','75')
for cup in ['AA','A','B','C','D','E','F']:
    choose_measure(s,'cup',cup)
    pts=check('75'+cup)
    if cup=='AA':
        ref=pts
        co=array(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.attributes['CutCoordinates'].data,'vector')
    d=np.linalg.norm(pts-ref,axis=1)*100
    outcome['cases']['75'+cup].update(lowerRibsMaxCm=float(d[(co[:,2]>=1.04)&(co[:,2]<1.126)].max()),maxMotionCm=float(d.max()))
    save()
clear_outfit(s);preset(s,'average')
assert pick(s,'top','shirt') and pick(s,'outer','jacket')
check('shirt+jacket')
pick(s,'outer','');assert s['top']=='shirt'
check('shirt')
tool_command(s,'inspect');assert m.materials[0].name=='Diagnostic'
tool_command(s,'inspect');assert m.materials[0].name=='Human'
outcome['inspectionToggle']=True;save()
