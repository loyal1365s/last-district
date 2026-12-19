"""Rest-edge coordinates in metres, all public measurements in centimetres."""
import numpy as np
from mathutils.geometry import convex_hull_2d
from mathutils import Vector
CM=100.
def cm(x):return x*CM
def metres(x):return x/CM
def ramp(x):
    a=np.clip(x,0,1)
    return a*a*(3-2*a)
def bell(x):return np.maximum(0,1-x*x)**2
class Tape:
    def __init__(self,p,e):
        self.p=p
        x,y,z=p.T
        a=np.abs(x)
        self.paths={}
        def cut(k,h,sel,plane=z,arm=False):
            i,j=e.T
            ok=((plane[i]<h)!=(plane[j]<h))&sel[i]&sel[j]
            i=i[ok];j=j[ok]
            assert len(i)>4,k
            self.paths[k]=(i,j,((h-plane[i])/(plane[j]-plane[i]))[:,None],arm)
        for k,h in [('waist',1.035),('abdomen',.96),('hip',.841),('neck',1.375),('underbust',1.106)]:
            cut(k,h,a<(.105 if k=='neck' else .216))
        self.levels=['b'+str(i) for i in range(3)]
        for idx,k in enumerate(self.levels):cut(k,1.18+.01*idx,a<.168)
        for k,h in [('thigh',.657),('knee',.44),('calf',.306)]:cut(k,h,x>.001)
        u=(x-.184)*.69+(1.296-z)*.724
        cut('arm',.142,x>.18,u,True)
        cut('forearm',.282,x>.26,u,True)
        self.shoulder=np.flatnonzero((a<.213)&(abs(z-1.293)<.014))
        def nearest(pt):return np.argmin(((p-pt)**2).sum(1))
        self.landmarks=[nearest(pt) for pt in [(.20,-.041,1.29),(.34,-.047,1.116),(.438,-.07,1.01),(.168,-.016,.826),(.156,-.02,.079)]]
        self.crotch=np.where((a<.018)&(z>.667)&(z<.814))[0]
        self.local=(a<.164)&(y<-.065)&(z>1.125)&(z<1.267)
    def ring(self,p,k):
        i,j,t,arm=self.paths[k]
        v=p[i]+(p[j]-p[i])*t
        if arm:return np.column_stack((.724*v[:,0]+.69*v[:,2],v[:,1]))
        return v[:,:2]
    def perimeter(self,p,k):
        pts=self.ring(p,k)
        ids=convex_hull_2d([Vector(v) for v in pts])
        q=pts[ids+[ids[0]]]
        return float(cm(np.linalg.norm(np.diff(q,axis=0),axis=1).sum()))
    def measure(self,p,k):
        if k=='height':return float(cm(np.ptp(p[:,2])))
        if k=='span':return float(cm(np.ptp(p[self.shoulder,0])))
        if k=='rib':return float(cm(np.ptp(self.ring(p,'underbust')[:,0])))
        if k=='chest':return max(self.perimeter(p,i) for i in self.levels)
        if k=='reach':return float(cm(np.linalg.norm(np.diff(p[self.landmarks[:3]],axis=0),axis=1).sum()))
        if k=='leg':return float(cm(p[self.landmarks[3],2]-p[self.landmarks[4],2]))
        if k=='inseam':return float(cm(p[self.crotch,2].min()-p[:,2].min()))
        return self.perimeter(p,k)
    def solve(self,p,delta,k,target,lo,hi):
        # Bounded monotone inverse. Residuals are displayed rather than extrapolated.
        for _ in range(12):
            m=(lo+hi)/2
            if self.measure(p+delta*m,k)<target:lo=m
            else:hi=m
        return p+delta*((lo+hi)/2)
    def reshape(self,start,d):
        p=start.copy()
        x,y,z=self.p.T;a=abs(x)
        flank=ramp((.197-a)/.055)*bell((z-1.112)/.162)
        vec=np.zeros_like(p)
        if d['rib']:
            vec[:,0]=np.clip(x/.119,-1,1)*flank
            p=self.solve(p,vec,'rib',d['rib'],-.021,.028)
        if d['underbust']:
            vec[:]=0
            # Split band grading between depth and lateral tissue unless width was pinned.
            band=ramp((.197-a)/.052)*bell((z-1.112)/.208)
            if not d['rib']:vec[:,0]=np.clip(x/.137,-1,1)*band*.82
            vec[:,1]=np.clip((y+.039)/.083,-1,1)*band*(1-.56*ramp((z-1.108)/.116))
            p=self.solve(p,vec,'underbust',d['underbust'],-.025,.054)
        # Bilateral local support. All falloffs use rest space so stature cannot move the mask.
        i=self.local
        side=np.sign(x[i]);u=a[i]-.083;v=z[i]-1.191
        w=bell(u/.083)*bell(v/.075)*ramp((-y[i]-.065)/.061)*ramp((z[i]-1.125)/.022)
        vcm=lambda k:metres(d[k])
        p[i,0]+=side*w*(.5*vcm('spacing')+u/.063*vcm('basewidth'))
        p[i,2]+=w*(vcm('lift')+v/.07*vcm('volume')*.32)
        p[i,1]-=w*(vcm('projection')*bell(u/.064)+vcm('volume')+side*vcm('balance')*.5)
        if d['chest']:
            vec[:]=0
            vec[i,1]=-np.sqrt(w)*ramp((z[i]-1.125)/.022)*ramp((1.267-z[i])/.022)
            p=self.solve(p,vec,'chest',d['chest'],-.024,.068)
        return p
