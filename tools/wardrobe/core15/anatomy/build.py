from pathlib import Path
import numpy as np,bpy,json,os,hashlib
folder=Path(__file__).parent
out=Path(os.environ['FIT_OUT'])
root=Path(os.environ['FIT_ROOT'])/'bl_ext/local/mpfb/data/targets'
o=bpy.data.objects['Forma'];m=o.data
p=np.array([v.co[:] for v in m.vertices]);x,y,z=p.T
manifest={}
def read(k):
    f=root/(k+'.target.gz')
    manifest[k]=hashlib.sha256(f.read_bytes()).hexdigest()
    d=np.loadtxt(f);d=d[d[:,0]<len(p)]
    vec=np.zeros_like(p)
    vec[d[:,0].astype(int)]=d[:,[1,3,2]]*[.1,-.1,.1]
    return vec
def store(n,v):
    a=m.attributes.new(n,'FLOAT_VECTOR','POINT')
    a.data.foreach_set('vector',v.astype('f').ravel())
for k,s in [('max','Grow'),('min','Reduce')]:
    v=read('breast/female-young-averagemuscle-averageweight-'+k+'cup-averagefirmness')
    store('Studio'+s,v)
rest=read('chin/chin-bones-incr')*.17+read('asym/asym-mouth-1-l')*.135+read('stomach/stomach-tone-incr')*.13
for side,amount in [('l',.28),('r',.24)]:
    for key,f in [('cheek/{}-cheek-bones-incr',1),('cheek/{}-cheek-volume-decr',.37),('hands/{}-hand-fingers-diameter-decr',.57),('hands/{}-hand-fingers-distance-incr',.26),('legs/{}-lowerleg-muscle-incr',.43),('legs/{}-upperleg-muscle-incr',.32),('arms/{}-upperarm-shoulder-muscle-incr',.45),('arms/{}-lowerarm-muscle-incr',.53)]:
        rest+=amount*f*read(key.format(side))
rest*=np.minimum(1,.0038/np.maximum(np.linalg.norm(rest,axis=1),1.e-8))[:,None]
# Small paired ridges at the clavicles and around the patella in neutral space.
a=abs(x)
rest[:,1]-=.0027*np.exp(-((z-1.294-.015*np.sin(a*15))/.009)**2-((a-.08)/.068)**4)*(y<-.059)
rest[:,1]-=.0024*np.exp(-((z-.447)/.024)**2-((a-.133)/.024)**2)*(y<-.06)
rest[(z>1.03)&(z<1.276)]=0
store('StudioRest',rest)
(out/'Targets.json').write_text(json.dumps(manifest,indent=2))
txt=bpy.data.texts['preview.py'];src=txt.as_string()
bpy.data.texts.new('Baseline.py').write(src)
def rep(a,b):
 global src
 assert a in src,a
 src=src.replace(a,b)
rep('def prep_cm(',(folder/'morph.py').read_text()+'\ndef prep_cm(')
rep("    cache['maps']={}","    initialize_fields(cache['reader'])\n    cache['maps']={}")
rep('q=tp.reshape(p,d)','q=studio_shape(tp,p,d)')
rep("measured={k:tp.measure(q,k) for k in paths}","measured={k:tp.measure(q,k) for k in paths};measured.update(extra(tp,q))")
rep("    for k in paths:line(box", "    for k in [*paths,'depth','root','gap']:line(box")
rep("            s['set_underbust']=float(s['band_choice'])","            # Choosing a cup alone must never resize an ungraded band.")
rep("    if k=='underbust':s['band_choice']='manual'","    if k=='underbust':s['band_choice']=s['cup_choice']='manual'")
st=bpy.data.texts['sizing.json'];data=json.loads(st.as_string())
data['labels'].update(depth=['Projection (chord)','برجستگی از خط پایه'],root=['Base chord','عرض پایه'],gap=['Medial gap','فاصله داخلی'])
st.clear();st.write(json.dumps(data));(out/'sizing.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
# Preserve a matched material reference in this same project.
mat=m.materials[0];prev=mat.copy();prev.name='Reference skin';prev.use_fake_user=True
exec((folder/'skin.py').read_text())
txt.clear();txt.write(src)
for n in ('shirt','jacket','blazer','tee'):
 garment=bpy.data.objects[n]
 wrap=garment.modifiers.new('Studio clearance','SHRINKWRAP')
 wrap.wrap_method='NEAREST_SURFACEPOINT';wrap.wrap_mode='OUTSIDE';wrap.target=o
 wrap.offset=.006 if n in ('jacket','blazer') else .003
 garment.modifiers.move(len(garment.modifiers)-1,len(garment.modifiers)-2)
exec(src,globals())
s=bpy.context.scene
preset(s,'average')
for c in chart['delta']:
 choose_measure(s,'band','75');choose_measure(s,'cup',c)
 r=json.loads(s['measurements']);print('RESULT',c,*[round(r[k],2) for k in ['chest','underbust','rib','depth','root','gap']],flush=True)
preset(s,'average')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Fitting.blend'))
