from pathlib import Path
import bpy
exec(bpy.data.texts['preview.py'].as_string(),globals())
s=bpy.context.scene
objects=bpy.data.objects
def click(action):assert bpy.ops.forma.choose(action=action)=={'FINISHED'},action
def card(n):setattr(s,'visual_'+catalog[n][0],n)
def pos(n):return array(objects[n].data.vertices,'co')
def seen(n):return not objects[n].hide_viewport and not objects[n].hide_render
count=len(objects)
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE' and i.users)
assert words['en'].keys()==words['fa'].keys()
for n in styles*2:
    s.visual_hair=n
    assert s['hair']==n
    mat=bpy.data.materials[n].node_tree.nodes
    assert mat['Principled BSDF'].inputs['Base Color'].links[0].from_node.inputs[2].links[0].from_node==mat['Hair tint']
    assert [a for a in styles[1:] if seen(a)]==([n] if n!='bob02' else [])
    assert objects['Forma'].modifiers['Bob visibility'].show_render==(n!='bob02')
    if n!='bob02':assert objects[n].find_armature()==objects['Forma'].find_armature()
for k in range(len(colors)):
    click('haircolor')
    assert np.allclose(bpy.data.materials[n].node_tree.nodes['Hair tint'].outputs[0].default_value[:3],colors[s['hair_color']])
s.forma_tint=(.13,.14,.12)
assert s['hair_color']=='customhair'
click('eye:hair');assert visible(s,'hair')==''
click('eye:hair');assert visible(s,'hair')==n
click('remove:hair');assert not item(s,'hair')
click('restore:hair');assert seen(n)
print('PASS hair, rig assignment, hide, removal, preset and custom tint',flush=True)
for name,slot in bases.items():
    click('remove:'+slot)
    assert seen(name)
    setattr(s,'visual_'+name,'berry')
    assert s[name]=='berry'
    for amount in [0,35,100,0]:
        setattr(s,'alpha_'+name,amount)
        assert abs(bpy.data.materials[name].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value-1+amount/100)<.001
        assert seen('lining_'+name)==(amount>0)
        assert seen(name)==(amount<100)
    click('eye:'+name);assert not seen(name) and item(s,name)==name
    click('eye:'+name);assert seen(name)
    click('remove:'+name);assert not item(s,name) and seen('lining_'+name)
    click('restore:'+name);assert seen(name)
    click('restore:'+slot);assert not seen(name) and not seen('lining_'+name)
print('PASS independent base, opacity, lining, restoration',flush=True)
card('shirt');card('jacket')
click('focus:outer');assert s['focus']=='outer'
click('eye:outer');assert seen('shirt') and not seen('jacket') and s['outer']=='jacket' and 'jacket' not in json.loads(s['fit'])
click('eye:outer');assert seen('jacket')
click('remove:outer');assert not s['outer'] and seen('shirt')
q=pos('shirt');click('order:top');assert not np.array_equal(q,pos('shirt'))
click('order:top');assert np.allclose(q,pos('shirt'))
card('boots');q=pos('boots');click('order:feet');assert not np.array_equal(q,pos('boots'))
click('remove:feet');click('restore:outer')
q=pos('jacket');s.forma_breadth=.28;assert not np.array_equal(q,pos('jacket'))
click('language');assert s['wear_language']=='fa'
click('language');assert s['wear_language']=='en'
assert len(objects)==count
print('PASS garment ordering, visibility, profile, bilingual state and object count',count,flush=True)
for k in ('average','athletic','heavy'):
    preset(s,k);print('shirt trousers jacket',k,intersections(s),flush=True)
print('COMPLETE')
s.visual_hair='bob02'
s.visual_bottom='jeans'
for p in ('average','athletic','heavy'):
    preset(s,p)
    print('bob shirt jeans jacket',p,intersections(s),flush=True)
for name in styles:
    assert name in previews
    s.visual_hair=name
    assert s.visual_hair==name
for name in ('base_top','base_bottom'):
    assert objects[name].data is not None
    assert objects[name].data==objects['lining_'+name].data
print('PASS hair catalog and shared fabric bindings')
