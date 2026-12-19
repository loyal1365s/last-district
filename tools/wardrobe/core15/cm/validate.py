import os,bpy,bmesh,csv,json
from pathlib import Path
exec(bpy.data.texts['preview.py'].as_string(),globals())
out=Path(os.environ['FIT_OUT'])
s=bpy.context.scene
ob=objs['Forma'];m=ob.data
from collections import Counter
with open(out/'Material-UV.txt','w') as f:
 def record(*args):print(*args,file=f)
 bm=bmesh.new();bm.from_mesh(m);uv=bm.loops.layers.uv.active
 record('Forma UV',m.uv_layers.active.name,'vertex count',len(bm.verts))
 record('nonmanifold edges',sum(not e.is_manifold for e in bm.edges),'inconsistent winding',sum(not e.is_contiguous for e in bm.edges),'duplicates',len(m.polygons)-len({tuple(sorted(p.vertices)) for p in m.polygons}))
 record('volume',bm.calc_volume(signed=True),'degenerate faces',sum(face.calc_area()<1.e-12 for face in bm.faces))
 totals=Counter()
 for face in bm.faces:
    x,y,z=face.calc_center_median()
    region=next((k for h,k in [(1.408,'head'),(1.335,'neck'),(1.254,'shoulders'),(1.102,'chest'),(.921,'abdomen'),(.727,'pelvis'),(.499,'thigh'),(.387,'knee'),(.098,'shin')] if z>=h),'feet')
    if abs(x)>.217 and z>.72:region='hand' if abs(x)>.408 else 'arm'
    distinct={tuple(l[uv].uv) for l in face.loops}
    totals[(region,face.material_index,len(distinct)>=3)]+=1
 for k,count in sorted(totals.items()):record('Forma',k[0],count,'slot',k[1],m.materials[k[1]].name,'UVMap valid',k[2])
 bm.free()
 for mod in ob.modifiers:record('modifier',mod.name,mod.type,mod.show_render,mod.show_viewport)
 record('Human includes continuous neutral opaque coverage in designated private regions. Diagnostic only on command.')
 for mat in bpy.data.materials:
    if not mat.use_nodes:continue
    for node in mat.node_tree.nodes:
        if node.type=='TEX_IMAGE' and node.image:
            record(mat.name,node.image.name,list(node.image.size),node.image.colorspace_settings.name,'packed',bool(node.image.packed_file),[link.from_node.name for link in node.inputs[0].links])
        if mat.name=='Human' and node.type in ('NORMAL_MAP','UVMAP'):record(node.name,node.uv_map)
    if mat.name=='Human':
        for link in mat.node_tree.links:record(link.from_node.name,link.from_socket.name,'->',link.to_node.name,link.to_socket.name)
def independent(pts):
 pts=sorted(set(map(tuple,pts)))
 def chain(seq):
    hull=[]
    for p in seq:
        while len(hull)>1:
            a,b=hull[-2:]
            if (b[0]-a[0])*(p[1]-a[1])>(b[1]-a[1])*(p[0]-a[0]):break
            hull.pop()
        hull.append(p)
    return hull[:-1]
 h=chain(pts)+chain(pts[::-1])
 return cm(sum(math.dist(u,v) for u,v in zip(h,h[1:]+h[:1])))
def check(*args):print('TEST',*args,flush=True)
def cmd(key):assert bpy.ops.forma.choose(action=key)=={'FINISHED'}
t=cache['reader']
def evaluate():
 bpy.context.view_layer.update()
 data=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
 q=array(data.vertices,'co').astype(float)
 assert len(q)==len(t.p)
 cur=json.loads(s['measurements'])
 d={k:independent(t.ring(q,k)) for k in t.paths}
 d['chest']=max(d[k] for k in t.levels)
 errors=[abs(cur[k]-d[k]) for k in cur if k in d]
 u,v,w,h,l=t.landmarks
 lengths={'height':max(q[:,2])-min(q[:,2]),'span':np.ptp(q[t.shoulder,0]),'reach':math.dist(q[u],q[v])+math.dist(q[v],q[w]),'leg':q[h,2]-q[l,2],'inseam':min(q[t.crotch,2])-min(q[:,2]),'rib':np.ptp(t.ring(q,'underbust')[:,0])}
 return cur,max(abs(cm(val)-cur[k]) for k,val in lengths.items()),max(errors),q
ob.modifiers['Surface'].show_viewport=False
with open(out/'Measurements.csv','w',newline='') as f:
 writer=csv.writer(f)
 writer.writerow(['case',*paths,'maxLengthErrorCm','maxGirthErrorCm'])
 for profile in profiles:
    preset(s,profile);d,a,b,q=evaluate()
    writer.writerow([profile,*[round(d[k],4) for k in paths],a,b]);check(profile,'length error',a,'girth error',b)
preset(s,'average')
with open(out/'Sizes.csv','w',newline='') as f:
 writer=csv.writer(f);writer.writerow(['case','targetBust','actualBust','actualUnderbust','ribWidth','shoulderWidth','bustMinusTarget','lengthErrorCm','girthErrorCm','maxOutsideSupportCm'])
 for band,cups in [(75,[*chart['delta'],'manual']),(70,['A','B']),(80,['B','C']),(85,['D']),(65,['A']),(90,['B']),(95,['B']),(100,['B'])]:
    cmd('band:'+str(band));initial=None
    for cup in cups:
        cmd('cup:'+cup)
        if cup=='manual':s.cm_chest=91.4
        d,a,b,q=evaluate()
        if initial is None:initial=q
        target=s['set_chest']
        outside=cm(np.max(abs(q[~t.local]-initial[~t.local])))
        writer.writerow([str(band)+cup,target,d['chest'],d['underbust'],d['rib'],d['span'],d['chest']-target,a,b,outside])
        check(band,cup,round(d['chest'],2),round(d['underbust'],2),'outside',outside)
        assert outside<.0001
preset(s,'average')
for k in offsets:
 initial=evaluate()[3];setattr(s,'cm_'+k,.45)
 q=evaluate()[3];assert np.max(abs(q-initial))>1.e-5 and np.max(abs(q[~t.local]-initial[~t.local]))<1.e-6
 setattr(s,'cm_'+k,0.)
check('six local controls')
for k in [*drivers,'rib','underbust','chest']:
 name='cm_'+k;prev=getattr(s,name);setattr(s,name,prev+.4)
 check(k,'+0.4 cm',getattr(s,name)-prev)
preset(s,'average');ob.modifiers['Surface'].show_viewport=True
cmd('clear:');assert all(objs[n].hide_render for n in [*bases,*catalog])
cmd('previous:');assert s['top']
cmd('inspect:');assert m.materials[0].name=='Diagnostic'
cmd('inspect:');assert m.materials[0].name=='Human'
for n in styles:s.visual_hair=n;assert s['hair']==n
for n in designs:
 s.visual_under=n;assert not objs[n].hide_render
s.visual_top='shirt';cmd('size:top');cmd('eye:top');assert objs['shirt'].hide_render
cmd('eye:top');cmd('remove:top');cmd('restore:top');assert s['top']=='shirt'
cmd('language:');cmd('language:')
for lang in ('fa','en'):
 assert all('cm_'+k in words[lang] for k in config['labels'])
cmd('band:75');cmd('cup:C')
check('clear, restore, inspection, hair, nine items, shirt size/eye/remove/restore, language, keys PASS')
clear_outfit(s);s['hair']=''
for k in bases:update_state(s,k,'restore')
for prof in ['average','slim','athletic','heavy']:
 preset(s,prof);assert all(not objs[n].hide_render for n in bases)
 check('base',prof,'pairs',intersections(s))
