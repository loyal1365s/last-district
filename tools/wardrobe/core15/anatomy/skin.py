# Rest coordinates are continuous across UV seams. The original UV textures
# remain the macro colour, tangent normal and roughness sources.
g=mat.node_tree;bs=g.nodes['Principled BSDF']
def node(t,n,x,y):
 o=g.nodes.new('ShaderNode'+t);o.name=o.label=n;o.location=(x,y);return o
def link(a,b):g.links.new(a,b)
def field(n):return m.attributes.new(n,'FLOAT','POINT')
def attribute(n,h,v):
 field(n).data.foreach_set('value',np.clip(v,0,1).astype('f'))
 at=node('Attribute',n,-2380,h);at.attribute_name=n;return at.outputs['Fac']
def band(z0,s):return np.exp(-((z-z0)/s)**2)
joint=band(.442,.055)+band(.075,.052)+band(1.116,.053)*(a>.268)
cheek=band(1.469,.032)*np.exp(-((a-.047)/.026)**2)*(y<-.084)
hands=(a>.398)*(z<1.035)
sun=attribute('Peripheral warmth',1690,.06+.36*joint+.37*cheek+.26*hands+.14*band(1.31,.039))
dry=attribute('Skin relief',1390,.24+.26*hands+.22*joint+.17*band(1.49,.08)+.12*band(.024,.022))
coord=g.nodes['Attribute.001'] if 'Attribute.001' in g.nodes else node('Attribute','Studio rest',-2380,1060)
coord.attribute_name='CutCoordinates'
def noise(n,scale,h):
 a=node('TexNoise',n,-2040,h);a.inputs['Scale'].default_value=scale;a.inputs['Detail'].default_value=3.0
 link(coord.outputs['Vector'],a.inputs[0]);return a.outputs[0]
def mathnode(n,op,x,y,a,b):
 q=node('Math',n,x,y);q.operation=op
 for i,v in enumerate((a,b)):
    if isinstance(v,float):q.inputs[i].default_value=v
    else:link(v,q.inputs[i])
 return q.outputs[0]
def mix(n,a,b,f,x,y):
 t=node('MixRGB',n,x,y);t.blend_type='MULTIPLY'
 if isinstance(f,float):t.inputs[0].default_value=f
 else:link(f,t.inputs[0])
 link(a,t.inputs[1])
 if isinstance(b,tuple):t.inputs[2].default_value=b
 else:link(b,t.inputs[2])
 return t.outputs[0]
broad=noise('Vascular variation',68,1790)
fine=noise('Fine pigment',432,1290)
grain=noise('Dermal relief',1060,880)
color=bs.inputs['Base Color']
buff=mix('Warmth by region',color.links[0].from_socket,(1.13,.895,.81,1),sun,-1520,1730)
q=node('ValToRGB','Melanin detail',-1570,1350)
q.color_ramp.elements[0].position=.235;q.color_ramp.elements[0].color=(.73,.63,.54,1)
q.color_ramp.elements[1].position=.66;q.color_ramp.elements[1].color=(1.08,1.05,1.04,1)
link(fine,q.inputs[0]);link(mix('Fine tonal response',buff,q.outputs[0],.38,-1220,1650),color)
height=node('Bump','Secondary skin relief',-1060,940)
height.inputs['Distance'].default_value=.000105
link(dry,height.inputs['Strength']);link(grain,height.inputs['Height'])
link(bs.inputs['Normal'].links[0].from_socket,height.inputs['Normal']);link(height.outputs[0],bs.inputs['Normal'])
rough=bs.inputs['Roughness']
bias=mathnode('Local gloss','SUBTRACT',-1640,2180,broad,.44)
delta=mathnode('Gloss range','MULTIPLY',-1410,2180,bias,.245)
link(mathnode('Skin finish','ADD',-1150,2180,rough.links[0].from_socket,delta),rough)
bs.inputs['Subsurface Weight'].default_value=.148
bs.inputs['Subsurface Scale'].default_value=.00135
# Reconcile albedo on duplicated UV coordinates of the same topological vertex.
tex=g.nodes['Image Texture'].image
w,h=tex.size;raw=np.empty(w*h*4,dtype='f');tex.pixels.foreach_get(raw)
uv=np.array([v.uv[:] for v in m.uv_layers.active.data])
ids=np.array([l.vertex_index for l in m.loops])
rgb=raw.reshape(h,w,4)[(uv[:,1]*h).astype(int),(uv[:,0]*w).astype(int),:3]
sums=np.zeros((len(p),3));np.add.at(sums,ids,rgb)
mean=sums[ids]/np.bincount(ids)[ids,None]
gain=np.clip((mean+.03)/(rgb+.03),.78,1.23)
gain[z[ids]>1.405]=1.0 # preserve facial detail and natural contrast at the mouth
layer=m.color_attributes.new(name='SeamGain',type='FLOAT_COLOR',domain='CORNER')
layer.data.foreach_set('color',np.column_stack([gain,np.ones(len(ids))]).astype('f').ravel())
att=node('VertexColor','UV edge compensation',-1960,2550);att.layer_name='SeamGain'
dest=g.nodes['Blood flow'].inputs[1]
link(mix('Seam balance',g.nodes['Image Texture'].outputs[0],att.outputs[0],.78,-1590,2530),dest)
# Fine irregular pigment islands are strongest across cheeks and the backs of hands.
pig=attribute('Pigment distribution',2860,.06+.69*cheek+.37*hands+.10*band(1.31,.04))
freck=noise('Pigment groups',242,3160)
spot=node('ValToRGB','Melanin clusters',-1660,3050)
spot.color_ramp.elements[0].position=.622;spot.color_ramp.elements[0].color=(1,1,1,1)
spot.color_ramp.elements[1].position=.765;spot.color_ramp.elements[1].color=(.54,.35,.245,1)
link(freck,spot.inputs[0]);link(mix('Pigment finish',color.links[0].from_socket,spot.outputs[0],pig,-1210,2900),color)
