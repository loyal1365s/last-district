import numpy as np
from pathlib import Path

variants=['Masculine','Maturity','MassUp','MassDown','Athletic']
controls=variants+['Belly','Reach','Inseam','Stature','Breadth','Bust','Midriff','Pelvis','UpperLeg']

def load(root):
    return [np.load(Path(root)/(key+'.npz')) for key in ['Base']+variants]

def shapes(files,part):
    p=files[0][part]
    x,y,z=p.T
    a=np.abs(x)
    sign=np.sign(x)
    def ramp(t):
        b=np.clip(t,0,1)
        return b*b*(3-2*b)
    def band(h,r):
        return ramp(1-abs(z-h)/r)
    def xyz(dx=0,dy=0,dz=0):
        return np.stack(np.broadcast_arrays(dx,dy,dz,x)[:3],1)
    torso=ramp((.225-a)/.075)
    limbs=ramp((a-.15)/.18)*ramp((z-.63)/.18)
    deltas=[v[part]-p for v in files[1:]]
    deltas += [
        xyz(dy=-.04*band(.955,.15)*torso*ramp(-y/.10)),
        xyz(.043*sign*limbs,0,-.046*limbs),
        xyz(dz=.069*ramp((z-.08)/.72)-.069*ramp((z-.85)/.49)),
        xyz(dz=.17*ramp((z-.05)/1.33)),
        xyz(.035*sign*ramp((a-.04)/.14)*ramp((z-.74)/.49)*ramp((1.48-z)/.15)),
    ]
    for h,r in [(1.16,.16),(1.055,.14),(.84,.18)]:
        f=band(h,r)*torso*.19
        deltas.append(xyz(x*f,(y+.025)*f))
    f=band(.68,.20)*.18
    deltas.append(xyz((x-.096*sign)*f,(y+.02)*f))
    return np.stack([p]+deltas)

def traces(files):
    # Fixed neutral tape paths, recomputed in 3D for each deformation.
    from scipy.spatial import ConvexHull
    pts=shapes(files,'surface')*100
    x,y,z=pts[0].T
    ids=np.where((abs(z-128)<2)&(abs(x)<23))[0]
    paths=[[z.argmin(),z.argmax()],[ids[x[ids].argmin()],ids[x[ids].argmax()]]]
    for h in [116,105.5,84,68]:
        sel=(abs(z-h)<2)&(abs(x)<(17 if h>100 else 20))
        if h==68:sel &= x>0
        ix=np.where(sel)[0]
        ring=ix[ConvexHull(pts[0,ix,:2]).vertices]
        paths.append([*ring,ring[0]])
    out=[np.diff(pts[:,path],axis=1) for path in paths]
    out[0][:,:,:2]=0
    out[1][:,:,1:]=0
    return out

if __name__=='__main__':
    import sys
    paths=traces(load(sys.argv[1]))
    with open(sys.argv[2],'w') as out:
        print('// Generated centimetre tape vectors. One row per edge.',file=out)
        print('static constexpr double Edge[][15][3] = {',file=out)
        for path in paths:
            for row in path.transpose(1,0,2):
                print('{'+','.join('{%.7f,%.7f,%.7f}'%tuple(v) for v in row)+'},',file=out)
        print('};\nstatic constexpr int Counts[] = {'+','.join(str(a.shape[1]) for a in paths)+'};',file=out)
    print([round(np.linalg.norm(a[0],axis=1).sum(),2) for a in paths])
