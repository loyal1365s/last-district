"""Recover shins and thighs discarded by the original sportswear delete mask."""
import bpy,bmesh,os
from pathlib import Path
src=bpy.data.objects['Human']
for mod in list(src.modifiers):
    if mod.name.startswith('Delete.'):src.modifiers.remove(mod)
bpy.context.view_layer.update()
mesh=bpy.data.meshes.new_from_object(src.evaluated_get(bpy.context.evaluated_depsgraph_get()))
bm=bmesh.new();bm.from_mesh(mesh)
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not .071<v.co.z<.768],context='VERTS')
bm.to_mesh(mesh);bm.free()
assert len(mesh.vertices)>700 and mesh.uv_layers.active
obj=bpy.data.objects.new('Legs',mesh)
bpy.context.collection.objects.link(obj)
bpy.ops.wm.save_as_mainfile(filepath=str(Path(os.environ['FIT_OUT'])/'Legs.blend'))
