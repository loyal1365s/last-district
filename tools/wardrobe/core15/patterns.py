"""Cut independent panels from a refined copy of the neutral, UV-mapped surface."""
import bpy,bmesh,json,os,numpy as np
from pathlib import Path
from mathutils.kdtree import KDTree
here=Path(__file__).parent
config=json.loads((here/'designs.json').read_text())
bpy.data.texts.new('designs').write(json.dumps(config))
text=bpy.data.texts['data']
cat,tapes,words,slots,over=json.loads(text.as_string())
slots['under']='under'
for lang in words:words[lang].update(config['labels'][lang])
body=bpy.data.objects['Forma']
base=np.array([v.co[:] for v in body.data.vertices]);kd=KDTree(len(base))
for i,pt in enumerate(base):kd.insert(pt,i)
kd.balance()
bpy.context.view_layer.update()
surface=bpy.data.meshes.new_from_object(body.evaluated_get(bpy.context.evaluated_depsgraph_get()))
for name,(preset,hem,neck,strap,rise,cut,arch,color,en,fa) in config['designs'].items():
    cat[name]=['under',name,{'chest':83,'waist':72,'hip':96},.8,.001]
    words['en'][name]=en;words['fa'][name]=fa
    bm=bmesh.new();bm.from_mesh(surface)
    remove=[]
    for f in bm.faces:
        x,y,z=f.calc_center_median();x=abs(x)
        if z<.57 or z>1.376 or x>.212:remove.append(f);continue
        edge=cut+arch*(min(x/.188,1)**1.5)
        lower=edge<=z<=rise and x<.2
        upper=(max(hem,edge)<=z<neck+.024*min(1,x/.11) and x<.18-.022*np.clip((z-1.10)/.12,0,1))
        strapface=strap>0 and neck<=z<1.375 and abs(x-(.105+.022*(z-neck)))<strap/2
        if not (lower or upper or strapface):remove.append(f)
    bmesh.ops.delete(bm,geom=remove,context='FACES')
    # Remove tiny disconnected fragments at arm holes, then shape panel borders.
    scraps=[]
    for v in bm.verts:
        if v.tag:continue
        part=[v];v.tag=True
        for a in part:
            for e in a.link_edges:
                b=e.other_vert(a)
                if not b.tag:b.tag=True;part.append(b)
        if len(part)<32:scraps.extend(part)
    bmesh.ops.delete(bm,geom=scraps,context='VERTS')
    border=[v for v in bm.verts if v.is_boundary]
    for _ in range(3):
        updates=[]
        for v in border:
            ne=[e.other_vert(v).co for e in v.link_edges if e.is_boundary]
            if len(ne)==2:updates.append((v,v.co*.58+(ne[0]+ne[1])*.21))
        for v,p in updates:v.co=p
    bm.normal_update()
    for v in bm.verts:v.co+=v.normal*(.0045 if not v.is_boundary else .0055)
    mesh=bpy.data.meshes.new(name);bm.to_mesh(mesh);bm.free()
    mesh.update()
    assert mesh.uv_layers.active and len(mesh.vertices)>150
    obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj)
    obj.hide_viewport=obj.hide_render=True
    attr=mesh.attributes.new('bind','INT','POINT')
    ids=[kd.find(v.co)[1] for v in mesh.vertices]
    attr.data.foreach_set('value',np.array(ids,dtype='i'))
    q=np.array([v.co[:] for v in mesh.vertices]);normals=np.array([v.normal[:] for v in mesh.vertices])
    for key,offset in [('S',-.0011),('M',0),('L',.0028),('XL',.0053)]:
        a=mesh.attributes.new('fit_'+key,'FLOAT_VECTOR','POINT')
        a.data.foreach_set('vector',(q+normals*offset).astype('f').ravel())
    for f in mesh.polygons:f.material_index=0;f.use_smooth=True
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*color,1)
    mesh.materials.append(mat)
    sub=obj.modifiers.new('Finish','SUBSURF');sub.levels=1;sub.render_levels=1
    shell=obj.modifiers.new('Bound edge','SOLIDIFY');shell.thickness=.0009;shell.offset=1
    print(name,len(mesh.vertices),len(mesh.polygons),flush=True)
text.clear();text.write(json.dumps([cat,tapes,words,slots,over]))
st=bpy.data.texts['style'];style=json.loads(st.as_string());style['layers']['under']={'order':0}
st.clear();st.write(json.dumps(style))
bpy.ops.wm.save_as_mainfile(filepath=str(Path(os.environ['FIT_OUT'])/'Patterns.blend'))
