"""Generate the extended Blender text from the versioned 1.3 callbacks."""
from pathlib import Path
here=Path(__file__).parent
s=(here.parent/'visual/preview13.py').read_text()
def replace(a,b):
    global s
    assert a in s,a
    s=s.replace(a,b)
replace('def refresh(s):','def fit_active(s):')
replace('signature=(weights,size,',"signature=(weights,size,s['tucked'],s['boots_out'],s['feet'],s['top'],")
replace("if slot=='feet' and s['bottom']", "if slot=='feet' and not s['boots_out'] and s['bottom']")
replace("            mesh=bpy.data.objects[name].data","            setfit(name,q,x,y,z,s)\n            mesh=bpy.data.objects[name].data")
replace("    if not bpy.data.objects['Legs'].hide_viewport", """    if visible(s,'hair') and s['hair']!='bob02':previous.append(tree(s['hair']))
    if not bpy.data.objects['Legs'].hide_viewport""")
replace("        if not s[slot]:previous.append(tree(base))","""        if not visible(s,slot):previous.append(tree(base if not bpy.data.objects[base].hide_viewport else 'lining_'+base))""")
replace("        if not s[slot]:continue","        if not visible(s,slot):continue")
replace("s['version']='1.3'","s['version']='1.4'\n    init_layers(s)")
replace("    s[slot]=name\n    refresh(s)","""    if not name:update_state(s,slot,'remove');return True
    s[slot]=name;s['hidden_'+slot]=False;s['focus']=slot
    refresh(s)""")
replace("class Wear(",(here/'layers.py').read_text()+'\nclass Wear(')
replace("        elif act=='scan':","""        elif act in ('focus','remove','eye','restore','order') and key in layer_keys:
            if act=='restore' and key in slots and not allowed(s,key,s.get('last_'+key,'')):
                self.report({'WARNING'},visual(words[s['wear_language']]['blocked']))
                return {'CANCELLED'}
            update_state(s,key,act)
        elif act=='haircolor':
            s['hair_color']=next_value(colors,s['hair_color']);hair_update(s)
        elif act=='scan':""")
replace("            if act=='remove':s[key]=''\n            elif act=='size'", "            if act=='size'")
replace("                s[key]=next_value(choices,s[key])","                s[key]=next_value(choices,s[key]);s['hidden_'+key]=False")
replace("Forma 01   /   1.3","Forma 01   /   1.4")
replace("        line(layout,t['wardrobe'])","""        box=layout.box();line(box,t['hair'])
        box.template_icon_view(s,'visual_hair',show_labels=True,scale=4.2,scale_popup=6.0)
        line(box,t[s['hair'] or 'nonehair'])
        button(box,'haircolor',t['haircolor']+' · '+t[s['hair_color']])
        box.prop(s,'forma_tint',text=show(t['customhair']),translate=False)
        line(layout,t['wardrobe'])""")
replace("            line(box,t['on']+' · '+t[name])","            line(box,t['hidden' if s['hidden_'+slot] else 'on']+' · '+t[name])")
replace("            line(box,t[name]+' · '+t['covered' if s[slot] else 'on'])","""            line(box,t[name]+' · '+t['removed' if not item(s,name) else 'hidden' if s['hidden_'+name] else 'covered' if visible(s,slot) else 'on'])
            box.prop(s,'alpha_'+name,text=show(t['transparency']),slider=True,translate=False)""")
replace("        space.show_region_ui=True","        space.show_region_ui=True\n        space.show_region_toolbar=True")
replace('    initialize(bpy.context.scene)','''    bpy.types.Scene.forma_tint=bpy.props.FloatVectorProperty(size=3,subtype='COLOR',min=0,max=1,default=(.16,.065,.028),update=tint_changed)
    for k in bases:setattr(bpy.types.Scene,'alpha_'+k,bpy.props.FloatProperty(subtype='PERCENTAGE',min=0,max=100,default=0,update=base_changed))
    initialize(bpy.context.scene)''')
replace('    for cls in [Wear,Fitting]:','    extra_setup()\n    for cls in [Wear,Fitting,LayerPanel]:')
replace('    if not bpy.app.background:bpy.app.timers.register(open_panel,first_interval=.8)',"""    if not bpy.app.background:
        toolbar=getattr(bpy.types,'VIEW3D_PT_tools_active',None)
        if toolbar:
            old=bpy.app.driver_namespace.get('forma_left')
            if old:toolbar.remove(old)
            toolbar.prepend(draw_manager)
            bpy.app.driver_namespace['forma_left']=draw_manager
        bpy.app.timers.register(open_panel,first_interval=.8)""")
compile(s,'preview.py','exec')
