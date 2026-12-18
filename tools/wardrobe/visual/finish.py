from pathlib import Path
import bpy,os,json
here=Path(__file__).parent
txt=bpy.data.texts['preview.py']
txt.clear();txt.write((here/'preview13.py').read_text())
bpy.data.texts.new('style').write((here/'style.json').read_text())
anchors=Path(os.environ['FIT_OUT'])/'anchors.json'
if anchors.exists():bpy.data.texts.new('anchors').write(anchors.read_text())
jacket=bpy.data.objects['jacket']
md=jacket.modifiers.new('Sleeve ease','DISPLACE')
md.direction='NORMAL';md.mid_level=0
jacket.modifiers.move(len(jacket.modifiers)-1,0)
exec(txt.as_string(),globals())
bpy.ops.wm.save_as_mainfile(filepath=str(Path(os.environ['FIT_OUT'])/'Fitting.blend'))
