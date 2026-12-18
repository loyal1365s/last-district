"""Bake neutral sizes from the 1.1 deformation solver, retaining control geometry."""
import bpy,os,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
exec(bpy.data.texts['fit.py'].as_string())
cat,*_=json.loads(bpy.data.texts['data'].as_string())
body=bpy.data.objects['Forma']
base=np.array([v.co[:] for v in body.data.vertices])
skin=[tuple(f.vertices) for f in body.data.polygons if body.data.materials[f.material_index].name=='Human']
surface=BVHTree.FromPolygons(base.tolist(),skin)
for name,item in cat.items():
 m=bpy.data.objects[name].data
 p=np.array([v.vector[:] for v in m.attributes['pattern'].data])
 x,y,z=p.T
 top=item[0] in ('top','outer')
 anchor=np.clip((z-(1.24 if top else .84))/.08,0,1)
 radial=p.copy();radial[:,2]=0
 if not top:radial[:,0]-=np.sign(x)*.106*np.clip((.81-z)/.15,0,1)
 radial[:,1]+=.015
 radial/=np.maximum(.015,np.linalg.norm(radial,axis=1))[:,None]
 edges=np.array([e.vertices[:] for e in m.edges])
 for size in (sizes if item[2] else ['M']):
    q=p.copy()
    if item[0]=='head':
        q[:,:2]*=1.13;q[:,2]+=.018
    elif item[0]=='feet':
        q[:,0]+=.09*(x-.136*np.sign(x));q[:,1]*=1.045
    else:
        grade=sizes[size]/628*np.clip((.25-abs(x))/.09,0,1)
        if not top:grade*=np.clip((z-.08)/.72,.35,1)
        extra=.022 if item[0]=='outer' else .004
        q+=radial*(grade+extra+(.021*np.clip((1.02-z)/.12,0,1) if top else 0))[:,None]
        q=relax(q,edges,anchor,item[3],surface,.006 if top else .004)
    attr=m.attributes.new('fit_'+size,'FLOAT_VECTOR','POINT')
    attr.data.foreach_set('vector',q.astype('f').ravel())
 print(name,len(p),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(Path(os.environ['FIT_OUT'])/'Baked.blend'))
