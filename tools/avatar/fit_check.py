import bpy,numpy as np, os,csv
from pathlib import Path
from mathutils.bvhtree import BVHTree
obj=bpy.data.objects['Forma']
mesh=obj.data
mesh.calc_loop_triangles()
def faces(name):
    return [tuple(t.vertices) for t in mesh.loop_triangles if mesh.materials[t.material_index].name==name]
skin=faces('Human')
cloth=faces('female_sportsuit01')
edges=np.unique(np.sort(np.array([(a,b) for a,b,c in cloth for a,b in [(a,b),(b,c),(c,a)]]),axis=1),axis=0)
def pts(k):
    x=np.empty(3*len(mesh.vertices),dtype=np.float32)
    mesh.shape_keys.key_blocks[k].data.foreach_get('co',x)
    return x.reshape(-1,3)
def lengths(p):
    return np.linalg.norm(p[edges[:,0]]-p[edges[:,1]],axis=1)
base=pts('Basis')
neutral=lengths(base)
with open(Path(os.environ['FIT_OUT'])/'fit.csv','w') as f:
    w=csv.writer(f)
    w.writerow(['profile','skin_garment_triangle_pairs','edge_ratio_p01','edge_ratio_p99','max_edge_ratio'])
    for name,key,val in [('average','Basis',0),('slim','MassDown',.85),('heavy','MassUp',1),('shoulders','Breadth',.65),('hips','Pelvis',.65)]:
        p=base+(pts(key)-base)*val
        def tree(tris):return BVHTree.FromPolygons(p.tolist(),tris,all_triangles=True)
        hits=tree(skin).overlap(tree(cloth))
        ratios=lengths(p)[neutral>1e-6]/neutral[neutral>1e-6]
        w.writerow([name,len(hits),*np.percentile(ratios,[1,99,100])])
