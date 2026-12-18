import os,bpy
from pathlib import Path
exec(bpy.data.texts['preview.py'].as_string(),globals())
s=bpy.context.scene
s.cycles.samples=6
s.render.resolution_x=380;s.render.resolution_y=540
s.render.resolution_percentage=100
space=next(a.spaces.active for a in bpy.context.screen.areas if a.type=='VIEW_3D')
for label,upper,lower,outer,hat,shoes,view in [
 ('layer','tee','jeans','jacket','fedora','boots','front'),
 ('inner','tee','jeans','','fedora','boots','front'),
 ('summer','shirt','skirt','','tilted','shoes','front'),
 ('sport','sweat','shorts','','','shoes','front'),
 ('formal','blazer','trousers','','','boots','front'),
 ('base','','','','','','front'),
 ('side','tee','jeans','jacket','fedora','boots','side'),
 ('rear','tee','jeans','jacket','fedora','boots','rear')]:
 for slot,value in zip(('top','bottom','outer','head','feet'),(upper,lower,outer,hat,shoes)):s[slot]=value
 refresh(s)
 inspect_view(s,space,view)
 s.render.filepath=str(Path(os.environ['FIT_OUT'])/(label+'.png'))
 bpy.ops.render.render(write_still=True)
