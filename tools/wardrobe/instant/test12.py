import bpy,time,json
exec(bpy.data.texts['preview.py'].as_string(),globals())
s=bpy.context.scene
objects=bpy.data.objects
n=len(objects)
def hit(action):
    assert bpy.ops.forma.choose(action=action)=={'FINISHED'}
    assert len(objects)==n
    for name,row in catalog.items():
        assert objects[name].hide_viewport==objects[name].hide_render==(name!=s[row[0]])
def points(slot):return array(objects[s[slot]].data.vertices,'co')
assert all(im.packed_file for im in bpy.data.images if im.source=='FILE' and im.users)
assert words['en'].keys()==words['fa'].keys()
hit('language');assert s['wear_language']=='fa'
hit('language');assert s['wear_language']=='en'
hit('cycle:top');assert s['top']=='shirt'
q=points('top');hit('size:top');assert not np.array_equal(q,points('top'))
q,r=points('top'),points('bottom')
s.forma_stature=.3
assert not np.array_equal(q,points('top')) and not np.array_equal(r,points('bottom'))
hit('cycle:outer');hit('cycle:head');hit('cycle:feet')
assert not allowed(s,'top','blazer')
hit('remove:head');assert s['feet']=='shoes'
hit('cycle:head');hit('cycle:head');assert s['head']=='tilted'
hit('cycle:feet');assert s['feet']=='boots'
hit('remove:feet');assert s['head']=='tilted'
q=points('top')
hit('remove:outer');assert s['top']=='shirt' and np.array_equal(points('top'),q)
hit('remove:top');assert s['bottom']=='trousers'
hit('cycle:top');hit('remove:bottom');assert s['top']=='tee'
hit('remove:top');hit('remove:head')
assert all(not s[k] for k in slots) and json.loads(s['fit'])=={}
assert all(not objects['Forma'].modifiers['Base '+k].show_render for k in ('top','bottom'))
for slot in ('bottom','top','outer','head','feet'):
    for name in items[slot]:
        hit('cycle:'+slot);assert s[slot]==name
        if catalog[name][2]:
            for _ in range(4):
                q=points(slot);hit('size:'+slot)
                assert np.isfinite(points(slot)).all() and not np.array_equal(points(slot),q)
    hit('remove:'+slot)
for _ in range(15):hit('cycle:top');hit('remove:top')
hit('reset')
for k in slots:hit('cycle:'+k)
start=time.perf_counter()
for i in range(40):s.forma_mass=(i-20)/24
print('40 updates seconds',time.perf_counter()-start)
assert abs(objects['Forma'].data.shape_keys.key_blocks['MassUp'].value-19/24)<1e-5
space=next(a.spaces.active for a in bpy.context.screen.areas if a.type=='VIEW_3D')
for view in ['front','side','rear']:inspect_view(s,space,view)
space.region_3d.view_distance=1.6
assert abs(space.region_3d.view_distance-1.6)<.01
print('PASS',len(objects),len(catalog))
hit('scan')
print('All slots, static evaluated overlaps',s['pairs'])
assert s['pairs']>=0
hit('remove:outer')
assert s['pairs']==-1
for slot in slots:hit('remove:'+slot)
hit('scan');assert not s['pairs']
hit('cycle:bottom');hit('cycle:bottom');hit('cycle:bottom')
assert s['bottom']=='shorts' and not objects['Legs'].hide_render
hit('cycle:bottom');assert s['bottom']=='skirt' and not objects['Legs'].hide_viewport
hit('remove:bottom');assert objects['Legs'].hide_viewport
print('PASS removal, short hems and active-only intersection checks')
