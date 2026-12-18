import os,bpy
exec(bpy.data.texts['preview.py'].as_string(),globals())
s=bpy.context.scene
objects=bpy.data.objects
assert all(im.packed_file for im in bpy.data.images if im.source=='FILE' and im.users)
assert words['en'].keys()==words['fa'].keys()
assert sum(len(objects[n].data.vertices) for n in ('Forma',*bases))==56159
assert all(len(objects[n].data.shape_keys.key_blocks)==17 for n in ('Forma',*bases))
def choose(k):assert bpy.ops.forma.choose(action=k)=={'FINISHED'}
def card(n):
    slot=catalog[n][0]
    setattr(s,'visual_'+slot,n)
    assert s[slot]==n and not objects[n].hide_render and getattr(s,'visual_'+slot)==n
def pos(n):return array(objects[n].data.vertices,'co')
assert previews and len(previews)==28
for key in [*catalog,*bases]:
    assert all(t[key] for t in words.values())
    assert (Path(bpy.data.filepath).parent/'Thumbnails'/(key+'.png')).stat().st_size>1000
for lang in ['en','fa']:
    assert s['wear_language']==lang
    for slot in slots:
        for name in items[slot]:
            card(name)
            if catalog[name][2]:
                before=pos(name);choose('size:'+slot)
                assert np.max(abs(before-pos(name)))>.0001
            choose('remove:'+slot)
            assert not s[slot] and objects[name].hide_render
    choose('language')
print('PASS cards, sizes, removals and languages',flush=True)
card('tee');card('trousers')
assert all(objects[k].hide_render for k in bases)
card('jacket');assert not allowed(s,'top','blazer')
choose('remove:outer');assert s['top']=='tee'
card('fedora');card('boots');choose('remove:head');assert s['feet']=='boots'
choose('remove:feet')
for base,slot in bases.items():
    choose('remove:'+slot);assert not objects[base].hide_render
    setattr(s,'visual_'+base,'berry')
    assert s[base]=='berry'
    choose('shade:'+base)
    assert s[base]=='sage'
assert all(not objects[n].hide_viewport for n in bases)
card('tee');card('trousers')
fingerprints=set()
for profile in profiles:
    preset(s,profile)
    fingerprint=tuple(round(q[1],3) for group in json.loads(s['fit']).values() for q in group.values())
    fingerprints.add(fingerprint)
    before=pos('tee')
    s.forma_stature=.12
    assert np.max(abs(before-pos('tee')))>.001
    assert objects['base_bottom'].data.shape_keys.key_blocks['Stature'].value>.11
    print(profile,fingerprint,flush=True)
assert len(fingerprints)==len(profiles)
for key in ['front','side','rear']:
    inspect_view(s,next(a.spaces.active for a in bpy.context.screen.areas if a.type=='VIEW_3D'),key)
print('PASS morphs, base, layers and camera',flush=True)
for p,size in [('average','M'),('slim','S'),('athletic','M'),('heavy','XL'),('curvy','L')]:
    s['top_size']=s['bottom_size']=size
    preset(s,p)
    print('CONTACT',p,size,intersections(s),flush=True)
print('COMPLETE',flush=True)
for top in ['tee','shirt']:
    s['outer_size']=s['top_size']=s['bottom_size']='M'
    s['bottom']='jeans';s['top']=top;s['outer']='jacket'
    preset(s,'average')
    print('JACKET',top,intersections(s),flush=True)
for tone in style['tones']:
    s['tone']=tone;shade(s,'tone')
    assert np.allclose(bpy.data.materials['Human'].node_tree.nodes['Complexion'].outputs[0].default_value[:3],style['tones'][tone])
print('ALL PASS')
