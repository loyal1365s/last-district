from pathlib import Path
from urllib.request import urlopen
from hashlib import sha256
data=urlopen('https://raw.githubusercontent.com/rastikerdar/vazirmatn/v33.003/fonts/ttf/Vazirmatn-Regular.ttf',timeout=60).read()
if sha256(data).hexdigest()!='b69fd4c680b8f3f225feabcc655a2c585d97627b8f5f5c0f9985e894069f3a56':
    raise ValueError('Unexpected Vazirmatn build')
(Path(__file__).resolve().parents[2]/'app/FittingRoom/Content/Locale/Vazirmatn.ttf').write_bytes(data)
