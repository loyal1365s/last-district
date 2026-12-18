from pathlib import Path
import bpy,os
here=Path(__file__).resolve().parent
txt=bpy.data.texts['preview.py']
txt.clear();txt.write((here/'preview12.py').read_text())
bpy.data.objects['Forma'].modifiers['Source refinement'].show_viewport=False
exec(txt.as_string(),globals())
bpy.ops.wm.save_as_mainfile(filepath=str(Path(os.environ['FIT_OUT'])/'Fitting.blend'))
