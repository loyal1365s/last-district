import os,bpy,bmesh
from pathlib import Path
exec(bpy.data.texts['preview.py'].as_string(),globals())
s=bpy.context.scene
def test(*v):print('CHECK',*v,flush=True)
def cmd(key):assert bpy.ops.forma.choose(action=key+':')=={'FINISHED'}
out=Path(os.environ['FIT_OUT'])
with open(out/'Materials.txt','w') as f:
 for o in objs:
    if o.type!='MESH':continue
    print(o.name,[(i,m.name,sum(p.material_index==i for p in o.data.polygons)) for i,m in enumerate(o.data.materials) if m],file=f)
 for m in bpy.data.materials:
    if m.use_nodes:
        print(m.name,[(n.image.name,list(n.image.size),n.image.colorspace_settings.name,bool(n.image.packed_file)) for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image],file=f)
m=objs['Forma'].data
bm=bmesh.new();bm.from_mesh(m)
assert all(e.is_manifold for e in bm.edges)
bm.verts.ensure_lookup_table();part=[bm.verts[0]];part[0].tag=True
for v in part:
 for e in v.link_edges:
    b=e.other_vert(v)
    if not b.tag:part.append(b);b.tag=True
assert len(part)==len(m.vertices)
uv=bm.loops.layers.uv.active
test('body connected vertices',len(part),'UV',m.uv_layers.active.name,'collapsed UV faces',sum(len({tuple(l[uv].uv) for l in face.loops})<3 for face in bm.faces))
bm.free()
assert len(previews)==37
for k,n in [('top','shirt'),('bottom','jeans'),('outer','jacket'),('feet','boots'),('under','lace_set'),('head','fedora')]:assert pick(s,k,n)
held=[s[k] for k in slots];hair=s['hair'];mass=s.forma_mass
cmd('clear')
assert all(objs[n].hide_render and objs[n].hide_viewport for n in [*catalog,*bases])
assert hair==s['hair'] and mass==s.forma_mass and not objs[hair].hide_render
cmd('previous');assert held==[s[k] for k in slots]
cmd('inspect');assert m.materials[0].name=='Diagnostic'
cmd('inspect');assert m.materials[0].name=='Human'
s.visual_base_top='berry';assert not objs['base_top'].hide_render
test('clear restore inspect base reselection OK')
s.visual_top='shirt';o=objs['shirt']
for axis in ['move','rotation','scale']:cmd(axis)
o.q_pos=(.02,-.01,.015);o.q_rot=(.08,.04,.05);o.q_link=False;o.q_scale=(1.03,1.04,.98)
cmd('apply');saved=snapshot(o);cmd('zero');cmd('cancel');assert snapshot(o)==saved
s.forma_mass=.4;bpy.ops.forma.choose(action='size:top');assert snapshot(o)==saved
cmd('zero');cmd('apply')
test('XYZ commit reset cancel after refit OK')
cmd('clear');s['hair']='';refresh(s)
for n in designs:
 pick(s,'under',n)
 for shape in ['average','athletic','heavy']:
    preset(s,shape)
    test(n,shape,'M garment-body pairs',intersections(s))
for lang in words:
 for k in 'clear inspect transform move rotation scale uniform apply cancel zero previous select undo redo'.split():assert words[lang][k]
test('labels',list(words))
for key,group in [('tee','trousers'),('shirt','jeans')]:
 for sub in ['average','slim','athletic','muscular','broad','heavy','curvy']:
    s['top']=key;s['bottom']=group;s['outer']='jacket';s['under']='cotton_set'
    preset(s,sub)
    pts=[]
    for f in [-.72,0,1.0]:
        objs['jacket'].q_fit=f
        pts.append(array(objs['jacket'].data.vertices,'co'))
    assert np.isfinite(pts).all() and np.max(abs(pts[0]-pts[2]))>.001
    test(key,group,sub,'three cuts OK')
test('completed')
