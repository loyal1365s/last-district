"""Render selectable base color cards with the same studio framing as other items."""
from pathlib import Path
src=(Path(__file__).parent/'cards.py').read_text()
exec(src.split('for name in names:')[0])
style=json.loads(bpy.data.texts['style'].as_string())
for name in ('base_top','base_bottom'):
    for color,rgb in style['colors'].items():
        block=src.split('for name in names:\n')[1].replace('(.045,.075,.105,1)','(*rgb,1)').replace("name+'.png'","name+'_'+color+'.png'")
        import textwrap
        exec(textwrap.dedent(block))
