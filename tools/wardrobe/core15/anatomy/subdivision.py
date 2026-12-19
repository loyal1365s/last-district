"""Measure motion on the smoothed surface, not just the control cage."""
import bpy,os,json,csv
from pathlib import Path
out=Path(os.environ['FIT_OUT'])
before=os.environ.get('OLD')=='1'
exec(bpy.data.texts['Baseline.py' if before else 'preview.py'].as_string(),globals())
ob=objs['Forma'];s=bpy.context.scene
ob.modifiers['Surface'].levels=ob.modifiers['Surface'].render_levels
def read():
 bpy.context.view_layer.update()
 p=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
 return array(p.vertices,'co'),array(p.attributes['CutCoordinates'].data,'vector')
with open(out/('Before.csv' if before else 'Smoothed.csv'),'w',newline='') as f:
 writer=csv.writer(f)
 writer.writerow(['band','cup','underbust','rib','waist','lowerRibsMaxCm','underTapeStripMaxCm','abdomenMaxCm','lateralWallMaxCm','shoulderMaxCm','anteriorMaxCm'])
 for band in ['ungraded','75']:
    preset(s,'average')
    if band=='75':choose_measure(s,'band',band)
    ref,coords=read();x,y,z=coords.T
    for cup in ['AA','A','B','C','D','E','F']:
        choose_measure(s,'cup',cup);q,_=read()
        d=cm(np.linalg.norm(q-ref,axis=1));r=json.loads(s['measurements'])
        writer.writerow([band,cup,r['underbust'],r['rib'],r['waist'],*[float(max(d[a])) for a in ((z>=1.04)&(z<1.126),abs(z-1.106)<.006,z<1.04,(abs(x)>.16)&(z<1.272),z>1.283,(z>1.14)&(z<1.26)&(y<-.08))]])
        f.flush()
print('evaluated subdivision',ob.modifiers['Surface'].levels,len(q))
