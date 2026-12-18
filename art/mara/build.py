"""Build Mara in a fresh staging directory. Requires Blender 4.3.2."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from hashlib import sha256
from urllib.request import urlretrieve
from subprocess import run
import os
import shutil

here = Path(__file__).resolve().parent
dest = here.parents[1] / 'benchmark' / 'cast'
rev = '232321450cb8f1090efb30dd70465c6749dc94d6'
pack = 'makehuman_system_assets'
stem = 'AnimationLibrary_Godot_Standard'

def fetch(url, target, digest):
    cache = os.environ.get('MARA_CACHE')
    if cache and (Path(cache) / target.name).exists():
        shutil.copyfile(Path(cache) / target.name, target)
    else:
        urlretrieve(url, target)
    if digest and sha256(target.read_bytes()).hexdigest() != digest:
        raise ValueError(target.name + ' failed source verification')

with TemporaryDirectory() as tmp:
    root = Path(tmp)
    fetch(f'https://codeload.github.com/makehumancommunity/mpfb2/zip/{rev}', root/'mp.zip', 'd1f46f86b23b30cbbf7131773d0d849148491aa1a9ab5b09502a4c928aba7f12')
    with ZipFile(root/'mp.zip') as z:
        if z.comment.decode() != rev:
            raise ValueError('unexpected MPFB revision')
        z.extractall(root)
        folder = root/z.namelist()[0]
        if folder.name != 'mpfb2-HEAD':
            folder.rename(root/'mpfb2-HEAD')
    fetch(f'https://files.makehumancommunity.org/asset_packs/{pack}/{pack}_cc0.zip',root/'art.zip',
          'b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107')
    with ZipFile(root/'art.zip') as z:
        z.extractall(root/'art')
    (root/'rig').mkdir()
    for ext,digest in [('gltf','0ff075c7ad6855c5c2c37a171592ee8f0d6ab2f58259e2be77a9b63dd8027765'),
                       ('bin','6e65377d81558333c4093dbb144a48fd19019343d82b1a3a7992a98ec0e0543c')]:
        name = stem+'.'+ext
        fetch('https://raw.githubusercontent.com/J-Ponzo/gltf-universal-animation-library/e24c23cf2a1323488a3faa226ea7ea21f644b73e/glTF/'+name,
              root/'rig'/name,digest)
    for script,inputs in [('sculpt',[]),('retarget',[str(root/'source.blend')])]:
        run([os.environ.get('BLENDER','blender'),'-b',*inputs,'-t','4','--python-exit-code','1','-P',
             str(here/(script+'.py'))],cwd=root,env=dict(os.environ,PWD=str(root)),check=True)
    if sha256((root/"MaraBody.glb").read_bytes()).hexdigest() != "3d8de65c8215202ee637d00acf7742e52ed488b368a4aa789dc49affd67968bf":
        raise ValueError("Unexpected Mara export. Check Blender version and platform before replacing assets.")
    dest.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(root/'MaraBody.glb',dest/'MaraBody.glb')
    (dest/'mara.tscn').write_text('''[gd_scene load_steps=2 format=3]

[ext_resource type="PackedScene" path="res://benchmark/cast/MaraBody.glb" id="1"]

[node name="Mara" instance=ExtResource("1")]
rotation = Vector3(0, 3.141593, 0)
''',encoding='utf8')
