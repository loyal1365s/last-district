"""Matched raking-light crop. Same seed, UV area, camera and studio in both files."""
from pathlib import Path
src=(Path(__file__).parent/'compare.py').read_text()
exec(src.split("shot('face'")[0])
s.cycles.samples=144
s.render.resolution_x=s.render.resolution_y=320
for lamp in [o for o in s.objects if o.type=='LIGHT']:
    lamp.data.energy*=.12
bpy.ops.object.light_add(type='AREA',location=(1.15,-.41,1.88))
lamp=bpy.context.object
lamp.data.energy=48;lamp.data.size=.46
lamp.rotation_euler=(Vector((.037,-.065,1.468))-lamp.location).to_track_quat('-Z','Y').to_euler()
shot('detail',(.044,-.066,1.461),.062,(1.6,-3,.03))
