import bpy,bmesh,json
exec(bpy.data.texts['preview.py'].as_string(),globals())
s=bpy.context.scene
def click(action):return bpy.ops.forma.choose(action=action)
def log(*a):print('TEST',*a,flush=True)
count=len(objs)
bm=bmesh.new();bm.from_mesh(objs['Forma'].data)
assert all(e.is_manifold for e in bm.edges)
bm.verts.ensure_lookup_table();queue=[bm.verts[0]];queue[0].tag=True
for v in queue:
 for e in v.link_edges:
    b=e.other_vert(v)
    if not b.tag:queue.append(b);b.tag=True
assert len(queue)==len(bm.verts)
log('manifold',len(queue),'neck links',len(json.loads(objs['Forma']['neck_edges'])))
bm.free()
assert not any('lining' in o.name for o in objs)
assert previews and all(n in previews for n in [*catalog,*styles,*bases])
log('previews',len(previews),'unpacked',[i.name for i in bpy.data.images if i.source=='FILE' and i.users and not i.packed_file])
for lang in words:
 for k in [*designs,*cfg['labels'][lang],*profiles,*layer_keys]:assert k in words[lang],k
 click('language');log('language',s['wear_language'])
for n in styles:
 s.visual_hair=n;click('haircolor')
 assert sum(not objs[m].hide_render for m in styles)==1
click('shade:tone')
for k in slots:s[k]=''
refresh(s)
s.q_mask=True;s.alpha_base_top=0
assert objs['Forma'].modifiers['TorsoCoverage'].show_render
s.alpha_base_top=50
assert not objs['Forma'].modifiers['TorsoCoverage'].show_render
for k in bases:
 click('remove:'+k);assert objs[k].hide_render
 click('restore:'+k);assert not objs[k].hide_render
s.q_mask=False
for n in designs:
 s.visual_under=n
 o=objs[n];assert s['under']==n and not o.hide_render and objs['base_top'].hide_render
 a=array(o.data.vertices,'co')
 click('size:under');assert np.max(abs(a-array(o.data.vertices,'co')))>0
 click('swatch:under')
 preset(s,'heavy');log(n,s['under_size'],'heavy pairs',intersections(s))
 preset(s,'average')
for c in controls:
 setattr(s,'forma_'+c,.27);setattr(s,'forma_'+c,0.)
log('body controls',len(controls))
for n in fabrics:fabric(o,n)
o.q_clear=61;assert abs(o.q_opacity-39)<.01 and objs['base_top'].hide_render
for k,n in [('top','shirt'),('bottom','jeans'),('outer','jacket'),('feet','boots'),('head','fedora')]:assert pick(s,k,n)
for k in [*slots,'hair']:
 if not item(s,k):continue
 o=objs[item(s,k)]
 click('eye:'+k);assert o.hide_render
 click('eye:'+k);assert not o.hide_render
 click('guard:'+k);click('remove:'+k);assert item(s,k)
 click('guard:'+k);click('remove:'+k);assert not item(s,k)
 click('restore:'+k);assert item(s,k)==o.name
 o.q_pos=(.01,0,0);o.q_rot=(0,0,.03);o.q_uniform=1.05
 assert o.scale.x>1 and o.location.length>0
 click('zero:'+k);assert o.location.length<.0001
 log('layer',k)
s['head']='';s['under']='cotton_set';s['under_size']='M'
for n in ('average','slim','athletic','muscular','broad','heavy','curvy'):
 preset(s,n);log(n,'stack pairs',intersections(s))
assert len(objs)==count
log('PASS',count)
