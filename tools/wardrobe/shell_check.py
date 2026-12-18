"""Check actual evaluated shells at viewport subdivision, after thickness and masks."""
import bpy,json,os
from pathlib import Path
from mathutils.bvhtree import BVHTree
exec(bpy.data.texts['preview.py'].as_string(),globals())
def evaluated(obj,graph,skin=False):
    result=obj.evaluated_get(graph)
    mesh=result.data
    polygons=[tuple(f.vertices) for f in mesh.polygons if not skin or mesh.materials[f.material_index].name=='Human']
    assert polygons
    return BVHTree.FromPolygons([result.matrix_world@v.co for v in mesh.vertices],polygons)
checks=[]
for profile,top,bottom,size in [
    ('average','tee','trousers','M'),('slim','tee','trousers','M'),
    ('heavy','tee','trousers','M'),('average','shirt','trousers','M'),
    ('average','jacket','jeans','M'),('average','tee','trousers','S'),
    ('average','tee','trousers','XL')]:
    dress(profile,top,bottom,size,size)
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    skin,upper,lower=[evaluated(bpy.data.objects[n],graph,n=='Forma') for n in ('Forma',top,bottom)]
    row=dict(body=profile,top=top,bottom=bottom,size=size,
             skin_top=len(skin.overlap(upper)),skin_bottom=len(skin.overlap(lower)),
             layers=len(lower.overlap(upper)))
    checks.append(row)
    print(row,flush=True)
    (Path(os.environ['FIT_OUT'])/'shell_check.json').write_text(json.dumps(checks,indent=2))
