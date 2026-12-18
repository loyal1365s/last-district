"""Square catalog renders. Frame each evaluated mesh using its own bounding box."""
import bpy,os,json
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene
dest=Path(os.environ['FIT_OUT'])/'Thumbnails';dest.mkdir(exist_ok=True)
s.render.resolution_x=s.render.resolution_y=192;s.render.resolution_percentage=100
s.cycles.samples=6
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.85,.85,.82,1)
names=list(json.loads(bpy.data.texts['data'].as_string())[0])+['base_top','base_bottom']
for o in bpy.context.scene.objects:
    if o.type=='MESH':o.hide_render=True
for name in names:
    ob=bpy.data.objects[name];ob.hide_render=ob.hide_viewport=False
    if name.startswith('base_'):
        mat=ob.data.materials[0]
        mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.045,.075,.105,1)
    if 'fit_M' in ob.data.attributes:
        for v,a in zip(ob.data.vertices,ob.data.attributes['fit_M'].data):v.co=a.vector
        ob.data.update()
    bpy.context.view_layer.update()
    center=sum((Vector(v) for v in ob.bound_box),Vector())/8
    cam=s.camera;cam.data.ortho_scale=max(ob.dimensions)*1.24
    cam.location=center+Vector((.85,-3,1.1 if name in ('fedora','tilted','shoes','boots') else .25))
    cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=str(dest/(name+'.png'))
    bpy.ops.render.render(write_still=True)
    ob.hide_render=True
