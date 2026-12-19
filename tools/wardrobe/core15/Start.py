"""Use the bundled OFL font only in this factory-startup preview session."""
import bpy
from pathlib import Path
if bpy.context.scene.get('version')!='1.5':
    raise RuntimeError('QuickFit 1.5 / Fitting.blend')
font=Path(bpy.data.filepath).parent/'Vazirmatn.ttf'
if font.is_file() and not bpy.app.background:
    bpy.context.preferences.use_preferences_save=False
    bpy.context.preferences.view.font_path_ui=str(font)
exec(compile(bpy.data.texts['preview.py'].as_string(),'preview.py','exec'),globals())
