import json, math
from pathlib import Path
import numpy as np

sizes={'S':-5,'M':0,'L':5,'XL':10}
def assess(item,size,body):
    delta=sizes[size]
    result={}
    for zone,base in item[2].items():
        cm=body[zone]
        if not math.isfinite(cm) or not 30<=cm<=160:raise ValueError(zone)
        spec=base+delta*(.55 if zone=='thigh' else 1)
        ease=spec-cm
        lo,hi=(1,6) if zone in ('waist','thigh') and item[0]=='bottom' else (3,10)
        state='outside' if ease < -3 or ease>hi+12 else 'tight' if ease<lo else 'loose' if ease>hi else 'regular'
        result[zone]=(spec,ease,state)
    return result

def tape_data(path):
    raw=Path(path).read_text()
    vectors=np.array(json.loads(raw.split(' = ',1)[1].split(';')[0].replace('{','[').replace('}',']').replace(',\n]',']')))
    return [vectors.tolist(),json.loads(raw.split('Counts[] = ')[1].split(';')[0].replace('{','[').replace('}',']'))]

def measure(data,w):
    d=np.einsum('ijk,j->ik',np.array(data[0]),[1,*w[:14]])
    return dict(zip(('height','span','chest','waist','hip','thigh'),np.add.reduceat(np.linalg.norm(d,axis=1),np.cumsum([0]+data[1][:-1]))))

def relax(rest,edges,anchor,k,surface,gap):
    # Quasi-static constrained drape. Unitless stiffness and fixed pseudo-time.
    i,j=edges.T
    lengths=np.linalg.norm(rest[i]-rest[j],axis=1)
    count=np.maximum(1,np.bincount(edges.ravel(),minlength=len(rest)))[:,None]
    p=rest.copy()
    for step in range(14):
        if step<10:p[:,2]-=.00065*(1-anchor)
        v=p[j]-p[i]
        correction=v*(1-lengths/np.maximum(1e-8,np.linalg.norm(v,axis=1)))[:,None]
        acc=np.zeros_like(p)
        np.add.at(acc,i,correction);np.add.at(acc,j,-correction)
        p+=k*acc/count
        p+=(rest-p)*(.04+.65*anchor[:,None])
        if step in (4,9,12,13):
            for pt in p:
                hit,n,_,dist=surface.find_nearest(pt,.035)
                if hit is not None and dist is not None:
                    signed=(pt-np.asarray(hit))@np.asarray(n)
                    if signed<gap:pt+=np.asarray(n)*(gap-signed)
    return p
