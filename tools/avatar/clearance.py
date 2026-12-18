import bpy,os
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
mesh_faces=lambda m:[tuple(f.vertices) for f in m.polygons if m.material_index==0]
obj=bpy.data.objects['Forma']
mesh=obj.data
out=Path(os.environ['FIT_OUT'])/'Forma'
out.mkdir(exist_ok=True,parents=True)
ids=list({v for p in mesh.polygons if mesh.materials[p.material_index].name=='female_sportsuit01' for v in p.vertices})
skin=[tuple(f.vertices) for f in mesh.polygons if mesh.materials[f.material_index].name=='Human']
normals=np.array([tuple(mesh.vertices[i].normal) for i in ids])
size=len(mesh.vertices)
def values(k):
    a=np.empty(size*3,dtype='f')
    k.data.foreach_get('co',a)
    return a.reshape(-1,3)
def set_values(k,a):k.data.foreach_set('co',a.astype('f').ravel())
for k in mesh.shape_keys.key_blocks:
    a=values(k)
    a[ids]+=.002*normals
    # Resolve inward-facing cuff and neck rims against the posed surface.
    surface=BVHTree.FromPolygons(a.tolist(),skin)
    for i in ids:
        near,n,face,d=surface.find_nearest(a[i],.014)
        if near is None:continue
        signed=(a[i]-np.array(near))@np.array(n)
        if signed<.0025:a[i]+=np.array(n)*(.0025-signed)
    set_values(k,a)
mesh.update()
base=values(mesh.shape_keys.key_blocks[0])
x,y,z=base.T
def bell(t):return np.clip(1-t*t,0,1)**2
side=np.sign(x)
for key in ['Calf','UpperArm']:
    delta=np.zeros_like(base)
    if key=='Calf':
        f=.16*bell((z-.32)/.17)
        delta[:,0]=(x-side*.136)*f
        delta[:,1]=(y-.005)*f
    else:
        u=(abs(x)-.185)*.69+(1.29-z)*.724
        v=(abs(x)-.185)*.724-(1.29-z)*.69
        f=.12*bell((u-.118)/.112)*bell(v/.115)*np.clip((abs(x)-.185)/.06,0,1)
        delta[:,0]=side*v*f*.724
        delta[:,2]=v*f*.69
        delta[:,1]=(y+.065)*f
    k=obj.shape_key_add(name=key,from_mix=False)
    k.slider_min=-1
    set_values(k,base+delta)
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
obj.select_set(True)
obj.find_armature().select_set(True)
bpy.ops.export_scene.fbx(filepath=str(out/'Forma.fbx'),use_selection=True,use_mesh_modifiers=False,add_leaf_bones=False,bake_anim=False,path_mode='RELATIVE',axis_forward='-Y',axis_up='Z')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Forma.blend'))
