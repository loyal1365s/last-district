"""Extra material inspection, independent of the legacy contact diagnostic."""
exec(open(__file__.replace('inspection.py','evidence.py')).read().split("s['hair']=")[0])
from mathutils.bvhtree import BVHTree
s.cycles.samples=6
for k in slots:s[k]=''
s['hair']=''
preset(s,'heavy')
for n in designs:
    pick(s,'under',n)
    print('TEST',n,'heavy M, body vs garment only',intersections(s),flush=True)
s['hair']='bob02';s['top']='shirt';s['bottom']='jeans';s['outer']='jacket'
preset(s,'average')
for i,d in enumerate([(0,-3,0),(3,0,0),(0,3,0)]):
    objs['jacket'].q_opacity=43
    render('sheer'+str(i),(0,0,1.08),1.27,d,380,380)
space=next(a.spaces.active for a in bpy.context.screen.areas if a.type=='VIEW_3D')
for k in ['front','side','rear']:inspect_view(s,space,k);print('TEST',k,tuple(s.camera.location),flush=True)
for k in ['top','feet']:
    v=s['tucked' if k=='top' else 'boots_out'];update_state(s,k,'order')
    assert s['tucked' if k=='top' else 'boots_out']!=v
print('TEST camera and order callbacks PASS',flush=True)
