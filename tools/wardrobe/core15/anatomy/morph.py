def initialize_fields(t):
    m=objs['Forma'].data
    def field(n):return array(m.attributes[n].data,'vector')
    t.detail=field('StudioRest')
    t.grow=field('StudioGrow')
    t.reduce=field('StudioReduce')
    x,y,z=t.p.T
    a=abs(x)
    t.local=(a>.008)&(a<.158)&(y<-.069)&(z>1.141)&(z<1.278)
    # Vertices of the actual tape, including endpoints of edges spanning a cut.
    for ids in t.paths['underbust'][:2]:t.local[ids]=False
    t.sections=[]
    for sign in (-1,1):
        ids=np.where((sign*x>.007)&(sign*x<.158)&(y<-.077)&(abs(z-1.189)<.012))[0]
        u=sign*x[ids]
        def nearest(s):return ids[np.argmin(abs(u-s)+.36*abs(z[ids]-1.189))]
        t.sections.append((nearest(.019),nearest(.132),ids[(u>.044)&(u<.12)]))
def extra(t,p):
    # Each projection references the chord joining its own medial/lateral landmarks.
    depths=[];widths=[];inner=[]
    for l,r,ids in t.sections:
        a,b=p[l,:2],p[r,:2];v=b-a
        widths.append(np.linalg.norm(v))
        inner.append(a)
        d=p[ids,:2]-a
        depths.append(np.max(abs(d[:,0]*v[1]-d[:,1]*v[0]))/max(widths[-1],1.e-6))
    return dict(depth=float(cm(np.mean(depths))),root=float(cm(np.mean(widths))),gap=float(cm(np.linalg.norm(inner[0]-inner[1]))))
def studio_shape(t,start,d):
    p=start+t.detail
    x,y,z=t.p.T;a=abs(x)
    # Band is a separate explicit input. No grading in response to a cup event.
    lower=ramp((z-1.054)/.058)
    flank=lower*ramp((.178-a)/.044)*bell((z-1.112)/.146)
    vec=np.zeros_like(p)
    if d['rib']:
        vec[:,0]=np.clip(x/.119,-1,1)*flank
        p=t.solve(p,vec,'rib',d['rib'],-.021,.028)
    if d['underbust']:
        vec[:]=0
        band=lower*ramp((.18-a)/.042)*bell((z-1.115)/.152)
        if not d['rib']:vec[:,0]=np.clip(x/.137,-1,1)*band*1.04
        vec[:,1]=np.clip((y+.039)/.083,-1,1)*band*(1.11-.88*ramp((-y-.012)/.093))
        p=t.solve(p,vec,'underbust',d['underbust'],-.021,.047)
    i=t.local
    side=np.sign(x[i]);u=a[i]-.082;v=z[i]-1.191
    border=ramp((a[i]-.008)/.029)*ramp((.158-a[i])/.039)*ramp((-y[i]-.069)/.045)
    fold=ramp((z[i]-1.141)/.036)
    support=border*fold*ramp((1.278-z[i])/.057)
    w=support*np.exp(-.62*(u/.056)**2-.48*(v/.058)**2)
    vcm=lambda k:metres(d[k])
    p[i,0]+=side*w*(.5*vcm('spacing')+u/.063*vcm('basewidth'))
    p[i,2]+=w*(vcm('lift')+v/.07*vcm('volume')*.32)
    p[i,1]-=w*(vcm('projection')*bell(u/.064)+vcm('volume')+side*vcm('balance')*.5)
    if not d['chest']:return p
    positive=d['chest']>=t.measure(p,'chest')
    native=(t.grow if positive else t.reduce)[i]
    # MPFB vectors retain the attachment footprint. Dampen downward displacement
    # to avoid dragging the lower chest wall, with a separate lower-pole correction.
    vec[:]=0
    direction=1 if positive else -1
    vec[i,1]=.55*native[:,1]*support-.037*w*direction
    vec[i,0]=.16*native[:,0]*support+side*u*.069*w*direction
    vec[i,2]=.095*native[:,2]*support-direction*.004*w*bell((v+.012)/.044)
    # Use signed search for the reduction field as well.
    vec*=direction
    return t.solve(p,vec,'chest',d['chest'],-.68 if not positive else 0.,1.24 if positive else 0.)
