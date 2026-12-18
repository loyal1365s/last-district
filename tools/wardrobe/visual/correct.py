"""Bake local corrections for representative anchor outfits. Keep raw surfaces testable."""
import os,bpy,json,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
exec(bpy.data.texts['preview.py'].as_string(),globals())
s=bpy.context.scene
o=bpy.data.objects
lib={}
def tree(ob):
    graph=bpy.context.evaluated_depsgraph_get()
    return BVHTree.FromObject(ob,graph)
def resolve(name,other):
    from mathutils.kdtree import KDTree
    ob=o[name]
    q=array(ob.data.vertices,'co')
    start=q.copy()
    target=tree(o[other])
    for step in range(9):
        bpy.context.view_layer.update()
        mesh=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        hits=tree(ob).overlap(target)
        if not hits:break
        kd=KDTree(len(q))
        for i,v in enumerate(q):kd.insert(v,i)
        kd.balance()
        delta={}
        for i in {v for f,_ in hits for v in mesh.polygons[f].vertices}:
            pt=mesh.vertices[i].co
            norm=target.find_nearest(pt)[1]
            if other=='trousers':norm=Vector((pt.x,pt.y+.015,0)).normalized()
            for _,j,dist in kd.find_n(pt,4):
                delta.setdefault(j,[]).append(np.array(norm)*max(.15,1-dist/.05))
        for j,vec in delta.items():q[j]+=.002*np.mean(vec,axis=0)
        ob.data.vertices.foreach_set('co',q.ravel());ob.data.update()
    bpy.context.view_layer.update()
    return [[int(i),*map(float,d)] for i,d in enumerate(q-start) if np.linalg.norm(d)>1e-6]
for p,size in [('average','M'),('slim','S'),('athletic','M'),('heavy','XL'),('curvy','L'),('muscular','XL'),('natural','M')]:
    s['top_size']=s['bottom_size']=size
    cache['last'].clear()
    preset(s,p)
    before=intersections(s)
    for a,b in [('trousers','Forma'),('tee','Forma'),('tee','trousers')]:
        changes=resolve(a,b)
        if changes:lib.setdefault(a,[]).append([p,size,b,changes])
    print(p,before,intersections(s),flush=True)
Path(os.environ['FIT_OUT'],'anchors.json').write_text(json.dumps(lib))
