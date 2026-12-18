"""Launch the reviewed panel embedded in the matching Forma file."""
import bpy
exec(compile(bpy.data.texts['preview.py'].as_string(),'preview.py','exec'),globals())
