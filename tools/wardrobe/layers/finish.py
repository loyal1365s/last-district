import os,bpy
from pathlib import Path
here=Path(__file__).parent
ns={'__file__':str(here/'compose.py')}
exec((here/'compose.py').read_text(),ns)
txt=bpy.data.texts['preview.py'];txt.clear();txt.write(ns['s'])
bpy.data.texts.new('appearance').write((here/'appearance.json').read_text())
exec(txt.as_string(),globals())
bpy.ops.wm.save_as_mainfile(filepath=str(Path(os.environ['FIT_OUT'])/'Fitting.blend'))
