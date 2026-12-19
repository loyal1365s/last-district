import os,bpy
from mathutils.bvhtree import BVHTree
from collections import Counter
exec(bpy.data.texts['preview.py'].as_string(),globals())
s=bpy.context.scene
s['hair']='';clear_outfit(s);preset(s,'average')
def tree(n):
 d=objs[n].evaluated_get(bpy.context.evaluated_depsgraph_get()).data
 return BVHTree.FromPolygons([v.co for v in d.vertices],[p.vertices[:] for p in d.polygons]),d
def inspect(a,b):
 bpy.context.view_layer.update()
 ta,da=tree(a);tb,db=tree(b)
 pairs=ta.overlap(tb)
 zones=Counter()
 for i,j in pairs:
    x,y,z=da.polygons[i].center
    zone='sleeve' if abs(x)>.223 else 'hem' if z<.97 else 'back' if y>.022 else 'chest' if z>1.125 else 'waist'
    zones[zone]+=1
 print('CONTACT',s['cup_choice'],a,b,len(pairs),dict(zones),flush=True)
choose_measure(s,'band','75')
for cup in ['AA','C','F']:
 choose_measure(s,'cup',cup);pick(s,'top','shirt');pick(s,'outer','jacket')
 for a,b in [('shirt','Forma'),('jacket','Forma'),('jacket','shirt')]:inspect(a,b)
