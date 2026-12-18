"""Editable regional tint and gloss fields in bind space. Retain the source images."""
import bpy,numpy as np,os
from pathlib import Path
out=Path(os.environ['FIT_OUT'])
for name in ['Forma','Legs']:
    mesh=bpy.data.objects[name].data
    x,y,z=np.array([v.co[:] for v in mesh.vertices]).T
    a=np.abs(x)
    def ramp(x):return np.clip(x,0,1)
    def band(x,center,width):return np.exp(-((x-center)/width)**2)
    face=ramp((z-1.385)*30)
    cheek=face*band(z,1.485,.031)*band(a,.048,.03)*ramp(-y*14)
    neck=band(z,1.36,.06)*ramp((.14-a)*14)
    arm=ramp((a-.17)*17)*ramp((z-.79)*14)
    hand=ramp((a-.395)*25)
    elbow=arm*band(a,.30,.043)
    feet=ramp((.135-z)*22)
    leg=ramp((.84-z)*10)*(1-feet)
    knee=band(z,.46,.068)*ramp((.04-y)*12)
    torso=band(z,1.1,.23)*(1-arm)
    warmth=.09*face+.22*cheek+.11*neck+.04*arm+.1*hand+.17*elbow+.06*feet+.12*knee+.025*leg+.035*torso
    gloss=.985-.12*face-.13*face*band(a,0,.026)+.08*arm+.11*elbow+.08*knee+.09*feet+.06*leg
    data=np.stack([.98+.20*warmth,.99-.49*warmth,.98-.53*warmth,gloss*.72],axis=1)
    attr=mesh.color_attributes.new(name='Dermis',type='FLOAT_COLOR',domain='POINT')
    attr.data.foreach_set('color',data.astype('f').ravel())
mat=bpy.data.materials['Human'];g=mat.node_tree
bs=g.nodes.get('Principled BSDF')
def node(kind,name,x,y):
    n=g.nodes.new('ShaderNode'+kind);n.name=n.label=name;n.location=(x,y);return n
def link(a,b):g.links.new(a,b)
def mix(a,b,name,x):
    n=node('MixRGB',name,x,450);n.blend_type='MULTIPLY';n.inputs[0].default_value=1
    link(a,n.inputs[1]);link(b,n.inputs[2]);return n.outputs[0]
def mul(a,b,name,x):
    n=node('Math',name,x,90);n.operation='MULTIPLY';link(a,n.inputs[0])
    if isinstance(b,float):n.inputs[1].default_value=b
    else:link(b,n.inputs[1])
    return n.outputs[0]
region=node('VertexColor','Region tint and gloss',-950,230);region.layer_name='Dermis'
tone=node('RGB','Complexion',-680,700)
tone.outputs[0].default_value=(.94,.83,.76,1)
albedo=g.nodes['Image Texture'];albedo.location=(-950,560)
link(mix(mix(albedo.outputs[0],region.outputs[0],'Blood flow',-660),tone.outputs[0],'Melanin tint',-390),bs.inputs['Base Color'])
coord=node('TexCoord','Bind UV',-1150,-400)
noise=node('TexNoise','Pore breakup',-910,-510)
noise.inputs['Scale'].default_value=1150;noise.inputs['Detail'].default_value=2.5
link(coord.outputs['UV'],noise.inputs['Vector'])
bump=node('Bump','Micro relief',-210,-490)
bump.inputs['Distance'].default_value=.000062;bump.inputs['Strength'].default_value=.32
link(noise.outputs[0],bump.inputs['Height']);link(g.nodes['Normal Map'].outputs[0],bump.inputs['Normal']);link(bump.outputs[0],bs.inputs['Normal'])
rough=g.nodes['Image Texture.001'];rough.location=(-980,-60)
g.nodes['Image Texture.002'].location=(-920,-840);g.nodes['Normal Map'].location=(-540,-820)
gloss=mul(region.outputs[1],1.39,'Region response',-650)
link(mul(rough.outputs[0],gloss,'Local roughness',-360),bs.inputs['Roughness'])
link(mul(noise.outputs[0],.49,'Micro reflectance',-380),bs.inputs['Specular IOR Level'])
bs.inputs['Subsurface Weight'].default_value=.095
bs.inputs['Subsurface Scale'].default_value=.0011
bs.location=(120,430);g.nodes['Material Output'].location=(510,430)
g.nodes.active=albedo
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Skin.blend'))
