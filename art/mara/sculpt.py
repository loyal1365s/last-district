import sys,os
sys.path.insert(0,os.getcwd()+'/mpfb2-HEAD/src')
import bpy,shutil
os.makedirs(os.getcwd()+'/bl_ext/local',exist_ok=True)
shutil.copytree(sys.path[0]+'/mpfb',os.getcwd()+'/bl_ext/local/mpfb') if not os.path.exists(os.getcwd()+'/bl_ext/local/mpfb') else None
sys.path.insert(0,os.getcwd())
import bl_ext
bl_ext.__path__=[os.getcwd()+"/bl_ext"]
import bl_ext.local.mpfb as mpfb
bpy.context.preferences.addons.new().module="bl_ext.local.mpfb"
mpfb.register()
from bl_ext.local.mpfb.services.humanservice import HumanService as H
from bl_ext.local.mpfb.services import TargetService
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
d=TargetService.get_default_macro_info_dict()
d.update(gender=0.,age=.53,muscle=.61,weight=.46,height=.53,race=dict(asian=.23,caucasian=.68,african=.09))
h=H.create_human(macro_detail_dict=d)
r=H.add_builtin_rig(h,'mixamo')
for a,k in [('clothes/male_casualsuit05','Clothes'),('clothes/shoes04','Clothes'),('hair/ponytail01','Hair'),('eyes/high-poly','Eyes'),('eyebrows/eyebrow004','Eyebrows'),('eyelashes/eyelashes01','Eyelashes')]:
 H.add_mhclo_asset(os.path.abspath('art/'+a+'/'+a.split('/')[1]+'.mhclo'),h,k,subdiv_levels=0,material_type='NONE')
for o in bpy.context.scene.objects:print('PART',o.name,o.type,len(o.vertex_groups),[m.type for m in o.modifiers])
bpy.ops.wm.save_as_mainfile(filepath=os.getcwd()+'/source.blend')
