from pathlib import Path
src=(Path(__file__).parent.parent/'cm/validate.py').read_text()
exec(src,globals())
# Report UV samples over actual face interiors, including both sides of UV borders.
with open(out/'SurfaceAudit.txt','w') as f:
 def emit(*args):print(*args,file=f)
 for o in objs:
    if o.type!='MESH':continue
    data=o.data
    counts_by_slot=Counter([face.material_index for face in data.polygons])
    emit(o.name,'render-hidden',o.hide_render,'slots',[(j,mat.name,counts_by_slot[j]) for j,mat in enumerate(data.materials) if mat])
    if data.uv_layers.active:
        uv=np.array([v.uv[:] for v in data.uv_layers.active.data])
        emit('UV',data.uv_layers.active.name,uv.min(0),uv.max(0),'out of bounds',np.count_nonzero((uv<0)|(uv>1)))
 bm=bmesh.new();bm.from_mesh(m);uv=bm.loops.layers.uv.active
 seams=[]
 for e in bm.edges:
    if len(e.link_loops)!=2:continue
    u,v=e.link_loops
    a,b=u[uv].uv,v.link_loop_next[uv].uv
    if (a-b).length>1e-5:seams.append([a[:],b[:]])
 centroids=np.array([np.mean([l[uv].uv[:] for l in face.loops],axis=0) for face in bm.faces])
 bm.free();emit('UV seam endpoint samples',len(seams))
 for node in bpy.data.materials['Human'].node_tree.nodes:
    if node.type!='TEX_IMAGE':continue
    im=node.image;w,h=im.size
    pixels=np.empty(w*h*4,dtype='f');im.pixels.foreach_get(pixels);pixels=pixels.reshape(h,w,4)
    def sample(pt):return pixels[(pt[:,1]*h).astype(int).clip(0,h-1),(pt[:,0]*w).astype(int).clip(0,w-1)]
    values=sample(centroids)
    a,b=[sample(np.array(seams)[:,j]) for j in (0,1)]
    emit(im.name,'faces',len(values),'transparent',np.count_nonzero(values[:,3]<.01),'black',np.count_nonzero(values[:,:3].max(1)<1e-6),'channel std',values.std(0),'seam RGB distance median and p95',np.percentile(np.linalg.norm(a[:,:3]-b[:,:3],axis=1),[50,95]))
bs=bpy.data.materials['Human'].node_tree.nodes['Principled BSDF']
check('SSS',bs.inputs['Subsurface Weight'].default_value)
preset(s,'average');clear_outfit(s);s['hair']=''
pick(s,'under','training')
ob.modifiers['Surface'].show_viewport=False
with open(out/'Morph.csv','w',newline='') as f:
 writer=csv.writer(f)
 writer.writerow(['case','bust','underbust','rib','span','waist','abdomen','depth','root','gap','lowerRibsMaxDeltaCm','abdomenMaxDeltaCm','lateralMaxDeltaCm','outsideMaxDeltaCm','invertedFaces','staticTrainingPairs'])
 for band in ['manual','75']:
    preset(s,'average')
    if band=='75':cmd('band:75')
    base=evaluate()[3];r=t.p
    m.calc_loop_triangles();tris=np.array([tri.vertices[:] for tri in m.loop_triangles])
    def normal(p):
        a,b,c=p[tris].transpose(1,0,2);return np.cross(b-a,c-a)
    for cup in chart['delta']:
        cmd('cup:'+cup);d,_,_,q=evaluate()
        move=cm(np.linalg.norm(q-base,axis=1))
        rev=np.count_nonzero((normal(base)*normal(q)).sum(1)<=0)
        limits=[move[sel].max() for sel in [(r[:,2]>1.03)&(r[:,2]<=1.141),r[:,2]<1.03,abs(r[:,0])>=.158,~t.local]]
        ob.modifiers['Surface'].show_viewport=True;hits=intersections(s);ob.modifiers['Surface'].show_viewport=False
        writer.writerow([band+cup,*[round(d[n],5) for n in ('chest','underbust','rib','span','waist','abdomen','depth','root','gap')],*limits,rev,hits])
        check('morph',band,cup,limits[-1],'inversions',rev,'training',hits)
ob.modifiers['Surface'].show_viewport=True
for c in ('AA','C','F'):
 cmd('cup:'+c)
 for k,n in [('under','cotton_set'),('top','tee'),('top','shirt'),('outer','jacket')]:
    clear_outfit(s);pick(s,k,n)
    check('isolated',c,n,intersections(s))
clear_outfit(s);pick(s,'top','shirt');pick(s,'outer','jacket')
for cut in ('closefit','regularfit','relaxed'):
 cmd(cut+':outer')
 check('shirt+jacket',cut,'stack pairs',intersections(s))
