import bpy
from mathutils.bvhtree import BVHTree
import math
from mathutils import Vector
exec(bpy.data.texts['fit.py'].as_string())
catalog,tapes,words=json.loads(bpy.data.texts['data'].as_string())
profiles={'average':{},'slim':{'MassDown':.85},'heavy':{'MassUp':1},'broad':{'Breadth':.65},'wide':{'Pelvis':.65}}
def coords(block):
    a=np.empty(len(block)*3,dtype='f')
    block.foreach_get('co',a)
    return a.reshape(-1,3).astype(float)

def dress(profile,top,bottom,ts,bs):
    obj=bpy.data.objects['Forma']
    keys=obj.data.shape_keys.key_blocks
    if profile!='custom':
        for key in list(keys)[1:]:key.value=profiles[profile].get(key.name,0)
    w=[k.value for k in list(keys)[1:]]
    body=measure(tapes,w)
    base=coords(keys[0].data)
    p=base.copy()
    for key in list(keys)[1:]:
        if key.value:p+=key.value*(coords(key.data)-base)
    skin=[tuple(f.vertices) for f in obj.data.polygons if obj.data.materials[f.material_index].name=='Human']
    tree=BVHTree.FromPolygons(p.tolist(),skin)
    skin_tree=tree
    results={}
    for name in catalog:
        o=bpy.data.objects[name]
        o.hide_render=o.hide_viewport=name not in (top,bottom)
    for name,size in [(bottom,bs),(top,ts)]:
        item=catalog[name]
        report=assess(item,size,body)
        o=bpy.data.objects[name];m=o.data
        original=np.array([v.vector[:] for v in m.attributes['pattern'].data])
        idx=np.array([v.value for v in m.attributes['bind'].data])
        rest=original+(p-base)[idx]*.83
        x,y,z=original.T
        upper=item[0]=='top'
        anchor=np.clip((z-(1.24 if upper else .84))/.08,0,1)
        radial=original.copy()
        radial[:,2]=0
        if not upper:radial[:,0]-=np.sign(x)*.106*np.clip((.81-z)/.15,0,1)
        radial[:,1]+=.015
        radial/=np.maximum(.015,np.linalg.norm(radial,axis=1))[:,None]
        grade=sizes[size]/628*np.clip((.25-abs(x))/.09,0,1)
        if not upper:grade*=np.clip((z-.08)/.72,.35,1)
        rest+=radial*(grade+.002+(.012*np.clip((1.02-z)/.12,0,1) if upper else 0))[:,None]
        edges=np.array([e.vertices[:] for e in m.edges])
        q=relax(rest,edges,anchor,item[3],tree,.005 if upper else .004)

        faces=[tuple(f.vertices) for f in m.polygons]
        # Face-level correction catches thin overlaps between sampled vertices.
        for iteration in range(9):
            garment=BVHTree.FromPolygons(q.tolist(),faces)
            hits=tree.overlap(garment)
            if not hits or iteration==8:break
            for i in {i for _,f in hits for i in faces[f]}:
                loc,n,_,_=tree.find_nearest(q[i])
                normal=np.asarray(n)
                if upper and z[i]<.99:normal=radial[i]
                q[i]+=.00175*normal
        m.vertices.foreach_set('co',q.astype('f').ravel());m.update()
        results[name]=(report,len(skin_tree.overlap(garment)),len(lower.overlap(garment)) if upper else 0)
        if not upper:
            lower=garment
            tree=BVHTree.FromPolygons(p.tolist()+q.tolist(),skin+[tuple(i+len(p) for i in f) for f in faces])
    bpy.context.scene['fit']=json.dumps(results)
    return results

options={'language':list(words),'body':[*profiles,'custom'],
         'top':[g for g in catalog if catalog[g][0]=='top'],'ts':list(sizes),
         'bottom':[g for g in catalog if catalog[g][0]=='bottom'],'bs':list(sizes)}
def selected(s):
    return [s['wear_'+key] for key in ('body','top','bottom','ts','bs')]
def local(s):
    return words[s['wear_language']]
def initialize(s):
    for key,values in options.items():
        if s.get('wear_'+key) not in values:s['wear_'+key]='M' if key in ('ts','bs') else values[0]
def number(t,value):
    return str(value).translate(str.maketrans('0123456789.',t['digits']+t['decimal']))
class Wear(bpy.types.Operator):
    bl_idname='forma.choose'
    bl_label='Forma'
    action:bpy.props.StringProperty()
    def execute(self,context):
        s=context.scene
        key=self.action
        if key in options:
            values=options[key]
            prop='wear_'+key
            s[prop]=values[(values.index(s[prop])+1)%len(values)]
            if key!='language':s['dirty']=True
        elif key=='load':
            dress(*selected(s));s['dirty']=False
        else:
            cam=s.camera
            cam.location={'front':(0,-3,.82),'side':(3,0,.82),'rear':(0,3,.82)}[key]
            cam.rotation_euler=(Vector((0,0,.82))-cam.location).to_track_quat('-Z','Y').to_euler()
            context.space_data.region_3d.view_perspective='CAMERA'
        context.area.tag_redraw()
        return {'FINISHED'}

class Fitting(bpy.types.Panel):
    bl_idname='FORMA_PT_fitting'
    bl_label='Forma 01'
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category='Forma'
    def draw(self,context):
        s=context.scene;t=local(s)
        rtl=t['direction']=='rtl'
        layout=self.layout
        def pair(a,b):
            return (b,a) if rtl else (a,b)
        def line(value):
            row=layout.row();row.alignment='RIGHT' if rtl else 'LEFT';row.label(text=value,translate=False)
        line(t['title'])
        for key in options:
            v=s['wear_'+key]
            label=t['size' if key in ('bs','ts') else key]
            value=words[v]['name'] if key=='language' else t.get(v,v)
            layout.operator('forma.choose',text='   ·   '.join(pair(label,value)),translate=False).action=key
        layout.operator('forma.choose',text=t['load'],translate=False).action='load'
        row=layout.row(align=True)
        for key in (['rear','side','front'] if rtl else ['front','side','rear']):
            row.operator('forma.choose',text=t[key],translate=False).action=key
        if s.get('dirty'):line(t['changed']);return
        line(t['ease'])
        for g,(zones,hits,layers) in json.loads(s['fit']).items():
            line(t[g])
            for zone,(_,ease,status) in zones.items():
                label=' '.join(pair(t[zone],t[status]))
                value=' '.join(pair(number(t,format(ease,'.1f')),t['cm']))
                line('  '.join(pair(label,value)))
            line('  '.join(pair(t['pairs'],number(t,hits+layers))))
def register():
    initialize(bpy.context.scene)
    for cls in [Wear,Fitting]:
        old=getattr(bpy.types,cls.__name__,None) or getattr(bpy.types,cls.bl_idname,None)
        if old:bpy.utils.unregister_class(old)
        bpy.utils.register_class(cls)
if __name__=='__main__':register()
