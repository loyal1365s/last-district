import bpy,json
s=bpy.context.scene
o=bpy.data.objects
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE' and i.users)
def choose(k):
    assert bpy.ops.forma.choose(action=k)=={'FINISHED'}
choose('language')
assert s['wear_language']=='fa'
choose('body')
assert s['wear_body']=='slim' and s.forma_mass<-.8
s.forma_midriff=.23
s.forma_stature=.15
assert s['wear_body']=='custom'
choose('top');choose('ts');choose('bottom');choose('bs')
choose('load')
assert not s['dirty']
assert set(json.loads(s['fit']))=={'shirt','jeans'}
assert abs(o['Forma'].data.shape_keys.key_blocks['Midriff'].value-.23)<.001
assert o['tee'].hide_viewport and not o['shirt'].hide_viewport
choose('reset');choose('language')
assert s['wear_language']=='en' and s['wear_body']=='average'
print('PASSED',s['fit'])
