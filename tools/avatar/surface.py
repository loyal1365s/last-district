"""Original tileable microdetail, linear data. Run in Blender."""
import bpy
import numpy as np

def microdetail(folder,material,cloth):
    size=1024
    v,u=np.mgrid[:size,:size].astype('f')*(2*np.pi/size)
    rng=np.random.default_rng(776)
    pores=rng.normal(size=u.shape).astype('f')
    pores=(pores+np.roll(pores,1,0)+np.roll(pores,1,1))/3
    if cloth:
        rough=.71+.035*np.sin(360*u)*np.sin(360*v)+.022*pores
    else:
        rough=.51+.018*np.cos(16*v+np.sin(9*u))+.033*pores
    def channel(key,values):
        data=bpy.data.images.new(key,width=size,height=size,alpha=False)
        data.colorspace_settings.name='Non-Color'
        pixels=np.ones((size,size,4),dtype='f')
        pixels[:,:,:3]=values
        data.pixels.foreach_set(pixels.ravel())
        data.file_format='PNG'
        data.filepath_raw=str(folder/(key+'.png'))
        data.save()
        node=material.node_tree.nodes.new('ShaderNodeTexImage')
        node.image=data
        return node.outputs[0]
    graph=material.node_tree
    bs=graph.nodes.get('Principled BSDF')
    graph.links.new(channel(('Knit' if cloth else 'Skin')+'_Roughness',rough[:,:,None]),bs.inputs['Roughness'])
    if not cloth:
        normals=np.stack([.065*(np.roll(pores,1,i)-np.roll(pores,-1,i)) for i in (1,0)]+[np.ones_like(u)],2)
        normals/=np.linalg.norm(normals,axis=2,keepdims=True)
        convert=graph.nodes.new('ShaderNodeNormalMap')
        graph.links.new(channel('Skin_NormalGL',normals*.5+.5),convert.inputs['Color'])
        graph.links.new(convert.outputs[0],bs.inputs['Normal'])
