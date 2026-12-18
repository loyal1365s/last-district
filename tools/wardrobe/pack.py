from pathlib import Path
import bpy,json,os
here=Path(__file__).resolve().parent
for f in ('preview.py','fit.py'):
    txt=bpy.data.texts[f]
    txt.clear()
    txt.write((here/f).read_text())
data=bpy.data.texts['data']
items=json.loads(data.as_string())
items[2]=json.loads((here/'locale.json').read_text())
data.clear()
data.write(json.dumps(items))
namespace={"__name__":"packing"}
exec(bpy.data.texts["preview.py"].as_string(),namespace)
namespace["dress"]("average","tee","trousers","M","M")
bpy.ops.wm.save_as_mainfile(filepath=str(Path(os.environ['FIT_OUT']).resolve()/'Fitting.blend'))
