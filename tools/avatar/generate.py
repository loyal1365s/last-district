"""Build with Python 3, numpy, scipy, Blender 4.3.2. Outputs outside project Content."""
from pathlib import Path
import hashlib, shutil, zipfile, os, subprocess, sys, tempfile, urllib.request
here=Path(__file__).resolve().parent
base=here.parents[1]
rev="232321450cb8f1090efb30dd70465c6749dc94d6"
def fetch(root,name,url,digest):
    f=root/(name+'.zip')
    urllib.request.urlretrieve(url,f)
    with f.open('rb') as stream:
        if hashlib.file_digest(stream,'sha256').hexdigest()!=digest:
            raise ValueError(name)
    with zipfile.ZipFile(f) as z:
        z.extractall(root/name)
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    fetch(root,'mp','https://codeload.github.com/makehumancommunity/mpfb2/zip/'+rev,
          'd1f46f86b23b30cbbf7131773d0d849148491aa1a9ab5b09502a4c928aba7f12')
    fetch(root,'art','https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip',
          'b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107')
    shutil.copytree(root/'mp'/('mpfb2-'+rev)/'src/mpfb',root/'bl_ext/local/mpfb')
    def blender(script,*args,source=()):
        subprocess.run([os.getenv('BLENDER','blender'),'-b',*source,'-t','4','--python-exit-code','1',
                        '-P',str(here/script),'--',*args],env=dict(os.environ,FIT_ROOT=str(root)),check=True)
    from shape import variants
    for name in ['Base',*variants]:blender('form.py',name)
    blender('finish.py',source=[str(root/'tailor.blend')])
    subprocess.run([sys.executable,str(here/'shape.py'),str(root),str(root/'output/Tapes.inl')],check=True)
    shutil.copytree(root/'output',base/'dist/Forma',dirs_exist_ok=True)
