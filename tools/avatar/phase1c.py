"""Preserve original packed master and write all 1C exports to a separate directory."""
import os,sys,subprocess,shutil,urllib.request,hashlib
from pathlib import Path
here=Path(__file__).resolve().parent
base=here.parents[1]
original=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else base/'dist/Forma'
out=base/'artifacts/phase-1c'
def run(src,folder,*scripts):
    folder.mkdir(exist_ok=True,parents=True)
    args=[os.getenv('BLENDER','blender'),'-b',str(src),'-t','8','--python-exit-code','1']
    for script in scripts:args+=['-P',str(here/script)]
    subprocess.run(args,env=dict(os.environ,FIT_OUT=str(folder)),check=True)
run(original/'Forma.blend',base/'dist/hair','refine.py')
run(base/'dist/hair/Forma/Forma.blend',out,'clearance.py','fit_check.py','studio.py')
shutil.copytree(original/'Textures',out/'Forma/Textures',dirs_exist_ok=True)
shutil.copy2(here/'import_ue.py',out/'Forma')
