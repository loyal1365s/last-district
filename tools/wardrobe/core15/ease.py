"""Final grade pass on the assembled file following the bodysuit contact review."""
import bpy
p=bpy.data.texts['preview.py']
src=p.as_string()
assert 'signature=(weights,size,' in src
src=src.replace('signature=(weights,size,',"""signature=(weights,size,s['under'],s['under_size'],""")
src=src.replace("    if name==s['bottom'] and s['top']", """    if name==s['bottom'] and s['under'] and name!='skirt':
        # Allow room on the front and lateral thigh under close cut bottoms.
        taper=np.clip((z-.53)/.084,0,1)*np.clip((1.02-z)/.105,0,1)
        grade=.009+max(0,sizes[s['under_size']]-sizes[s['bottom_size']])*.00048
        y+=np.clip((y+.004)/.054,-1,1)*grade*taper
        x+=np.sign(x)*np.clip((np.abs(x)-.098)/.08,-.28,1)*grade*taper
    if name==s['bottom'] and s['top']""")
p.clear();p.write(src)
compile(src,'preview.py','exec')
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
