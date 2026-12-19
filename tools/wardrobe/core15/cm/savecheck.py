import os,bpy
from pathlib import Path
exec(bpy.data.texts['preview.py'].as_string(),globals())
s=bpy.context.scene
if Path(bpy.data.filepath).name=='Fitting.blend':
 s.visual_top='shirt'
 bpy.ops.forma.choose(action='band:75');bpy.ops.forma.choose(action='cup:C')
 o=objs['shirt'];o.q_pos=(.011,.012,.013);o.q_rot=(.023,.024,.025);o.q_link=False;o.q_scale=(.98,1.02,1.01)
 bpy.ops.forma.choose(action='apply:')
 bpy.ops.wm.save_as_mainfile(filepath=str(Path(os.environ['FIT_OUT'])/'Scratch.blend'),copy=True)
else:
 assert s['cup_choice']=='C' and abs(s.cm_chest-92)<.02 and abs(s.cm_underbust-75)<.02
 o=objs['shirt']
 assert s['top']=='shirt' and snapshot(o)==o['committed'] and abs(o.q_pos[0]-.011)<1e-5 and abs(o.scale.y-1.02)<1e-5
 print('SAVE REOPEN PASS',snapshot(o))
