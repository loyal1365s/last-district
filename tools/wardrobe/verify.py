"""Run in Blender with the saved preview open."""
import bpy
exec(bpy.data.texts['preview.py'].as_string(),globals())
s=bpy.context.scene
assert selected(s)==['average','tee','trousers','M','M']
assert all(im.packed_file for im in bpy.data.images if im.source=='FILE' and im.users)
assert all(bpy.data.objects[g].data.uv_layers.active for g in catalog)
assert bpy.ops.forma.choose(action='language')=={'FINISHED'}
assert local(s)['direction']=='rtl'
assert bpy.ops.forma.choose(action='language')=={'FINISHED'}
def points():return coords(bpy.data.objects['tee'].data.vertices)
initial=points()
for body_id,size in [('slim','M'),('heavy','M'),('broad','M'),('wide','M'),('average','XL'),('average','S')]:
    report=dress(body_id,'tee','trousers',size,size)
    assert np.isfinite(points()).all() and np.max(abs(points()-initial))>.002
    print('TEST',body_id,size,[(k,v[1:]) for k,v in report.items()],flush=True)
    assert all(v[1]==0 for v in report.values())
a=BVHTree.FromPolygons([(0,0,0),(1,0,0),(0,1,0)],[(0,1,2)])
b=BVHTree.FromPolygons([(.1,.1,-1),(.2,.2,1),(.5,.2,1)],[(0,1,2)])
assert a.overlap(b)
print('TEST Complete')
