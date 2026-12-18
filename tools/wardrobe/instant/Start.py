"""Start the packed 1.2 wardrobe without changing Blender auto-execution settings."""
import bpy
if bpy.context.scene.get('version')!='1.2':
    raise RuntimeError('QuickFit 1.2 / Fitting.blend')
exec(compile(bpy.data.texts['preview.py'].as_string(),'preview.py','exec'),globals())
