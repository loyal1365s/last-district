config=json.loads(bpy.data.texts['sizing.json'].as_string())
chart=config['standards'][config['default']]
for i,lang in enumerate(('en','fa')):
    words[lang].update({'cm_'+k:v[i] for k,v in config['labels'].items()})
paths='height span rib chest underbust waist abdomen hip neck arm forearm reach thigh knee calf leg inseam'.split()
offsets={'volume':1.2,'projection':1.4,'basewidth':1.3,'spacing':1.7,'lift':1.3,'balance':1.2}
drivers=dict(height='stature',span='breadth',waist='midriff',abdomen='belly',hip='pelvis',arm='upperarm',thigh='upperleg',calf='calf',reach='reach',inseam='inseam')
def prep_cm(chunks,kd):
    ob=objs['Forma'];m=ob.data
    ref=array(m.shape_keys.key_blocks[0].data,'co')
    cache['rest']=ref;cache['coeff']=chunks[0]
    cache['reader']=Tape(ref,np.array([e.vertices[:] for e in m.edges]))
    cache['maps']={}
    for n in [*bases,*catalog]:
        if n not in bases and catalog[n][0] not in ('under','top','outer'):continue
        targets=array(objs[n].data.shape_keys.key_blocks[0].data,'co') if n in bases else cache[n][0]['M']
        near=[kd.find_n(Vector(pt),6) for pt in targets]
        ids=np.array([[a[1] for a in v] for v in near])
        w=np.array([[1/(.00003+a[2]**2) for a in v] for v in near],dtype='f')
        cache['maps'][n]=(ids,w/w.sum(axis=1,keepdims=True))
def cm_update(s,w):
    d={k:s.get('set_'+k,0.) for k in ['rib','underbust','chest',*offsets]}
    signature=(tuple(w),tuple(d.values()))
    if signature!=cache.get('cmkey'):
        tp=cache['reader']
        p=tp.p+np.einsum('i,ijk->jk',w,cache['coeff'])
        q=tp.reshape(p,d)
        dv=q-p
        cache['correction']={'Forma':dv}
        for n,(ids,weights_) in cache['maps'].items():
            cache['correction'][n]=np.einsum('ijk,ij->ik',dv[ids],weights_)
        for n in ['Forma',*bases]:
            m=objs[n].data;ks=m.shape_keys.key_blocks
            target=array(ks[0].data,'co')+cache['correction'][n]
            ks['Tailoring'].data.foreach_set('co',target.astype('f').ravel())
            ks['Tailoring'].value=1.;m.update()
        cache['cmkey']=signature
        measured={k:tp.measure(q,k) for k in paths}
        cache['current']=q
        s['measurements']=json.dumps(measured)
        cache['last'].clear()
    return json.loads(s['measurements'])
def setcm(s,k,val):
    global busy
    if not math.isfinite(val):return
    if k in ('span','rib'):
        old=json.loads(s['measurements'])
        for keep in ('underbust','chest'):
            if not s.get('set_'+keep):s['set_'+keep]=old[keep]
    if k in drivers:
        c='forma_'+drivers[k]
        param=cache['coeff'][list(objs['Forma'].data.shape_keys.key_blocks.keys()).index(morph(drivers[k]))-1]
        # Fixed landmarks, invert only the requested driver.
        start=cache['current']-param*getattr(s,c)
        lo,hi=-.65,.65
        for _ in range(13):
            mid=(lo+hi)/2
            if cache['reader'].measure(start+mid*param,k)<val:lo=mid
            else:hi=mid
        setattr(s,c,(lo+hi)/2)
        return
    if k in offsets:
        s['set_chest']=0.;s['cup_choice']='manual'
    if k=='chest':s['cup_choice']='manual'
    if k=='underbust':s['band_choice']='manual'
    s['set_'+k]=float(val);refresh(s)
def cm_props():
    def numeric(k):
        def read(s):
            if k in offsets:return float(s.get('set_'+k,0))
            return float(json.loads(s.get('measurements','{}')).get(k,0))
        return bpy.props.FloatProperty(precision=1,min=-offsets.get(k,0.),max=offsets.get(k,250.),get=read,set=lambda s,v:setcm(s,k,v))
    for k in [*drivers,'rib','underbust','chest',*offsets]:
        setattr(bpy.types.Scene,'cm_'+k,numeric(k))
    for k in ('reach','inseam'):
        setattr(bpy.types.Scene,'forma_'+k,bpy.props.FloatProperty(min=-.65,max=.65,update=edited))
def choose_measure(s,act,k):
    if act=='step':
        name='forma_'+('mass' if k in ('fuller','leaner') else 'athletic')
        setattr(s,name,getattr(s,name)+(.1 if k in ('fuller','muscleUp') else -.1));return
    s[act+'_choice']=k
    if act=='band':
        if k=='manual':
            s['cup_choice']='manual'
            return
        s['set_underbust']=float(k)
    cup=s.get('cup_choice','manual')
    if cup!='manual':
        if s.get('band_choice','manual')=='manual':
            u=json.loads(s['measurements'])['underbust']
            s['band_choice']=str(min(chart['bands'],key=lambda x:abs(u-x)))
            s['set_underbust']=float(s['band_choice'])
        band=float(s['band_choice'])
        s['set_chest']=band+chart['delta'][cup]
    refresh(s)
def cm_panel(layout,s,t,show,line):
    name=lambda key:show(t['cm_'+key])
    rtl=t['direction']=='rtl'
    def num(x):return format(x,'.1f').translate(str.maketrans('0123456789.',t['digits']+t['decimal']))
    box=layout.box();line(box,t['cm_shape'])
    for k in ['height','span','rib','waist','abdomen','hip','arm','reach','thigh','calf','inseam']:
        box.prop(s,'cm_'+k,text=name(k),translate=False)
    for pair in [('leaner','fuller'),('muscleDown','muscleUp')]:
        row=box.row(align=True)
        for k in pair:row.operator('forma.choose',text=name(k),translate=False).action='step:'+k
    box=layout.box();line(box,t['cm_bra']+' · '+config['default'])
    for cat,seq in [('band',chart['bands']),('cup',chart['delta'])]:
        line(box,t['cm_'+cat])
        for i,k in enumerate([str(x) for x in seq]+['manual']):
            if i%4==0:row=box.row(align=True)
            label=name('manual') if k=='manual' else 'DD/E' if k=='E' else k.translate(str.maketrans('0123456789',t['digits']))
            row.operator('forma.choose',text=label,depress=s.get(cat+'_choice','manual')==k,translate=False).action=cat+':'+k
    m=json.loads(s['measurements'])
    for k in ['chest','underbust']:box.prop(s,'cm_'+k,text=name(k)+' · '+show(t['cm']),translate=False)
    band=min(chart['bands'],key=lambda b:abs(b-m['underbust']))
    cup=min(chart['delta'],key=lambda c:abs(chart['delta'][c]+band-m['chest']))
    line(box,t['cm_estimate']+'  '+str(band).translate(str.maketrans('0123456789',t['digits']))+cup)
    for k in ['underbust','chest','rib']:
        target=s.get('set_'+k,0)
        if target and abs(m[k]-target)>.05:line(box,t['cm_residual']+' · '+t['cm_'+k]+' '+num(m[k]-target)+' '+t['cm'])
    if abs(m['underbust']-band)>chart['bandTolerance'] or abs(m['chest']-band-chart['delta'][cup])>1:line(box,t['cm_off'])
    line(box,t['cm_manualtip'])
    for k in offsets:box.prop(s,'cm_'+k,text=name(k),translate=False)
    box=layout.box();line(box,t['cm_summary'])
    for k in paths:line(box,t['cm_'+k]+'   '+num(m[k])+' '+t['cm'])
