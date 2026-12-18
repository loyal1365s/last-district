"""Blender 4.3.2. Run from any directory. Rebuild to a new output directory."""
from pathlib import Path
import os,sys,subprocess,hashlib,shutil,zipfile
here=Path(__file__).resolve().parent
project=here.parents[1]
assets=project/'inputs'
out=project/'dist/phase-2a'
out.mkdir(parents=True,exist_ok=True)
def run(file,*scripts):
    cmd=[os.getenv('BLENDER','blender'),'-b']
    if file:cmd.append(str(file))
    cmd+=['-t','8','--python-exit-code','1']
    for script in scripts:cmd+=['-P',str(here/script)]
    subprocess.run(cmd,env=dict(os.environ,FIT_ROOT=str(assets),FIT_OUT=str(out)),check=True)
if not (assets/'patterns.blend').exists():
    for id,digest in [('art','b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107'),
                      ('mp','d1f46f86b23b30cbbf7131773d0d849148491aa1a9ab5b09502a4c928aba7f12')]:
        src=assets/(id+'.zip')
        with src.open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=digest:raise ValueError(src)
        with zipfile.ZipFile(src) as z:z.extractall(assets/id)
    shutil.copytree(assets/'mp/mpfb2-232321450cb8f1090efb30dd70465c6749dc94d6/src/mpfb',assets/'bl_ext/local/mpfb',dirs_exist_ok=True)
    run(None,'tailor.py')
run(assets/'Forma.blend','build.py')
for script in ['verify.py','export.py','render.py']:
    run(out/'Fitting.blend',script)
