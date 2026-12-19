exec(open(__file__.replace('cards.py','evidence.py')).read().split("s['hair']=")[0])
dest=dest.parent/'Thumbnails'
for ob in s.objects:
    if ob.type=='MESH':ob.hide_render=True
for n in designs:
    objs[n].hide_render=False
    render(n,(0,0,.99),.79,(.87,-3,.22),192,192)
    objs[n].hide_render=True
