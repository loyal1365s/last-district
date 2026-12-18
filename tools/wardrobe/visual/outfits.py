from pathlib import Path
src=(Path(__file__).parent/'evidence.py').read_text()
exec(src.split("render('skin'")[0])
render('coat','athletic','tee','jeans','jacket','umber',.24)
render('shirtcoat','average','shirt','jeans','jacket','sand',-.18)
for profile,size in [('slim','S'),('athletic','M'),('heavy','XL'),('curvy','L')]:
    s['top_size']=s['bottom_size']=size
    render('fit-'+profile,profile,'tee','trousers')
