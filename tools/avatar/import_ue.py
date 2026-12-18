"""Unreal Editor Python. Set FORMA_DIR to the extracted asset directory first."""
import os
from pathlib import Path
import unreal as ue

root=Path(os.environ['FORMA_DIR'])
dest='/Game/Avatar'
if not (root/'Forma.fbx').is_file():
    raise FileNotFoundError(root/'Forma.fbx')
if ue.EditorAssetLibrary.does_asset_exist(dest+'/Forma'):
    raise RuntimeError('Existing Forma asset. Review manually before reimport.')
settings=ue.FbxImportUI()
settings.set_editor_property('automated_import_should_detect_type',False)
settings.set_editor_property('mesh_type_to_import',ue.FBXImportType.FBXIT_SKELETAL_MESH)
for attr,value in [('import_mesh',True),('import_as_skeletal',True),('import_animations',False),
                   ('import_materials',False),('import_textures',False)]:
    settings.set_editor_property(attr,value)
opts=settings.get_editor_property('skeletal_mesh_import_data')
opts.set_editor_property('import_morph_targets',True)
opts.set_editor_property('convert_scene',True)
opts.set_editor_property('convert_scene_unit',True)

def ingest(path,folder,options=None):
    task=ue.AssetImportTask()
    task.set_editor_property('filename',str(path))
    task.set_editor_property('destination_path',folder)
    task.set_editor_property('automated',True)
    task.set_editor_property('save',True)
    if options:task.set_editor_property('options',options)
    ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    if not task.get_editor_property('imported_object_paths'):
        raise RuntimeError('Import failed: '+str(path))

ingest(root/'Forma.fbx',dest,settings)
mesh=ue.load_asset(dest+'/Forma')
if not isinstance(mesh,ue.SkeletalMesh):
    raise RuntimeError('Expected skeletal mesh /Game/Avatar/Forma. Check FBX importer settings.')
for path in sorted((root/'Textures').glob('*.png')):
    ingest(path,dest+'/Maps')
slots=mesh.get_editor_property('materials')
for slot in slots:
    name=str(slot.get_editor_property('imported_material_slot_name'))
    color={'Human':'young_lightskinned_female_diffuse3','female_sportsuit01':'female_sportsuit01_diffuse',
           'high-poly':'green_eye','bob02':'bob02_diffuse','eyebrow008':'eyebrow008','eyelashes03':'eyelashes03'}[name]
    mat=ue.AssetToolsHelpers.get_asset_tools().create_asset('M_'+color,dest,ue.Material,ue.MaterialFactoryNew())
    if not mat:raise RuntimeError('Material creation failed '+name)
    edit=ue.MaterialEditingLibrary
    prop=ue.MaterialProperty
    def sample(key,p,y,normal=False,linear=False):
        tex=ue.load_asset(dest+'/Maps/'+key)
        if not tex:raise RuntimeError(key)
        if linear or normal:
            tex.set_editor_property('srgb',False)
            tex.set_editor_property('compression_settings',ue.TextureCompressionSettings.TC_NORMALMAP if normal else ue.TextureCompressionSettings.TC_MASKS)
            if normal:tex.set_editor_property('flip_green_channel',True)
            ue.EditorAssetLibrary.save_loaded_asset(tex)
        node=edit.create_material_expression(mat,ue.MaterialExpressionTextureSample,-500,y)
        node.set_editor_property('texture',tex)
        typ=ue.MaterialSamplerType
        node.set_editor_property('sampler_type',typ.SAMPLERTYPE_NORMAL if normal else typ.SAMPLERTYPE_MASKS if linear else typ.SAMPLERTYPE_COLOR)
        edit.connect_material_property(node,'R' if linear else 'RGB',p)
        return node
    base=sample(color,prop.MP_BASE_COLOR,0)
    if name=='bob02':
        tint=edit.create_material_expression(mat,ue.MaterialExpressionConstant3Vector,-630,-240)
        tint.set_editor_property('constant',ue.LinearColor(.095,.043,.028,1))
        mix=edit.create_material_expression(mat,ue.MaterialExpressionMultiply,-230,0)
        edit.connect_material_expressions(base,'RGB',mix,'A')
        edit.connect_material_expressions(tint,'',mix,'B')
        edit.connect_material_property(mix,'',prop.MP_BASE_COLOR)
    if name in ['eyelashes03','eyebrow008','bob02','high-poly']:
        mat.set_editor_property('blend_mode',ue.BlendMode.BLEND_MASKED)
        mat.set_editor_property('two_sided',True)
        edit.connect_material_property(base,'A',prop.MP_OPACITY_MASK)
    if name in ['Human','female_sportsuit01']:
        skin=name=='Human'
        sample('Skin_NormalGL' if skin else name+'_normal',prop.MP_NORMAL,350,normal=True)
        sample(('Skin' if skin else 'Knit')+'_Roughness',prop.MP_ROUGHNESS,700,linear=True)
        if not skin:sample(name+'_ao',prop.MP_AMBIENT_OCCLUSION,1050,linear=True)
    else:
        val=edit.create_material_expression(mat,ue.MaterialExpressionConstant,-200,320)
        val.set_editor_property('r',.14 if name=='high-poly' else .54)
        edit.connect_material_property(val,'',prop.MP_ROUGHNESS)
    edit.recompile_material(mat)
    ue.EditorAssetLibrary.save_loaded_asset(mat)
    slot.set_editor_property('material_interface',mat)
mesh.set_editor_property('materials',slots)
ue.EditorAssetLibrary.save_loaded_asset(mesh)
