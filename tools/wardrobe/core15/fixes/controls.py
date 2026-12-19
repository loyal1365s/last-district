for code,labels in {
'en':['Clear Outfit','Body inspection · technical','Transform Selected Item','Move','Rotate','Scale','Uniform Scale','Apply','Cancel','Reset Transform','Restore outfit','Choose an item','Undo','Redo'],
'fa':['حذف همه پوشاک','بررسی فنی بدن','تبدیل آیتم انتخابی','حرکت','چرخش','مقیاس','مقیاس یکسان','اعمال','لغو','بازنشانی تبدیل','بازیابی پوشش','یک آیتم انتخاب کنید','واگرد','انجام دوباره']
}.items():words[code].update(zip('clear inspect transform move rotation scale uniform apply cancel zero previous select undo redo'.split(),labels))
def snapshot(o):
    return json.dumps([list(o.q_pos),list(o.q_rot),list(o.q_scale),o.q_uniform,o.q_link])
def restore_transform(o,raw):
    o.q_pos,o.q_rot,o.q_scale,o.q_uniform,o.q_link=json.loads(raw)
def clear_outfit(s):
    keys=[*slots,*bases]
    if any(item(s,k) for k in keys):
        s['outfit_backup']=json.dumps({k:[item(s,k),bool(s['hidden_'+k])] for k in keys})
    for k in keys:
        if item(s,k):s['last_'+k]=item(s,k)
        if k in bases:s['present_'+k]=False
        else:s[k]=''
        s['hidden_'+k]=False
    s['focus']='top';refresh(s)
def tools_ui(ui,s):
    t=words[s['wear_language']];rtl=t['direction']=='rtl'
    tx=visual if rtl else str
    def action(row,key,icon='NONE',on=False):
        row.operator('forma.choose',text=tx(t[key]),icon=icon,depress=on,translate=False).action=key+':'
    row=ui.row(align=True);action(row,'clear','TRASH')
    if s.get('outfit_backup'):action(row,'previous','LOOP_BACK')
    action(ui,'inspect','MESH_DATA',s.get('inspect_mode',False))
    box=ui.box();box.label(text=tx(t['transform']),icon='ORIENTATION_LOCAL')
    k=s['focus'];n=item(s,k)
    if not n:box.label(text=tx(t['select']));return
    o=objs[n]
    box.label(text=tx(t[n]),icon='LOCKED' if o.q_lock else 'OBJECT_DATA')
    if o.q_lock:
        box.operator('forma.choose',text=tx(t['unlock'])).action='guard:'+k
        return
    mode=s.get('tool','move')
    row=box.row(align=True)
    for a in (['scale','rotation','move'] if rtl else ['move','rotation','scale']):action(row,a,on=mode==a)
    if mode=='scale':box.prop(o,'q_link',text=tx(t['uniform']))
    if mode=='scale' and o.q_link:box.prop(o,'q_uniform',text=tx(t['scale']))
    else:
        for i,c in enumerate('XYZ'):box.prop(o,{'move':'q_pos','rotation':'q_rot','scale':'q_scale'}[mode],index=i,text=c)
    row=box.row(align=True);action(row,'apply','CHECKMARK');action(row,'cancel','X')
    action(box,'zero','LOOP_BACK')
    row=box.row(align=True)
    for c in ('undo','redo'):row.operator('ed.'+c,text=tx(t[c]))
def tool_command(s,act):
    if act=='inspect':
        s['inspect_mode']=not s.get('inspect_mode',False)
        if s['inspect_mode']:clear_outfit(s)
        for i,mat in enumerate(['Human','Technical zones']):
            objs['Forma'].data.materials[i]=bpy.data.materials['Diagnostic'] if s['inspect_mode'] else bpy.data.materials[mat]
    elif act=='clear':clear_outfit(s)
    elif act=='previous':
        for k,(n,h) in json.loads(s['outfit_backup']).items():
            if k in bases:s['present_'+k]=bool(n)
            else:s[k]=n
            s['hidden_'+k]=h
        refresh(s)
    elif act in ('move','rotation','scale'):s['tool']=act
    else:
        n=item(s,s['focus'])
        if not n or objs[n].q_lock:return
        o=objs[n]
        if act=='apply':o['committed']=snapshot(o)
        elif act=='cancel':restore_transform(o,o['committed'])
        elif act=='zero':restore_transform(o,'[[0,0,0],[0,0,0],[1,1,1],1,true]')
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':area.spaces.active.show_gizmo=True;area.tag_redraw()
class FORMA_GGT_axes(bpy.types.GizmoGroup):
    bl_idname='FORMA_GGT_axes'
    bl_label='Forma XYZ'
    bl_space_type='VIEW_3D'
    bl_region_type='WINDOW'
    bl_options={'3D','PERSISTENT','SCALE'}
    @classmethod
    def poll(cls,c):
        s=c.scene
        if 'focus' not in s:return False
        n=item(s,s['focus'])
        return bool(n and not objs[n].q_lock and not objs[n].hide_viewport)
    def setup(self,c):
        self.axes=[]
        for mode in ('move','rotation','scale'):
            for i,col in enumerate(((1,.18,.12),(.25,.91,.23),(.12,.48,1))):
                g=self.gizmos.new('GIZMO_GT_dial_3d' if mode=='rotation' else 'GIZMO_GT_arrow_3d')
                if mode=='scale':g.draw_style='BOX'
                g.color=col;g.color_highlight=(1,.8,.18);g.alpha=.9;g.alpha_highlight=1
                g.scale_basis=.86;g.line_width=3
                self.axes.append((g,mode,i))
    def draw_prepare(self,c):
        s=c.scene;o=objs[item(s,s['focus'])]
        for g,mode,i in self.axes:
            g.hide=mode!=s.get('tool','move')
            if g.hide or g.is_modal:continue
            axis=Vector([float(i==j) for j in range(3)])
            mat=o.rotation_euler.to_matrix().to_4x4()@axis.to_track_quat('Z','Y').to_matrix().to_4x4()
            mat.translation=o.matrix_world@Vector(o['pivot'])
            g.matrix_basis=mat
            key={'move':'q_pos','rotation':'q_rot','scale':'q_scale'}[mode]
            single=mode=='scale' and o.q_link
            start=o.q_uniform if single else getattr(o,key)[i]
            def setter(value,o=o,key=key,i=i,single=single,start=start):
                if single:o.q_uniform=start+value
                else:getattr(o,key)[i]=start+value
            def getter(o=o,key=key,i=i,single=single,start=start):return (o.q_uniform if single else getattr(o,key)[i])-start
            g.target_set_handler('offset',get=getter,set=setter)
